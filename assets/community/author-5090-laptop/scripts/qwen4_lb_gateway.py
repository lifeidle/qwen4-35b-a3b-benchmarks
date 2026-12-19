"""Small OpenAI-compatible load-balancing gateway for two Basalt nodes.

No third-party dependencies. It forwards /v1/* requests to healthy Basalt
backends, supports streaming SSE, health checks, least-loaded weighted routing,
and automatic failover. Run:

    python qwen4_lb_gateway.py qwen4-lb-config.json
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import html
import http.client
import http.cookies
import json
import os
import select
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

SKIP_REQUEST_HEADERS = {
    "host", "connection", "content-length", "transfer-encoding",
    "accept-encoding", "proxy-connection", "keep-alive", "upgrade",
    "proxy-authorization", "proxy-authenticate",
}
SKIP_RESPONSE_HEADERS = {
    "connection", "content-length", "transfer-encoding", "keep-alive",
    "upgrade", "proxy-authenticate", "proxy-authorization",
}
COOKIE_NAME = "qwen4_lb_key"
NODE_COOKIE_NAME = "qwen4_lb_node"
SPECUL_MARK_PATH = Path(__file__).resolve().with_name("specul-mark.png")
# Keep diagnostic logs outside the repo so they never get published to Pages.
BAD_REQUEST_LOG = os.environ.get(
    "QWEN4_LB_BAD_REQUEST_LOG",
    str(Path.home() / ".config" / "lifepurpose" / "qwen4_lb_bad_requests.log"),
)
REQUEST_LOG = os.environ.get(
    "QWEN4_LB_REQUEST_LOG",
    str(Path.home() / ".config" / "lifepurpose" / "qwen4_lb_requests.log"),
)
SSE_PING_INTERVAL_S = 15.0


def key_digest(key: str) -> str:
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


def _append_log(path_name: str, line: str) -> None:
    try:
        safe = line.replace("\r", "\\r").replace("\n", "\\n")
        path = Path(path_name)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as fh:
            fh.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {safe[:2000]}\n")
    except Exception:
        pass


def log_bad_request(kind: str, detail: str) -> None:
    """Append one sanitized line about a malformed client request."""
    _append_log(BAD_REQUEST_LOG, f"{kind} {detail}")


def log_request(client: str, method: str, path: str, backend: str,
                status: int, elapsed_ms: int, sent: int, error: str = "",
                conv: str = "", stream=None, max_tokens=None,
                via: str = "", cfip: str = "") -> None:
    """Append one line per proxied request; useful for diagnosing timeouts."""
    _append_log(REQUEST_LOG,
                f"request client={client} via={via or '-'} cfip={cfip or '-'} "
                f"{method} {path!r} node={backend} "
                f"status={status} ms={elapsed_ms} bytes={sent} conv={conv[:12] or '-'} "
                f"stream={stream} max_tokens={max_tokens} error={error!r}")


def request_flags(body: bytes):
    """Return (stream, max_tokens) from an OpenAI/Anthropic style body."""
    if not body:
        return None, None
    try:
        payload = json.loads(body.decode("utf-8", "replace"))
    except Exception:
        return None, None
    if not isinstance(payload, dict):
        return None, None
    stream = payload.get("stream")
    max_tokens = payload.get("max_tokens", payload.get("max_completion_tokens"))
    return stream, max_tokens


def conversation_key(body: bytes, headers) -> str:
    """Stable key for one chat thread, used to keep it on the same node."""
    for name in ("X-Conversation-Id", "X-Session-Id", "X-Request-Conversation-Id"):
        try:
            value = (headers.get(name) or "").strip()
        except Exception:
            value = ""
        if value:
            return "h:" + hashlib.sha256(value.encode("utf-8")).hexdigest()[:24]
    if not body:
        return ""
    try:
        payload = json.loads(body.decode("utf-8", "replace"))
    except Exception:
        return ""
    messages = payload.get("messages")
    if not isinstance(messages, list) or not messages:
        return ""
    target = None
    for message in messages:
        if isinstance(message, dict) and message.get("role") == "user":
            target = message
            break
    if target is None:
        target = messages[0]
    try:
        raw = json.dumps(target, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    except Exception:
        return ""
    return "m:" + hashlib.sha256(raw.encode("utf-8")).hexdigest()[:24]


class Backend:
    def __init__(self, cfg: dict):
        self.name = cfg["name"]
        self.url = cfg["url"].rstrip("/")
        self.weight = max(1, int(cfg.get("weight", 1)))
        self.enabled = bool(cfg.get("enabled", True))
        self.api_key_env = cfg.get("api_key_env") or ""
        self.parsed = urllib.parse.urlparse(self.url)
        if self.parsed.scheme != "http":
            raise ValueError(f"backend {self.name}: only http:// URLs are supported")
        self.healthy = False
        self.active = 0
        self.last_check = 0.0
        self.last_error = ""
        self.checked = 0
        self.ok_checks = 0

    @property
    def host(self) -> str:
        return self.parsed.hostname or "127.0.0.1"

    @property
    def port(self) -> int:
        return self.parsed.port or 80

    def api_key(self) -> str:
        return os.environ.get(self.api_key_env, "").strip() if self.api_key_env else ""

    def auth_headers(self) -> dict:
        key = self.api_key()
        return {"Authorization": "Bearer " + key} if key else {}

    def check(self, timeout: float = 6.0) -> bool:
        req = urllib.request.Request(self.url + "/v1/models", headers=self.auth_headers())
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = json.loads(r.read(200_000).decode("utf-8", "replace"))
            models = data.get("data") or data.get("models") or []
            ok = bool(models) and all(
                (m.get("status") or {}).get("value") == "loaded" for m in models
            )
            self.last_error = "" if ok else "model not loaded"
        except Exception as exc:
            ok = False
            self.last_error = str(exc)
        self.healthy = ok
        self.checked += 1
        self.ok_checks += int(ok)
        self.last_check = time.time()
        return ok


class GatewayState:
    def __init__(self, cfg: dict, config_path: Path):
        self.listen_host = cfg.get("listen", {}).get("host", "0.0.0.0")
        self.listen_port = int(cfg.get("listen", {}).get("port", 8081))
        self.health_interval = float(cfg.get("health_check_interval_s", 5))
        self.request_timeout = float(cfg.get("request_timeout_s", 1800))
        self.gateway_api_key_env = cfg.get("gateway_api_key_env") or ""
        self.backends = [Backend(b) for b in cfg.get("backends", [])]
        if not self.backends:
            raise ValueError("no backends configured")
        self.config_path = config_path
        self.lock = threading.Lock()
        self.metrics_lock = threading.Lock()
        self.metrics_cache = {}
        self.counter = 0
        self.affinity_ttl = float(cfg.get("session_affinity_s", 1800))
        self.affinity_max = max(16, int(cfg.get("session_affinity_max", 1024)))
        self.affinity_max_active = max(1, int(cfg.get("session_affinity_max_active", 4)))
        raw_affinity_file = cfg.get("session_affinity_file") or ""
        self.affinity_file = (
            Path(os.path.expandvars(raw_affinity_file)) if raw_affinity_file else None
        )
        self.affinity: dict[str, tuple[str, float]] = {}
        self._affinity_dirty = False
        self._load_affinity()
        self.stop = threading.Event()
        self.thread = threading.Thread(target=self._health_loop, daemon=True)

    def gateway_key(self) -> str:
        return os.environ.get(self.gateway_api_key_env, "").strip() if self.gateway_api_key_env else ""

    def _load_affinity(self):
        """Restore conversation-to-node pins across gateway restarts.

        Basalt keeps each conversation's KV cache in the node that first served
        it.  Losing the pin table on restart would scatter every live thread to
        the wrong node and force a full prompt re-read on each turn.
        """
        if not self.affinity_file:
            return
        try:
            raw = json.loads(self.affinity_file.read_text(encoding="utf-8"))
            now = time.time()
            for key, value in raw.items():
                if not isinstance(value, (list, tuple)) or len(value) != 2:
                    continue
                name, seen = str(value[0]), float(value[1])
                if now - seen <= self.affinity_ttl and any(
                    b.name == name for b in self.backends
                ):
                    self.affinity[str(key)] = (name, seen)
        except Exception:
            pass

    def _save_affinity_locked(self):
        """Write the pin table atomically; safe to call from the health loop."""
        if not self.affinity_file or not self._affinity_dirty:
            return
        try:
            self.affinity_file.parent.mkdir(parents=True, exist_ok=True)
            payload = {k: list(v) for k, v in self.affinity.items()}
            tmp = self.affinity_file.with_suffix(".json.tmp")
            tmp.write_text(json.dumps(payload), encoding="utf-8")
            tmp.replace(self.affinity_file)
            self._affinity_dirty = False
        except Exception:
            pass

    def start(self):
        self._health_check_all()
        self._refresh_metrics()
        self.thread.start()

    def shutdown(self):
        self.stop.set()

    def _health_check_all(self):
        for b in self.backends:
            if b.enabled:
                b.check()

    def _health_loop(self):
        while not self.stop.wait(self.health_interval):
            self._health_check_all()
            self._refresh_metrics()
            with self.lock:
                self._save_affinity_locked()

    def candidates(self) -> list[Backend]:
        with self.lock:
            return [b for b in self.backends if b.enabled and b.healthy]

    def _prune_affinity_locked(self, now: float):
        if not self.affinity:
            return
        expired = [k for k, (_, seen) in self.affinity.items() if now - seen > self.affinity_ttl]
        for k in expired:
            self.affinity.pop(k, None)
            self._affinity_dirty = True
        if len(self.affinity) > self.affinity_max:
            oldest = sorted(self.affinity.items(), key=lambda item: item[1][1])
            for k, _ in oldest[: len(self.affinity) - self.affinity_max]:
                self.affinity.pop(k, None)
                self._affinity_dirty = True

    def choose(self, key: str = "") -> Backend | None:
        cands = self.candidates()
        if not cands:
            return None
        now = time.time()
        with self.lock:
            self.counter += 1
            sticky_kept = False
            if key:
                entry = self.affinity.get(key)
                if entry:
                    name, seen = entry
                    if now - seen <= self.affinity_ttl:
                        pinned = next((b for b in cands if b.name == name), None)
                        other_active = [b.active for b in cands if b.name != name]
                        min_other = min(other_active) if other_active else 0
                        if pinned is not None:
                            # Stay on the pinned node while it still has a
                            # serving slot.  A conversation's KV cache lives
                            # only on that node; moving it for a small load
                            # imbalance costs a full 300K-600K prompt re-read,
                            # far more than waiting one extra turn.
                            if pinned.active < self.affinity_max_active:
                                pinned.active += 1
                                self.affinity[key] = (name, now)
                                self._affinity_dirty = True
                                return pinned
                            # Saturated: spill only if another node is genuinely
                            # less loaded, and keep the binding unchanged so the
                            # conversation returns to its warm cache.
                            if min_other < pinned.active:
                                sticky_kept = True
                            else:
                                pinned.active += 1
                                self.affinity[key] = (name, now)
                                self._affinity_dirty = True
                                return pinned
                        else:
                            # Pinned node is disabled/down; rebind elsewhere.
                            self.affinity.pop(key, None)
                            self._affinity_dirty = True
                    else:
                        self.affinity.pop(key, None)
                        self._affinity_dirty = True
            # Least loaded by active/weight; rotation breaks ties.
            ranked = sorted(
                cands,
                key=lambda b: ((b.active + (self.counter % len(cands)) * 1e-6) / b.weight, b.name),
            )
            chosen = ranked[0]
            chosen.active += 1
            if key and not sticky_kept:
                # Keep the original node for this conversation so it returns
                # once the overload clears and its prompt cache stays warm.
                self.affinity[key] = (chosen.name, now)
                self._affinity_dirty = True
                self._prune_affinity_locked(now)
            return chosen

    def bind(self, key: str, backend: Backend):
        """Remember the node that actually served this conversation."""
        if not key:
            return
        now = time.time()
        with self.lock:
            self.affinity[key] = (backend.name, now)
            self._affinity_dirty = True
            self._prune_affinity_locked(now)

    def release(self, b: Backend):
        with self.lock:
            b.active = max(0, b.active - 1)

    def mark_down(self, b: Backend, error: str):
        with self.lock:
            b.healthy = False
            b.last_error = error
            if self.affinity:
                self.affinity = {
                    k: v for k, v in self.affinity.items() if v[0] != b.name
                }
                self._affinity_dirty = True

    def status(self) -> dict:
        with self.lock:
            return {
                "ok": any(b.enabled and b.healthy for b in self.backends),
                "config": str(self.config_path),
                "listen": f"{self.listen_host}:{self.listen_port}",
                "backends": [
                    {
                        "name": b.name,
                        "url": b.url,
                        "enabled": b.enabled,
                        "healthy": b.healthy,
                        "active": b.active,
                        "weight": b.weight,
                        "checks": b.checked,
                        "ok_checks": b.ok_checks,
                        "last_check": b.last_check,
                        "last_error": b.last_error,
                    }
                    for b in self.backends
                ],
            }

    def public_status(self) -> dict:
        with self.lock:
            total = sum(1 for b in self.backends if b.enabled)
            healthy = sum(1 for b in self.backends if b.enabled and b.healthy)
        if total and healthy == total:
            return {"ok": True, "status": "healthy", "label": "全部节点正常"}
        if healthy:
            return {"ok": True, "status": "degraded", "label": "部分节点正常"}
        return {"ok": False, "status": "down", "label": "服务不可用"}

    def _fetch_json(self, url: str, headers: dict, timeout: float = 3.0) -> dict:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read(2_000_000).decode("utf-8", "replace"))

    def _refresh_metrics(self):
        with self.lock:
            backends = [b for b in self.backends if b.enabled and b.healthy]
        models = set()
        states = []
        active = 0
        queued = 0
        running = 0
        decode_tps = 0.0
        prefill_tps = 0.0
        util_sum = 0.0
        vram_used = 0
        vram_total = 0
        requests_total = 0
        cache_prompt = 0
        cache_reused = 0
        online = 0
        for b in backends:
            try:
                headers = b.auth_headers()
                m = self._fetch_json(b.url + "/metrics", headers)
                s = self._fetch_json(b.url + "/v1/status", headers)
            except Exception:
                continue
            online += 1
            live = m.get("live") or {}
            totals = m.get("totals") or {}
            hardware = m.get("hardware") or {}
            gpus = hardware.get("gpus") or []
            conc = s.get("concurrency") or {}
            state = live.get("state") or ("generating" if conc.get("running") else "idle")
            states.append(state)
            active += int((live.get("slots") or {}).get("active") or conc.get("running") or 0)
            queued += int(live.get("queued") or conc.get("queued") or 0)
            running += int(conc.get("running") or 0)
            decode_tps += float(live.get("tok_s") or 0)
            prefill_tps += float(live.get("prefill_tok_s_mean") or 0)
            requests_total += int(totals.get("requests") or (s.get("activity") or {}).get("requests") or 0)
            cache_prompt += int(totals.get("prompt") or 0)
            cache_reused += int(totals.get("reused") or 0)
            model = (m.get("engine") or {}).get("model") or s.get("model")
            if model:
                models.add(str(model))
            if gpus:
                g = gpus[0]
                util_sum += float(g.get("util") or (s.get("machine") or {}).get("gpu", {}).get("util_pct") or 0)
                vram_used += int(g.get("mem_used") or 0)
                vram_total += int(g.get("mem_total") or 0)

        public = self.public_status()
        if "generating" in states:
            phase = "generating"
        elif "loading" in states:
            phase = "loading"
        else:
            phase = "idle"
        snapshot = {
            **public,
            "online": online,
            "model": next(iter(models)) if len(models) == 1 else "多模型",
            "phase": phase,
            "active": active,
            "queued": queued,
            "decode_tps": round(decode_tps, 1),
            "prefill_tps": round(prefill_tps, 1),
            "gpu_util_pct": round(util_sum / online, 1) if online else 0.0,
            "vram_used_pct": round(100 * vram_used / vram_total, 1) if vram_total else 0.0,
            "cache_hit_pct": round(100 * cache_reused / cache_prompt, 1) if cache_prompt else 0.0,
            "requests_total": requests_total,
            "updated_at": time.time(),
        }
        with self.metrics_lock:
            self.metrics_cache = snapshot

    def public_metrics(self) -> dict:
        with self.metrics_lock:
            return dict(self.metrics_cache)


BRAND_MARK_SVG = """<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'>
<rect width='64' height='64' rx='18' fill='#54d6ff'/>
<path d='M43 19c-3-3-7-4-11-4-8 0-13 4-13 10 0 5 3 8 11 10 7 2 9 4 9 8 0 5-5 8-13 8-5 0-10-2-13-6' fill='none' stroke='#04101c' stroke-width='6' stroke-linecap='round'/>
</svg>"""

STATE_DROP_ENGINE_KEYS = {
    "gpus", "kv_room", "kv_resident", "vram_free_mib", "commit",
    "logit_bias", "eos_ids", "cvec", "arena_mib", "pool_workers",
    "pcie_frac", "expert_slots", "expert_cache_mib",
    "expert_slots_primary", "expert_cache_primary_mib",
    "ram_experts_mib", "conversation_cache_slots",
    "conversation_cache_min_free_mib", "conversation_cache_min_tokens",
    "tail_role_token", "spill",
}
STATE_DROP_TOP_KEYS = {"gaps"}
STATE_DROP_REQUEST_KEYS = {"path", "id"}


def rewrite_brand_js(raw: bytes) -> bytes:
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw
    text = text.replace('["Basalt",', '["Specul",')
    text = text.replace("Support Basalt", "Support Specul")
    text = text.replace("Basalt is free and MIT licensed.", "Specul AI is served by the Basalt engine.")
    text = text.replace('<img src="web/mark.svg" alt="">', '<img src="web/specul-mark.png" alt="">')
    text = text.replace('<span class="wordmark">Basalt</span>', '<span class="wordmark">Specul</span>')
    return text.encode("utf-8")


def rewrite_brand_html(raw: bytes) -> bytes:
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw
    text = text.replace("<title>Basalt</title>", "<title>Specul</title>")
    import re
    text = re.sub(
        r'<div class="brand">.*?</div>',
        '<div class="brand"><img src="web/specul-mark.png" alt=""><span class="wordmark">Specul</span></div>',
        text,
        count=1,
        flags=re.S,
    )
    text = text.replace('title="Support Basalt"', 'title="Support Specul"')
    text = text.replace('aria-label="Support Basalt"', 'aria-label="Support Specul"')
    return text.encode("utf-8")


def sanitize_state_payload(data: bytes) -> bytes:
    line = data.decode("utf-8", "replace").strip()
    if not line.startswith("data:"):
        return data
    raw = line[5:].strip()
    try:
        obj = json.loads(raw)
    except Exception:
        return b"data: {}\n"
    if isinstance(obj, dict):
        for k in list(obj.keys()):
            if k in STATE_DROP_TOP_KEYS:
                obj.pop(k, None)
        hs = obj.get("hardware_static")
        if isinstance(hs, dict):
            for k in list(hs.keys()):
                if k not in {"cores", "threads", "cuda", "gpus"}:
                    hs.pop(k, None)
            # Basalt's console uses hardware_static.gpus[i].name to label a GPU.
            # Keep only the display fields; drop bus/device paths and anything else.
            for g in hs.get("gpus") or []:
                if isinstance(g, dict):
                    for k in list(g.keys()):
                        if k not in {"index", "name"}:
                            g.pop(k, None)
        st = obj.get("startup")
        if isinstance(st, dict):
            for k in list(st.keys()):
                if k not in {"state", "total", "checked", "failed"}:
                    st.pop(k, None)
        eng = obj.get("engine")
        if isinstance(eng, dict):
            for k in list(eng.keys()):
                if k in STATE_DROP_ENGINE_KEYS:
                    eng.pop(k, None)
            eng["owned_by"] = "specul"
        for model in obj.get("models") or []:
            if isinstance(model, dict) and model.get("owned_by") == "basalt":
                model["owned_by"] = "specul"
        for req in obj.get("requests") or []:
            if isinstance(req, dict):
                for k in STATE_DROP_REQUEST_KEYS:
                    req.pop(k, None)
        hw = obj.get("hardware")
        if isinstance(hw, dict):
            for g in hw.get("gpus") or []:
                if isinstance(g, dict):
                    # Keep index so the console can match a GPU to its static name.
                    for k in ("vram_parts", "pcie_rx_mb", "pcie_tx_mb", "sm_clock", "mem_clock", "throttle"):
                        g.pop(k, None)
        for line in obj.get("lines") or []:
            if not isinstance(line, dict):
                continue
            msg = str(line.get("msg") or "")
            import re
            msg = re.sub(r"basalt", "specul", msg, flags=re.I)
            msg = re.sub(r"(?:[A-Za-z]:\\|/)[^\s\"']+", "[path]", msg)
            line["msg"] = msg
    return ("data: " + json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")


def sanitize_sse_chunk(raw: bytes, state: dict) -> bytes:
    pending = state.get("pending", b"") + raw
    parts = pending.splitlines(keepends=True)
    out = bytearray()
    for part in parts[:-1]:
        if part.startswith(b"data:"):
            out.extend(sanitize_state_payload(part))
        else:
            out.extend(part)
    state["pending"] = parts[-1] if parts else b""
    return bytes(out)


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "SpeculAI/1.0"

    @property
    def state(self) -> GatewayState:
        return self.server.state  # type: ignore[attr-defined]

    def log_message(self, fmt, *args):
        pass

    def send_error(self, code, message=None, explain=None):
        """Turn a JSON-in-method mistake into a clear 400 instead of raw 501 HTML."""
        if code == 501 and message and "Unsupported method" in str(message):
            raw = self.raw_requestline.decode("iso-8859-1", "replace").rstrip("\r\n")
            client = self.client_address[0] if self.client_address else "?"
            log_bad_request("bad-method", f"client={client} method={self.command!r} raw={raw!r}")
            if any(ch in self.command for ch in '{}":,'):
                body = json.dumps({
                    "error": "bad_request",
                    "detail": "a JSON body was placed in the HTTP method position",
                    "received_method": self.command,
                    "hint": "curl -X POST -H 'Content-Type: application/json' "
                            "-d '{\"model\":\"x\",\"messages\":[]}' "
                            "http://HOST:8081/v1/chat/completions",
                }, ensure_ascii=False).encode("utf-8")
                self.close_connection = True
                self.send_response(400)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(body)
                return
        super().send_error(code, message, explain)

    def _json(self, status: int, payload: dict):
        body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def _html(self, status: int, body: str, cookie_header: str = ""):
        raw = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Access-Control-Allow-Origin", "*")
        if cookie_header:
            self.send_header("Set-Cookie", cookie_header)
        self.end_headers()
        self.wfile.write(raw)

    def _cookie_value(self) -> str:
        key = self.state.gateway_key()
        return key_digest(key) if key else ""

    def _cookie_ok(self) -> bool:
        expected = self._cookie_value()
        if not expected:
            return True
        raw = self.headers.get("Cookie", "")
        try:
            jar = http.cookies.SimpleCookie()
            jar.load(raw)
        except Exception:
            return False
        morsel = jar.get(COOKIE_NAME)
        return bool(morsel and hmac.compare_digest(morsel.value, expected))

    def _authorized(self) -> bool:
        key = self.state.gateway_key()
        if not key:
            return True
        auth = self.headers.get("Authorization", "").strip()
        xkey = self.headers.get("x-api-key", "").strip()
        if hmac.compare_digest(auth, "Bearer " + key) or hmac.compare_digest(xkey, key):
            return True
        if self._cookie_ok():
            return True
        parsed = urllib.parse.urlsplit(self.path)
        query = urllib.parse.parse_qs(parsed.query, keep_blank_values=True)
        values = query.get("api_key") or query.get("key") or []
        return any(hmac.compare_digest(v, key) for v in values)

    def _brand(self) -> str:
        return """<div class="brand">
<img class="mark-img" src="/web/specul-mark.png" alt="">
<span class="brand-text">Specul</span>
</div>"""

    def _base_css(self) -> str:
        return """
:root{--bg:#07101f;--panel:#0d1a30;--line:#1d3556;--text:#eaf2ff;--muted:#94a9c6;--accent:#54d6ff;--good:#51e6a8;--bad:#ff6b7a}
*{box-sizing:border-box}
body{margin:0;font-family:Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif;background:radial-gradient(circle at 20% 0%,#12294a 0,#07101f 43%,#040914 100%);color:var(--text);min-height:100vh}
a{color:var(--accent);text-decoration:none}a:hover{text-decoration:underline}
.wrap{max-width:920px;margin:0 auto;padding:28px 22px 60px}
.brand{display:flex;align-items:center;gap:12px;font-weight:700;letter-spacing:.08em}
.mark-img{width:28px;height:28px;display:block}
.brand-text{font-size:18px;font-weight:700;letter-spacing:.08em}
.panel{margin-top:22px;border:1px solid var(--line);border-radius:18px;background:rgba(13,26,48,.78);padding:26px;box-shadow:0 18px 60px rgba(0,0,0,.32)}
h1,h2,h3{margin:0 0 14px}h1{font-size:38px;line-height:1.15}h2{font-size:24px}
.muted{color:var(--muted)}
.status{display:inline-flex;align-items:center;gap:9px;border:1px solid var(--line);border-radius:999px;padding:9px 14px;background:#09172a}
.dot{width:9px;height:9px;border-radius:50%;background:var(--good);box-shadow:0 0 14px var(--good)}
.dot.bad{background:var(--bad);box-shadow:0 0 14px var(--bad)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px;margin-top:20px}
.card{border:1px solid var(--line);border-radius:14px;padding:16px;background:rgba(7,16,31,.6)}
.card .k{color:var(--muted);font-size:12px;letter-spacing:.08em;text-transform:uppercase}
.card .v{margin-top:7px;font-size:18px;font-weight:650}
input,button{font:inherit;padding:11px 14px;border-radius:10px;border:1px solid var(--line)}
input{width:min(420px,100%);background:#06101f;color:var(--text)}
button{border:0;background:linear-gradient(135deg,#54d6ff,#7c5cff);color:#04101c;font-weight:750;cursor:pointer}
.links{display:flex;flex-wrap:wrap;gap:14px;margin-top:18px}
.err{color:var(--bad)}
"""

    def _home_page(self) -> str:
        return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Specul</title><link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 64 64%22><rect width=%2264%22 height=%2264%22 rx=%2218%22 fill=%22%2354d6ff%22/><text x=%2232%22 y=%2244%22 text-anchor=%22middle%22 font-size=%2236%22 font-family=%22Arial%22 font-weight=%22900%22 fill=%22%2304101c%22>S</text></svg>">
<style>{self._base_css()}
.hero{{display:grid;grid-template-columns:1.1fr .9fr;gap:18px}}
@media(max-width:760px){{.hero{{grid-template-columns:1fr}}}}
.big{{font-size:46px;font-weight:800;letter-spacing:-.02em}}
.metric{{font-variant-numeric:tabular-nums}}
.bar{{height:7px;border-radius:99px;background:#10223c;overflow:hidden;margin-top:10px}}
.bar>i{{display:block;height:100%;width:0;background:linear-gradient(90deg,#54d6ff,#7c5cff);transition:width .5s ease}}
.chart{{height:190px;width:100%;display:block;margin-top:8px}}
.legend{{display:flex;gap:16px;color:var(--muted);font-size:12px;margin-top:6px}}
.legend b{{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:6px}}
.phase{{text-transform:capitalize}}
</style></head><body><div class="wrap">
{self._brand()}
<div class="hero">
<div class="panel">
<div class="muted">SPECUL AI · LIVE</div>
<h1 style="margin-top:10px">Qwen4-35B-A3B</h1>
<div class="status" style="margin-top:18px"><span class="dot" id="dot"></span><span id="status">正在连接…</span><span class="muted phase" id="phase"></span></div>
<p class="muted" style="margin-top:16px">多节点推理服务 · 实时聚合视图 · 不显示内网地址与配置详情</p>
<div class="links">
<a href="/lb/login">管理登录</a>
<a href="/v1/models">模型列表（需 Key）</a>
<a href="/lb/health">状态接口</a>
</div>
</div>
<div class="panel">
<div class="muted">实时吞吐</div>
<div class="big metric" id="decode">–</div>
<div class="muted">tokens/s · 聚合解码</div>
<div class="bar"><i id="decodeBar"></i></div>
<canvas class="chart" id="chart" width="640" height="190"></canvas>
<div class="legend"><span><b style="background:#54d6ff"></b>解码</span><span><b style="background:#a78bfa"></b>Prefill</span></div>
</div>
</div>
<div class="grid" style="margin-top:18px">
<div class="card"><div class="k">状态</div><div class="v" id="stateText">–</div></div>
<div class="card"><div class="k">Prefill</div><div class="v metric" id="prefill">– tok/s</div></div>
<div class="card"><div class="k">活跃 / 排队</div><div class="v metric" id="jobs">– / –</div></div>
<div class="card"><div class="k">GPU 利用率</div><div class="v metric" id="gpu">–%</div><div class="bar"><i id="gpuBar"></i></div></div>
<div class="card"><div class="k">显存占用</div><div class="v metric" id="vram">–%</div><div class="bar"><i id="vramBar"></i></div></div>
<div class="card"><div class="k">缓存命中</div><div class="v metric" id="cache">–%</div><div class="bar"><i id="cacheBar"></i></div></div>
<div class="card"><div class="k">累计请求</div><div class="v metric" id="requests">–</div></div>
<div class="card"><div class="k">在线计算单元</div><div class="v metric" id="online">–</div></div>
</div>
</div>
<script>
const histD=[],histP=[];
const $=id=>document.getElementById(id);
function draw(){{
  const c=$('chart'),x=c.getContext('2d'),w=c.width,h=c.height;
  x.clearRect(0,0,w,h);
  x.strokeStyle='rgba(148,169,198,.15)';x.lineWidth=1;
  for(let i=1;i<4;i++){{x.beginPath();x.moveTo(0,h*i/4);x.lineTo(w,h*i/4);x.stroke();}}
  const line=(arr,color)=>{{
    if(arr.length<2)return;
    const m=Math.max(10,...arr,...histD,...histP)*1.15;
    x.beginPath();x.strokeStyle=color;x.lineWidth=2;
    arr.forEach((v,i)=>{{const px=i/(arr.length-1)*w,py=h-(v/m)*h;i?x.lineTo(px,py):x.moveTo(px,py);}});
    x.stroke();
  }};
  line(histD,'#54d6ff');line(histP,'#a78bfa');
}}
async function refresh(){{
  try{{
    const r=await fetch('/lb/metrics',{{cache:'no-store'}});
    const j=await r.json();
    const ok=j.ok===true;
    $('status').textContent=j.label||(ok?'服务正常':'服务不可用');
    $('dot').className='dot'+(ok?'':' bad');
    $('phase').textContent=j.phase==='generating'?'生成中':j.phase==='loading'?'加载中':'就绪';
    $('decode').textContent=(j.decode_tps||0).toLocaleString();
    $('prefill').textContent=(j.prefill_tps||0).toLocaleString()+' tok/s';
    $('jobs').textContent=(j.active||0)+' / '+(j.queued||0);
    $('gpu').textContent=(j.gpu_util_pct||0)+'%';
    $('vram').textContent=(j.vram_used_pct||0)+'%';
    $('cache').textContent=(j.cache_hit_pct||0)+'%';
    $('requests').textContent=(j.requests_total||0).toLocaleString();
    $('online').textContent=(j.online||0);
    $('stateText').textContent=j.status||'–';
    $('decodeBar').style.width=Math.min(100,(j.decode_tps||0)/500*100)+'%';
    $('gpuBar').style.width=(j.gpu_util_pct||0)+'%';
    $('vramBar').style.width=(j.vram_used_pct||0)+'%';
    $('cacheBar').style.width=(j.cache_hit_pct||0)+'%';
    histD.push(j.decode_tps||0);histP.push(j.prefill_tps||0);
    if(histD.length>48){{histD.shift();histP.shift();}}
    draw();
  }}catch(e){{
    $('status').textContent='状态检测失败';$('dot').className='dot bad';
  }}
}}
refresh();setInterval(refresh,3000);
</script>
</body></html>"""

    def _login_page(self, error: str = ""):
        msg = "<p class='err'>API Key 不正确。</p>" if error else ""
        body = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Specul</title><link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 64 64%22><rect width=%2264%22 height=%2264%22 rx=%2218%22 fill=%22%2354d6ff%22/><text x=%2232%22 y=%2244%22 text-anchor=%22middle%22 font-size=%2236%22 font-family=%22Arial%22 font-weight=%22900%22 fill=%22%2304101c%22>S</text></svg>">
<style>{self._base_css()}</style></head><body><div class="wrap">
{self._brand()}
<div class="panel" style="max-width:620px">
<h2>Specul 管理登录</h2>
<p class="muted">请输入管理 API Key。</p>
{msg}
<form method="post" action="/lb/login" style="display:flex;gap:10px;flex-wrap:wrap;margin-top:18px">
<input type="password" name="api_key" placeholder="输入 API Key" autofocus>
<button type="submit">登录</button>
</form>
<p class="muted" style="margin-top:18px">也可以用 URL 参数：<code>/lb/login?api_key=你的Key</code></p>
</div></div></body></html>"""
        self._html(200, body)

    def _dashboard(self):
        st = self.state.public_status()
        tone = "正常" if st["status"] == "healthy" else "异常"
        body = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Specul</title><link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 64 64%22><rect width=%2264%22 height=%2264%22 rx=%2218%22 fill=%22%2354d6ff%22/><text x=%2232%22 y=%2244%22 text-anchor=%22middle%22 font-size=%2236%22 font-family=%22Arial%22 font-weight=%22900%22 fill=%22%2304101c%22>S</text></svg>">
<style>{self._base_css()}</style></head><body><div class="wrap">
{self._brand()}
<div class="panel">
<h2>Specul 管理面板</h2>
<p>整体状态：<strong>{tone}</strong></p>
<p class="muted">此处不显示内网地址、配置文件路径或后端错误详情。</p>
<div class="links">
<a href="/">返回首页</a>
<a href="/lb/health">状态接口</a>
<a href="/v1/models">模型列表</a>
<a href="/lb/logout">退出登录</a>
</div>
</div></div></body></html>"""
        self._html(200, body)

    def _login_cookie(self) -> str:
        secure = ""
        forwarded = self.headers.get("X-Forwarded-Proto", "").lower()
        if "https" in forwarded:
            secure = "; Secure"
        return f"{COOKIE_NAME}={self._cookie_value()}; Path=/; HttpOnly; SameSite=Lax; Max-Age=604800{secure}"

    def _clear_cookie(self) -> str:
        secure = ""
        forwarded = self.headers.get("X-Forwarded-Proto", "").lower()
        if "https" in forwarded:
            secure = "; Secure"
        return f"{COOKIE_NAME}=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0{secure}"

    def _node_cookie(self, node: str) -> str:
        safe = "".join(ch for ch in node if ch.isalnum() or ch in "-_")
        secure = ""
        forwarded = self.headers.get("X-Forwarded-Proto", "").lower()
        if "https" in forwarded:
            secure = "; Secure"
        return f"{NODE_COOKIE_NAME}={safe}; Path=/; HttpOnly; SameSite=Lax; Max-Age=86400{secure}"

    def _clear_node_cookie(self) -> str:
        secure = ""
        forwarded = self.headers.get("X-Forwarded-Proto", "").lower()
        if "https" in forwarded:
            secure = "; Secure"
        return f"{NODE_COOKIE_NAME}=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0{secure}"

    def _cookie_node(self) -> str:
        try:
            jar = http.cookies.SimpleCookie()
            jar.load(self.headers.get("Cookie", ""))
        except Exception:
            return ""
        morsel = jar.get(NODE_COOKIE_NAME)
        return morsel.value if morsel else ""

    def _redirect(self, location: str, cookie_header: str = ""):
        self.send_response(303)
        self.send_header("Location", location)
        self.send_header("Content-Length", "0")
        if cookie_header:
            self.send_header("Set-Cookie", cookie_header)
        self.end_headers()

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Authorization, Content-Type, x-api-key")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.end_headers()

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path == "/web/specul-mark.png":
            raw = SPECUL_MARK_PATH.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "public, max-age=86400")
            self.end_headers()
            self.wfile.write(raw)
            return
        if path in {"/", "/index.html"}:
            self._proxy(public=True, transform="brand")
            return
        if path == "/overview":
            self._html(200, self._home_page())
            return
        if path.startswith("/web/") or path in {"/health", "/favicon.ico", "/apple-touch-icon.png"}:
            self._proxy(public=True, transform="static")
            return
        if path in {"/api/state/stream", "/api/logs/stream"}:
            self._proxy(public=True, transform="state_stream")
            return
        if path == "/lb/login":
            parsed = urllib.parse.urlsplit(self.path)
            query = urllib.parse.parse_qs(parsed.query, keep_blank_values=True)
            passed = query.get("api_key") or query.get("key") or []
            if passed and any(hmac.compare_digest(v, self.state.gateway_key()) for v in passed):
                self._redirect("/lb/", self._login_cookie())
                return
            self._login_page()
            return
        if path == "/lb/logout":
            self._redirect("/lb/login", self._clear_cookie())
            return
        if path.startswith("/lb/node/"):
            self._redirect("/lb/")
            return
        if path in {"/lb", "/lb/"}:
            if not self._authorized():
                self._redirect("/lb/login")
                return
            self._dashboard()
            return
        if path == "/lb/health":
            self._json(200, self.state.public_status())
            return
        if path == "/lb/metrics":
            self._json(200, self.state.public_metrics())
            return
        self._proxy()

    def do_POST(self):
        if self.path.split("?", 1)[0] == "/lb/login":
            body = self._read_body().decode("utf-8", "replace")
            form = urllib.parse.parse_qs(body, keep_blank_values=True)
            values = form.get("api_key") or form.get("key") or []
            key = self.state.gateway_key()
            if key and any(hmac.compare_digest(v, key) for v in values):
                self._redirect("/lb/", self._login_cookie())
                return
            self._login_page("bad key")
            return
        self._proxy()

    def _read_body(self) -> bytes:
        raw_len = self.headers.get("Content-Length", "0").strip()
        try:
            length = int(raw_len or 0)
        except ValueError:
            length = 0
        return self.rfile.read(length) if length > 0 else b""

    def _proxy(self, public: bool = False, transform: str = ""):
        if not public and not self._authorized():
            self._json(401, {"error": "invalid gateway api key"})
            return

        started = time.monotonic()
        self._headers_sent = False
        self._upstream_status = 0
        self._forward_bytes = 0
        client = self.client_address[0] if self.client_address else "?"
        cfip = (self.headers.get("CF-Connecting-IP") or "").strip()
        via = "tunnel" if client in {"127.0.0.1", "::1"} else "lan"
        self._via = via
        self._cfip = cfip
        body = self._read_body()
        stream_flag, max_tokens = request_flags(body)
        self._stream_flag = stream_flag
        self._max_tokens = max_tokens
        raw_path = self.path
        parsed = urllib.parse.urlsplit(raw_path)
        query = urllib.parse.parse_qs(parsed.query, keep_blank_values=True)
        node = (query.pop("node", [None]) or [None])[0]
        if not node:
            node = self._cookie_node() or None
        query.pop("api_key", None)
        query.pop("key", None)
        clean_query = urllib.parse.urlencode(query, doseq=True)
        path = urllib.parse.urlunsplit(("", "", parsed.path, clean_query, parsed.fragment))
        if (self.command == "POST"
                and parsed.path in {"/v1/chat/completions", "/v1/messages", "/v1/responses"}
                and not body):
            meta = {k: self.headers.get(k) for k in (
                "Content-Length", "Transfer-Encoding", "Content-Type",
                "User-Agent", "X-Session-Id", "CF-Connecting-IP")}
            log_bad_request("empty-body", f"client={client} path={parsed.path!r} meta={meta!r}")
            self._json(400, {"error": "bad_request", "detail": "empty request body"})
            return
        # Keep one chat thread on one node so Basalt's prompt cache stays warm.
        affinity_key = "" if node else conversation_key(body, self.headers)

        attempts = self.state.candidates()
        if not attempts:
            self._json(503, {"error": "no healthy Basalt backend", "status": self.state.status()})
            return

        # ?node=... pins the Basalt stats UI to one node; normal API traffic
        # uses weighted least-active with failover.
        if node:
            pinned = next((b for b in attempts if b.name == node), None)
            if pinned is None:
                self._json(503, {"error": f"requested node unavailable: {node}", "status": self.state.status()})
                return
            with self.state.lock:
                pinned.active += 1
            attempts = [pinned]
        else:
            if affinity_key:
                with self.state.lock:
                    prior_node = self.state.affinity.get(affinity_key, ("", 0))[0]
            else:
                prior_node = ""
            chosen = self.state.choose(affinity_key)
            if chosen is None:
                self._json(503, {"error": "no healthy Basalt backend", "status": self.state.status()})
                return
            attempts = [chosen] + [b for b in attempts if b.name != chosen.name]
        for idx, attempt in enumerate(attempts):
            if idx > 0:
                with self.state.lock:
                    if attempt.enabled and attempt.healthy:
                        attempt.active += 1
            try:
                self._forward(attempt, path, body, affinity_key, transform=transform)
                if not prior_node or attempt.name == prior_node:
                    self.state.bind(affinity_key, attempt)
                self.state.release(attempt)
                return
            except Exception as exc:
                self.state.release(attempt)
                elapsed = int((time.monotonic() - started) * 1000)
                if getattr(self, "_headers_sent", False):
                    # Cannot fail over once bytes are already on the wire.
                    log_request(client, self.command, path, attempt.name,
                               self._upstream_status, elapsed, self._forward_bytes,
                               f"mid-stream: {exc}", conv=affinity_key,
                               stream=self._stream_flag, max_tokens=self._max_tokens,
                               via=via, cfip=cfip)
                    self.close_connection = True
                    return
                self.state.mark_down(attempt, str(exc))
                log_request(client, self.command, path, attempt.name,
                            0, elapsed, 0, str(exc), conv=affinity_key,
                            stream=self._stream_flag, max_tokens=self._max_tokens,
                            via=via, cfip=cfip)
                continue

        self._json(502, {"error": "all backend attempts failed", "status": self.state.status()})

    def _forward(self, backend: Backend, path: str, body: bytes, conv: str = "", transform: str = "") -> bool:
        started = time.monotonic()
        client = self.client_address[0] if self.client_address else "?"
        headers = {}
        for k, v in self.headers.items():
            if k.lower() not in SKIP_REQUEST_HEADERS:
                headers[k] = v
        # Do not leak the gateway key to backends.
        headers.pop("Authorization", None)
        headers.pop("x-api-key", None)
        headers.update(backend.auth_headers())
        headers["Host"] = f"{backend.host}:{backend.port}"
        if body:
            headers["Content-Length"] = str(len(body))
        elif self.command == "POST":
            headers["Content-Length"] = "0"

        conn = http.client.HTTPConnection(backend.host, backend.port, timeout=self.state.request_timeout)
        resp = None
        try:
            conn.request(self.command, path, body=body or None, headers=headers)
            resp = conn.getresponse()
            self._upstream_status = resp.status
            content_type = (resp.getheader("Content-Type") or "").lower()
            will_buffer = (transform == "brand" and "text/html" in content_type) or (
                transform == "static" and path.startswith("/web/")
                and path.endswith(("app.js", "topbar.js"))
            )
            is_sse = "text/event-stream" in content_type
            stream_state = {"pending": b""}
            buffered = None
            if will_buffer:
                if transform == "brand" and "text/html" in content_type:
                    buffered = rewrite_brand_html(resp.read())
                elif transform == "static" and path.startswith("/web/") and path.endswith(("app.js", "topbar.js")):
                    buffered = rewrite_brand_js(resp.read())
            self.send_response(resp.status)
            for k, v in resp.getheaders():
                if k.lower() in SKIP_RESPONSE_HEADERS or (will_buffer and k.lower() == "content-length"):
                    continue
                self.send_header(k, v)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Connection", "close")
            self.send_header("X-Specul-Node", "A" if backend.name == "local-rtx5090" else "B")
            if buffered is not None:
                self.send_header("Content-Length", str(len(buffered)))
            self.end_headers()
            self._headers_sent = True
            self.close_connection = True

            if buffered is not None:
                self.wfile.write(buffered)
                self.wfile.flush()
                self._forward_bytes = len(buffered)
                log_request(client, self.command, path, backend.name, resp.status,
                            int((time.monotonic() - started) * 1000), len(buffered),
                            conv=conv, stream=False, max_tokens=0,
                            via=self._via, cfip=self._cfip)
                return True
            # HTTPConnection drops its sock reference once the response owns it.
            sock = getattr(getattr(resp.fp, "raw", None), "_sock", None)
            sent = 0
            while True:
                if is_sse and sock is not None:
                    # Cloudflare cuts a connection after ~100s of silence.
                    # An SSE comment keeps it alive during long prefill/thinking.
                    ready, _, _ = select.select([sock], [], [], SSE_PING_INTERVAL_S)
                    if not ready:
                        self.wfile.write(b": ping\n\n")
                        self.wfile.flush()
                        continue
                chunk = resp.read1(64 * 1024) if is_sse else resp.read(64 * 1024)
                if not chunk:
                    break
                if transform == "state_stream" and is_sse:
                    chunk = sanitize_sse_chunk(chunk, stream_state)
                if not chunk:
                    continue
                self.wfile.write(chunk)
                self.wfile.flush()
                sent += len(chunk)
            self._forward_bytes = sent
            log_request(client, self.command, path, backend.name, resp.status,
                        int((time.monotonic() - started) * 1000), sent, conv=conv,
                        stream=self._stream_flag, max_tokens=self._max_tokens,
                        via=self._via, cfip=self._cfip)
            return True
        finally:
            if resp is not None:
                resp.close()
            conn.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config", nargs="?", default="qwen4-lb-config.json")
    args = ap.parse_args()
    config_path = Path(args.config).resolve()
    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    state = GatewayState(cfg, config_path)
    state.start()
    httpd = ThreadingHTTPServer((state.listen_host, state.listen_port), Handler)
    httpd.state = state  # type: ignore[attr-defined]
    print(f"Qwen4 LB listening on http://{state.listen_host}:{state.listen_port}", flush=True)
    print(json.dumps(state.status(), ensure_ascii=False, indent=2), flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        state.shutdown()
        httpd.server_close()


if __name__ == "__main__":
    main()

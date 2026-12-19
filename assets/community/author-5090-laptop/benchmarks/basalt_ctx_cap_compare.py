"""Compare max-context 512K vs 1M at identical 3x320K load."""

from __future__ import annotations

import json
import statistics
import sys
import time
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import basalt_matrix as bm  # noqa: E402

TARGET = 327680
ROUNDS = 2
MAX_TOKENS = 256
CASES = [("ctx512k", 524288), ("ctx1m", 1048576)]
OUT = HERE / "basalt-ctx-cap-compare.json"
BASE = None


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def stat(values):
    vals = [float(v) for v in values if v is not None]
    if not vals:
        return {"median": None, "mean": None, "min": None, "max": None}
    return {
        "median": round(statistics.median(vals), 3),
        "mean": round(statistics.mean(vals), 3),
        "min": round(min(vals), 3),
        "max": round(max(vals), 3),
    }


def prompt() -> str:
    global BASE
    if BASE is None:
        BASE = bm.build_long_prompt(TARGET)
    return f"Context marker {uuid.uuid4().hex}. " + BASE


def run_round(rnd: int):
    prompts = [prompt() for _ in range(3)]
    t0 = time.perf_counter()
    results, errors = [], []
    with ThreadPoolExecutor(max_workers=3) as ex:
        futs = {ex.submit(bm.chat_once, p, MAX_TOKENS, 1800): i for i, p in enumerate(prompts)}
        for fut in as_completed(futs):
            try:
                results.append(fut.result())
            except Exception as exc:
                errors.append({"index": futs[fut], "error": str(exc)})
    wall = time.perf_counter() - t0
    return {
        "round": rnd,
        "wall_s": round(wall, 3),
        "ok": len(results),
        "errors": errors,
        "prompt_tokens": [r["prompt_tokens"] for r in results],
        "ttft_ms": [round(r["ttft_ms"], 3) for r in results],
        "prompt_tps": [round(r["prompt_tps"], 3) for r in results],
        "decode_tps": [round(r["decode_tps"], 3) for r in results],
        "draft_accept_rate": (
            round(sum(r["draft_accepted"] for r in results) / sum(r["draft_n"] for r in results), 4)
            if sum(r["draft_n"] for r in results) else None
        ),
    }


def main():
    payload = {
        "meta": {
            "created_at": now(),
            "model": bm.MODEL,
            "concurrency": 3,
            "target_tokens_per_request": TARGET,
            "drafter": "dflash2",
            "spec": 6,
            "kv": "int8",
            "rounds": ROUNDS,
            "max_tokens": MAX_TOKENS,
            "cases": dict(CASES),
        },
        "results": [],
    }
    for name, ctx in CASES:
        cfg = bm.CONFIG_DIR / f"ctxcap-{name}.json"
        log = bm.LOG_DIR / f"ctxcap-{name}.log"
        bm.write_config(cfg, 3, 6, "dflash2", ctx)
        print(f"START {name} max_context={ctx} {now()}", flush=True)
        rec = {"name": name, "max_context": ctx, "ok": False, "rounds": [], "started_at": now()}
        proc = None
        try:
            proc = bm.start_server(cfg, log, timeout=300)
            bm.run_concurrency_round(3, 128, f"ctxcap-warm-{name}", timeout=900)
            for rnd in range(1, ROUNDS + 1):
                r = run_round(rnd)
                rec["rounds"].append(r)
                print(
                    f"  round {rnd}: wall={r['wall_s']:.1f}s ok={r['ok']}/3 "
                    f"ttft={stat(r['ttft_ms'])['median']:.0f}ms "
                    f"pp={stat(r['prompt_tps'])['median']:.0f} "
                    f"tg={stat(r['decode_tps'])['median']:.1f}",
                    flush=True,
                )
            rec["ok"] = all(r["ok"] == 3 and not r["errors"] for r in rec["rounds"])
            rec["vram_mib_after"] = bm.nvidia_vram_mib()
            rec["wall_s"] = stat([r["wall_s"] for r in rec["rounds"]])
            rec["ttft_ms"] = stat([v for r in rec["rounds"] for v in r["ttft_ms"]])
            rec["prompt_tps"] = stat([v for r in rec["rounds"] for v in r["prompt_tps"]])
            rec["decode_tps"] = stat([v for r in rec["rounds"] for v in r["decode_tps"]])
            rec["prompt_tokens"] = stat([v for r in rec["rounds"] for v in r["prompt_tokens"]])
            rates = [r["draft_accept_rate"] for r in rec["rounds"] if r["draft_accept_rate"] is not None]
            rec["draft_accept_rate"] = stat(rates)["median"] if rates else None
            kv = [line for line in log.read_text(encoding="utf-8", errors="replace").splitlines() if "[server] kv " in line]
            rec["kv_line"] = kv[-1] if kv else None
        except Exception as exc:
            rec["error"] = str(exc)
            print(f"  ERROR {exc}", flush=True)
        finally:
            bm.stop_server(proc)
            rec["finished_at"] = now()
            payload["results"].append(rec)
            OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"DONE {name} ok={rec['ok']}", flush=True)


if __name__ == "__main__":
    main()

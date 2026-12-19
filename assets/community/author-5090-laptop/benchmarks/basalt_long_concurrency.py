"""8-concurrency × long-context benchmark for Basalt NVFP4.

Runs fresh Basalt server per context length so parked conversations from a
previous length do not affect the next one. Uses DFlash2 spec 6, int8 KV,
1M max-context, PLE in RAM, and unique prompts to avoid prefix-cache reuse.
"""

from __future__ import annotations

import json
import os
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

TARGETS = [
    int(x) for x in os.environ.get("LONG_TARGETS", "32768,65536,131072,262144").split(",")
    if x.strip()
]
CONCURRENCY = int(os.environ.get("LONG_CONCURRENCY", "8"))
SPEC = int(os.environ.get("LONG_SPEC", "6"))
ROUNDS = int(os.environ.get("LONG_ROUNDS", "3"))
MAX_TOKENS = int(os.environ.get("LONG_MAX_TOKENS", "64"))
OUT = HERE / os.environ.get("LONG_OUT", "basalt-long-concurrency.json")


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


_PROMPT_CACHE = {}


def build_unique_prompt(target: int) -> str:
    if target not in _PROMPT_CACHE:
        _PROMPT_CACHE[target] = bm.build_long_prompt(target)
    base = _PROMPT_CACHE[target]
    # Prefix differs per request, so Basalt conversation-cache reuse cannot hide prefill cost.
    return f"Context marker {uuid.uuid4().hex}. " + base


def run_one(target: int, rnd: int) -> dict:
    prompts = [build_unique_prompt(target) for _ in range(CONCURRENCY)]
    t0 = time.perf_counter()
    results, errors = [], []
    with ThreadPoolExecutor(max_workers=CONCURRENCY) as ex:
        futs = {ex.submit(bm.chat_once, p, MAX_TOKENS, 1800): i for i, p in enumerate(prompts)}
        for fut in as_completed(futs):
            try:
                results.append(fut.result())
            except Exception as exc:
                errors.append({"index": futs[fut], "error": str(exc)})
    wall = time.perf_counter() - t0
    prompt_tokens = sum(r["prompt_tokens"] for r in results)
    completion_tokens = sum(r["completion_tokens"] for r in results)
    return {
        "round": rnd,
        "wall_s": round(wall, 3),
        "requests_ok": len(results),
        "requests_error": len(errors),
        "errors": errors,
        "prompt_tokens_total": prompt_tokens,
        "completion_tokens_total": completion_tokens,
        "end_to_end_prompt_tps": round(prompt_tokens / wall, 3) if wall and prompt_tokens else 0,
        "end_to_end_output_tps": round(completion_tokens / wall, 3) if wall and completion_tokens else 0,
        "per_request_ttft_ms": [round(r["ttft_ms"], 3) for r in results],
        "per_request_prompt_tps": [round(r["prompt_tps"], 3) for r in results],
        "per_request_decode_tps": [round(r["decode_tps"], 3) for r in results],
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
            "drafter": "dflash2",
            "spec": SPEC,
            "concurrency": CONCURRENCY,
            "max_context": 1048576,
            "kv": "int8",
            "ple_io": "ram",
            "targets": TARGETS,
            "rounds": ROUNDS,
            "max_tokens": MAX_TOKENS,
            "note": "Fresh server per target; unique prompts; output token cap 64.",
        },
        "results": [],
    }

    for target in TARGETS:
        cfg = bm.CONFIG_DIR / f"longc8-{target}.json"
        log = bm.LOG_DIR / f"longc8-{target}.log"
        bm.write_config(cfg, CONCURRENCY, SPEC, "dflash2", 1048576)
        print(f"START target={target} {now()}", flush=True)
        proc = None
        rec = {"target": target, "ok": False, "rounds": [], "started_at": now()}
        try:
            proc = bm.start_server(cfg, log, timeout=300)
            # Short warm-up only; not measured.
            bm.run_concurrency_round(CONCURRENCY, 128, f"longc8-warm-{target}", timeout=900)
            for rnd in range(1, ROUNDS + 1):
                result = run_one(target, rnd)
                rec["rounds"].append(result)
                print(
                    f"  round {rnd}: wall={result['wall_s']:.1f}s "
                    f"ok={result['requests_ok']}/{CONCURRENCY} "
                    f"ttft_med={stat(result['per_request_ttft_ms'])['median']:.0f}ms "
                    f"e2e_prompt={result['end_to_end_prompt_tps']:.0f} "
                    f"decode={stat(result['per_request_decode_tps'])['median']:.1f}",
                    flush=True,
                )
            rec["vram_mib_after"] = bm.nvidia_vram_mib()
            rec["ok"] = all(r["requests_ok"] == CONCURRENCY and not r["errors"] for r in rec["rounds"])
            rec["wall_s"] = stat([r["wall_s"] for r in rec["rounds"]])
            rec["ttft_ms"] = stat([v for r in rec["rounds"] for v in r["per_request_ttft_ms"]])
            rec["prompt_tps"] = stat([v for r in rec["rounds"] for v in r["per_request_prompt_tps"]])
            rec["decode_tps"] = stat([v for r in rec["rounds"] for v in r["per_request_decode_tps"]])
            rec["end_to_end_prompt_tps"] = stat([r["end_to_end_prompt_tps"] for r in rec["rounds"]])
            rec["end_to_end_output_tps"] = stat([r["end_to_end_output_tps"] for r in rec["rounds"]])
            rec["draft_accept_rate_mean"] = round(
                statistics.mean([r["draft_accept_rate"] for r in rec["rounds"] if r["draft_accept_rate"] is not None]),
                4,
            ) if any(r["draft_accept_rate"] is not None for r in rec["rounds"]) else None
        except Exception as exc:
            rec["error"] = str(exc)
            print(f"  ERROR {exc}", flush=True)
        finally:
            bm.stop_server(proc)
            rec["finished_at"] = now()
            payload["results"].append(rec)
            OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"DONE target={target} ok={rec['ok']} {now()}", flush=True)


if __name__ == "__main__":
    main()

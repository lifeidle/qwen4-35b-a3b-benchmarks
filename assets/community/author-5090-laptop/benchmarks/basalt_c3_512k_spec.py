"""DFlash2 spec sweep at 3 concurrent requests × 512K context each.

Fresh Basalt server per spec. Uses unique prompt prefixes to avoid prefix-cache
reuse, warms kernels with a short round, then runs two measured rounds.
"""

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

CONCURRENCY = 3
TARGET = 524288
MAX_TOKENS = 256
ROUNDS = 2
SPECS = list(range(0, 9))
OUT = HERE / "basalt-c3-512k-spec-sweep.json"
PROMPT_CACHE = None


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


def unique_prompt() -> str:
    global PROMPT_CACHE
    if PROMPT_CACHE is None:
        PROMPT_CACHE = bm.build_long_prompt(TARGET)
    return f"Context marker {uuid.uuid4().hex}. " + PROMPT_CACHE


def run_round(spec: int, rnd: int) -> dict:
    prompts = [unique_prompt() for _ in range(CONCURRENCY)]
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
    total_prompt = sum(r["prompt_tokens"] for r in results)
    total_out = sum(r["completion_tokens"] for r in results)
    draft_n = sum(r["draft_n"] for r in results)
    accepted = sum(r["draft_accepted"] for r in results)
    predicted_ms = [
        r["completion_tokens"] / r["decode_tps"] * 1000
        for r in results if r.get("decode_tps")
    ]
    return {
        "round": rnd,
        "wall_s": round(wall, 3),
        "requests_ok": len(results),
        "requests_error": len(errors),
        "errors": errors,
        "prompt_tokens_total": total_prompt,
        "completion_tokens_total": total_out,
        "end_to_end_prompt_tps": round(total_prompt / wall, 3) if wall and total_prompt else 0,
        "end_to_end_output_tps": round(total_out / wall, 3) if wall and total_out else 0,
        "aggregate_decode_tps_after_prefill": round(total_out / (max(predicted_ms) / 1000), 3) if predicted_ms and max(predicted_ms) else 0,
        "per_request_actual_prompt_tokens": [r["prompt_tokens"] for r in results],
        "per_request_ttft_ms": [round(r["ttft_ms"], 3) for r in results],
        "per_request_prompt_tps": [round(r["prompt_tps"], 3) for r in results],
        "per_request_decode_tps": [round(r["decode_tps"], 3) for r in results],
        "draft_n": draft_n,
        "draft_accepted": accepted,
        "draft_accept_rate": round(accepted / draft_n, 4) if draft_n else None,
    }


def main():
    payload = {
        "meta": {
            "created_at": now(),
            "model": bm.MODEL,
            "drafter": "dflash2",
            "concurrency": CONCURRENCY,
            "target_context_per_slot": TARGET,
            "max_context": 1048576,
            "kv": "int8",
            "ple_io": "ram",
            "max_tokens": MAX_TOKENS,
            "rounds": ROUNDS,
            "specs": SPECS,
            "note": "Fresh server per spec; unique prompt prefix; short warm-up before measured rounds.",
        },
        "results": [],
    }
    for spec in SPECS:
        rec = {"spec": spec, "ok": False, "rounds": [], "started_at": now()}
        cfg = bm.CONFIG_DIR / f"c3-512k-spec{spec}.json"
        log = bm.LOG_DIR / f"c3-512k-spec{spec}.log"
        bm.write_config(cfg, CONCURRENCY, spec, "dflash2", 1048576)
        print(f"START spec={spec} {now()}", flush=True)
        proc = None
        try:
            proc = bm.start_server(cfg, log, timeout=300)
            bm.run_concurrency_round(CONCURRENCY, 128, f"c3-512k-warm-{spec}", timeout=900)
            for rnd in range(1, ROUNDS + 1):
                r = run_round(spec, rnd)
                rec["rounds"].append(r)
                print(
                    f"  round {rnd}: wall={r['wall_s']:.1f}s ok={r['requests_ok']}/{CONCURRENCY} "
                    f"ttft={stat(r['per_request_ttft_ms'])['median']:.0f}ms "
                    f"pp={r['end_to_end_prompt_tps']:.0f} "
                    f"tg={stat(r['per_request_decode_tps'])['median']:.1f}",
                    flush=True,
                )
            rec["vram_mib_after"] = bm.nvidia_vram_mib()
            rec["ok"] = all(r["requests_ok"] == CONCURRENCY and not r["errors"] for r in rec["rounds"])
            rec["wall_s"] = stat([r["wall_s"] for r in rec["rounds"]])
            for key, field in [
                ("ttft_ms", "per_request_ttft_ms"),
                ("prompt_tps", "per_request_prompt_tps"),
                ("decode_tps", "per_request_decode_tps"),
                ("actual_prompt_tokens", "per_request_actual_prompt_tokens"),
            ]:
                rec[key] = stat([v for r in rec["rounds"] for v in r[field]])
            rec["end_to_end_prompt_tps"] = stat([r["end_to_end_prompt_tps"] for r in rec["rounds"]])
            rec["end_to_end_output_tps"] = stat([r["end_to_end_output_tps"] for r in rec["rounds"]])
            rec["aggregate_decode_tps_after_prefill"] = stat([r["aggregate_decode_tps_after_prefill"] for r in rec["rounds"]])
            rates = [r["draft_accept_rate"] for r in rec["rounds"] if r["draft_accept_rate"] is not None]
            rec["draft_accept_rate_mean"] = stat(rates)["median"] if rates else None
        except Exception as exc:
            rec["error"] = str(exc)
            print(f"  ERROR {exc}", flush=True)
        finally:
            bm.stop_server(proc)
            rec["finished_at"] = now()
            payload["results"].append(rec)
            OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"DONE spec={spec} ok={rec['ok']} {now()}", flush=True)


if __name__ == "__main__":
    main()

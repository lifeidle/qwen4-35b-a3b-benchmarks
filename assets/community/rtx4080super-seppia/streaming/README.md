# RTX 4080 SUPER 16GB · Qwen4-35B-A3B streaming follow-up

**223.23 and 224.21 tok/s end to end** in two control passes on 2026-12-12. Each pass streamed three sequential responses of 768 tokens through a Mac mini router to a single Windows GPU. Overlapping shared-expert work on cache-backed layers reached **227.44 tok/s** once (+1.4% vs the first control). It saved no consistent time on two longer report requests.

The [original 100.03 tok/s result](../README.md) used Seppia v0.6.3, 12 short requests capped at 128 output tokens and an 8K context. Longer outputs amortize prefill and request overhead. The build, prompts, context capacity and memory settings also changed. A direct speedup ratio between the two experiments would be misleading.

## Single-stream throughput

Each row covers the same Python, English and Chinese prompts in that order. All three hit the 768-token limit. E2E = 2,304 output tokens divided by the sum of the three client wall times. The median time to first visible text (TTFT) uses just those three requests.

| Run in execution order | Change from control | Wall (s) | E2E (tok/s) | TTFT P50 (ms) |
|---|---|---:|---:|---:|
| control | All experimental switches off | 10.2762 | 224.21 | 149.0 |
| profile | Layer and speculative-round tracing | 10.9687 | 210.05 | 150.8 |
| draft | DFlash2 single-step cost ratio 0.80 → 0.72 | 12.6387 | 182.30 | 161.4 |
| overlap | Shared-expert overlap on cache-backed layers | 10.1300 | 227.44 | 159.4 |
| repeat | Restore control settings | 10.3213 | 223.23 | 172.1 |

Tracing reduced throughput by 6.3% relative to the first control. Use that pass only for attribution. The stricter draft setting changed all three text outputs and both reports. Each candidate ran once, so the small overlap gain needs replication.

## Pi request replay

Client wall time in seconds, including prefill. Two tool requests used automatic tool selection and ended when the streamed call was complete. No tools ran. Both reports used the same three days of fictitious market data. The T3 and Orca Pi prefixes and tool schemas are private, so these rows provide workload context only.

| Request | Input tokens | Control output tokens | Control (s) | Overlap (s) | Repeat (s) |
|---|---:|---:|---:|---:|---:|
| T3 · read | 3,076 | 41 | 2.603 | 2.716 | 2.650 |
| T3 · HTML report | 3,228 | 955 | 5.254 | 5.256 | 5.223 |
| Orca · web_search | 1,883 | 46 | 1.584 | 1.536 | 1.558 |
| Orca · Chinese brief | 2,014 | 378 | 3.150 | 3.145 | 3.112 |

All seven output hashes matched the first control in the overlap, profile and repeat passes. The separate 12-question exact-answer check returned the same answers and only 5/12 passes for control, draft and overlap. This small check cannot establish general quality equivalence.

## What limited report generation?

In the profile pass, a first-token rejection was more than twice as frequent on the Chinese brief as on HTML. The conditional rejection rate counts only rounds where the first proposal passed and a second was tested. Timings are means over rounds with proposals. Gated DeltaNet (GDN), routed experts and expert cache fill are components of the target forward pass.

| Task | First rejected | Second rejected given first accepted | Target (ms) | GDN (ms) | Routed experts (ms) | Fill (ms) |
|---|---:|---:|---:|---:|---:|---:|
| HTML | 37/207 (17.9%) | 30/166 (18.1%) | 13.266 | 2.744 | 3.274 | 2.351 |
| Chinese brief | 64/144 (44.4%) | 23/72 (31.9%) | 10.716 | 2.655 | 2.651 | 0.963 |

GDN and routed experts together took 45–50% of target time on these two requests. That makes both worth profiling further before changing the draft policy.

## Setup and measurement

- One RTX 4080 SUPER 16GB, native Windows, CUDA 12.8. Qwen4-35B-A3B UD-IQ4_XS GGUF, Seal2 KV and DFlash2 throughout.
- Local experimental Seppia build `c1376ee` based on `6955820`. Executable SHA-256 `4cf4108a3569c4581c05ae62d526abc5e60329c6372aaa70200781c82282c4c0`. The custom patches and binary are outside this data contribution. The switches below require that build. Exact reproduction with stock Seppia is unverified.
- 131,072-token context capacity. Actual mixed inputs were 70, 73 and 74 tokens. Host pin limit 8,704 MiB. The MoE cache held 126/256 slots across 19 layers with 8.17 GiB pinned on the host. All 35 requests reported zero reused prompt tokens.

```powershell
$env:SEPPIA_HOST_PIN_LIMIT_MB = '8704'
& $seppia serve $model --model-id qwen4-35b-a3b --host 127.0.0.1 --port 8080 `
  --quant kv=seal2 --ctx 131072 --embed-host --vram-budget 14gb --moe-host-mb 4000 `
  --drafter dflash2 --drafter-path $draft --kv-host-budget off --kv-disk off `
  --cors-origin off --prefill-chunk 256
```

The command uses path variables and an example port. The control used `SEPPIA_Q4_C0_RATIO=0.80` and `SEPPIA_Q4_FILL_BLOCKS=16`. The draft pass changed only the ratio to `0.72`. The overlap pass enabled only `SEPPIA_Q4_CACHED_OVERLAP=1`, moving shared-expert computation to an auxiliary CUDA stream on layers with active expert caching. The profile pass enabled `SEPPIA_Q4_TRACE=1` and `SEPPIA_Q4_TRACE_MOE=1`.

The client ran on the Mac mini and sent one streaming POST at a time to the router's `/v1/chat/completions`. It used `temperature=0`, `enable_thinking=false`, `stream=true` and `stream_options.include_usage=true`. Each pass began with an untimed “Reply with a short greeting.” request capped at 24 tokens. The three mixed requests each had a single user message. Pi replays followed with limits of 192 tokens for calls and 1,800 for reports.

Timing started immediately before POST and ended at SSE `[DONE]`. It includes the router, network, prefill and generation. It excludes server startup, warm-up, subsequent stats polling and UI rendering.

<details>
<summary>Exact mixed prompts</summary>

**python**

> Write a complete typed Python 3 module implementing a bounded in-memory LRU cache with TTL, an injected clock, explicit concurrency guarantees, and a unittest suite. Include edge cases for expiration, capacity, and replacement. Output code only.

**prose**

> Write a detailed practical runbook of at least 900 words for a small engineering team releasing an API change. Include preparation, deployment steps, metrics and thresholds, rollback steps, and an incident handoff. Include concrete examples and no placeholders.

**chinese**

> 写一份详细的中文复盘和行动方案，至少一千字。主题是小团队如何缩短上线后发现故障的时间。分事前准备、上线观察、分级处置、回滚与复盘五节。给出具体阈值、角色分工、检测办法和例子。

</details>

## Data checks

[requests.csv](requests.csv) contains all 35 timings. [runs.csv](runs.csv) aggregates the first three tasks per pass and lists the four Pi latencies separately. For example, the control delivered 2,304 tokens in 10.27615046 s, or 224.21 tok/s.

- `first_delta_s` measures time to the first nonempty text or tool-call delta. `prefill_s` and `decode_s` come from the server.
- `matches_control` compares SHA-256 of text for the mixed tasks and serialized text plus tool calls for Pi. A value of 1 means an exact match to the same task in the control.
- The server stats reported `cancelled` despite complete SSE streams. Both finish fields are preserved. Every stream delivered a finish reason, usage and `[DONE]`, and all output counts matched the server's generated-token counts. The reason for the status discrepancy is unresolved.

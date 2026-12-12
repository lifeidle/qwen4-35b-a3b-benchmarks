# Qwen4-35B-A3B on RTX 4080 SUPER 16GB with native Windows Seppia

> Contributed by [@luckiday](https://github.com/luckiday) via [PR #3](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/pull/3). Thank you for the three independent runs, per-request timings and an honest account of the host-memory constraint.

**About 100 tok/s end to end** on one RTX 4080 SUPER with Seppia v0.6.3 and DFlash2. Across three independent runs of the same 12 short requests, the median was **100.03 tok/s end to end**, **127.50 tok/s during decode**, and **219.6 ms TTFT P50**.

Measured 2026-12-08. Successful runs required temporarily freeing Windows host memory. With the usual background processes restored, both 5,600 MiB retries failed to load the model during MoE allocation.

See the [768-token streaming follow-up](streaming/README.md) for a separate experiment with a modified Seppia build and longer outputs.

## Results

| Run | Prefill for 12 requests (s) | Decode (tok/s) | End-to-end (tok/s) | TTFT P50 / P90 (ms) |
|---|---:|---:|---:|---:|
| 1 | 3.357 | 129.16 | 101.13 | 214.1 / 458.3 |
| 2 | 3.431 | 115.36 | 92.11 | 219.6 / 464.0 |
| 3 | 3.369 | 127.50 | 100.03 | 219.8 / 461.0 |
| **Median** | **3.369** | **127.50** | **100.03** | **219.6 / 461.0** |

The 5,600 MiB host-pinning cap reduced the expert-cache plan from 19 layers to 9. Median prefill for the batch was 3.37 s, versus 38.42 s in the earlier three default runs. Two further default runs varied substantially, at 53.03 and 124.85 tok/s end to end.

## Setup and reproduction

- Single RTX 4080 SUPER (16 GiB), 32 GB host RAM, native Windows 11, NVIDIA driver 610.88, and the official Windows x86-64 [Seppia v0.6.3 release](https://github.com/sfumato-ai/seppia/releases/tag/v0.6.3) (`d42194a`).
- [Unsloth UD-IQ4_XS GGUF](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF) (`93903a4`), [RadixArk DFlash2](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2) (`cb9d9b2`), and Seal2 KV. The configured context was 8,192 tokens, with actual inputs of 32–736 tokens.
- [llm-serving-bench v3.3](https://huggingface.co/datasets/Francesco/llm-serving-bench), first two prompts from each of six short-suite categories, processed serially. Each run processed 3,197 input tokens and generated 1,521 output tokens. Native runs were checked for token counts. Output quality was outside this test.

Set `$seppia` to the Windows binary, `$model` to the first GGUF shard, `$draft` to the DFlash2 directory, and `$bench` to the directory containing the v3.3 `short.jsonl`. Use a fresh process and a different JSON output file for each trial.

```powershell
$env:SEPPIA_HOST_PIN_LIMIT_MB = '5600'
$benchArgs = @(
  '--ctx', '8192', '--quant', 'kv=seal2', '--embed-host',
  '--vram-budget', '14gb', '--moe-host-mb', '4000',
  '--drafter', 'dflash2', '--drafter-path', $draft,
  '--suite', 'short', '--bench-dir', $bench, '--limit', '2',
  '--tokens', '128', '--temperature', '0', '--json', 'native-run.json'
)
& $seppia bench $model @benchArgs
```

## Scope and caveats

- Short prompts only (32–736 input tokens): this is not a long-context or regular-chat throughput claim. The end-to-end rate excludes startup and warmup.
- The tuned runs required temporarily freeing Windows host memory. At the same 5,600 MiB cap with the usual background processes restored, both retries failed during model loading (MoE allocation).
- Peak VRAM for the tuned runs was not recorded; the host-pinning cap was 5,600 MiB. Output quality was outside the test.
- One machine, one OS, one engine build; no cross-GPU claim. Three independent runs of the same 12-request suite, not three different workloads.

## Original data

[Run data](runs.csv) · [Request timings](requests.csv). End-to-end rate divides generated tokens by the sum of prefill and decode times for the 12 requests. Decode and TTFT are from the CLI. The short-prompt prefill rate is computed from observed input tokens and prefill time.

## Provenance

Collected by [@luckiday](https://github.com/luckiday) on 2026-12-08 on a single RTX 4080 SUPER 16GB (native Windows 11) machine, and contributed via [PR #3](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/pull/3) on 2026-12-08. The maintainer added the cross-links, attribution and hardware-lookup / matrix rows; every measurement number above is unchanged from the contributor's original report.

# Apple M4 32 GiB, CPU only: Qwen4-35B-A3B UD-IQ3_XXS via llama.cpp b13709

Reported by [@WalkeYu](https://github.com/WalkeYu) in [issue #6](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/issues/6) on 2026-12-26. Codex submitted on behalf of the maintainer of [Context Lab](https://contextlab.jimyu925.com/#local), where the prompts, outputs and checks are documented.

Median server-reported decode rate: **14.734 tok/s** across 10 short coding requests (range **12.821–15.086**). Prompts were only 90–350 tokens long.

| Setting | Value |
| --- | --- |
| Model | Unsloth Qwen4-35B-A3B GGUF, UD-IQ3_XXS, both shards at revision `3260a77d6f04ad2a5b227b1915b6a1d148140fad` |
| Runtime | llama.cpp b13709 (`4d2408eae`), macOS 26.5.2 arm64, 25 Dec 2026 UTC |
| Offload | `--device none --gpu-layers 0 --no-kv-offload`, MTP off |
| CPU | 4 generation threads, 4 batch threads, batch and microbatch 128, mmap, no repack |
| Context | 8192 tokens, F16 K/V, one slot, prompt caching off, 2048-token output cap |
| Sampling | Temperature 0, seed 42, bundled Jinja chat template, reasoning on, low effort and a 256-token thinking budget requested |

The two sessions (A–F and G–J) each had one manual warm-up. Each task used a fresh chat and one measured request. The 10 requests took **317.681 seconds** in total, excluding model loading and warm-ups. All had zero cached prompt tokens and stopped normally.

```csv
task,prompt_n,prompt_ms,predicted_n,predicted_ms,predicted_per_second,elapsed_s
A,90,5806.685,90,6941.886,12.820723,12.749731
B,91,3052.902,63,4339.258,14.288157,7.393332
C,109,3627.438,183,12380.251,14.700833,16.008839
D,279,9453.643,689,46589.648,14.767229,56.045434
E,350,10295.945,480,32218.367,14.867296,42.516561
F,316,9426.535,390,26681.185,14.579562,36.110460
G,115,6810.689,173,12359.507,13.916413,19.171134
H,121,3707.926,103,6815.936,14.964929,10.524896
I,318,10816.744,523,34671.775,15.055474,45.490039
J,342,9686.851,936,61979.800,15.085560,71.670650
```

Raw data also saved as [requests.csv](requests.csv).

The median gives each request equal weight. The `predicted_per_second` values come from the server's response timings. For this build, `1000 * (predicted_n - 1) / predicted_ms` reproduces each rate within rounding. The last column is elapsed request time, including prompt processing.

A/B/C/G/H were exact-output traces and D/E/F/I/J were two-file repairs. All 10 passed the local checks. This was a small custom workload with one observation per task. Background load, power mode and temperature were uncontrolled. Keep these timings separate from fixed-length llama-bench, Metal, speculative decoding and long-context runs.

## Provenance

Collected by [@WalkeYu](https://github.com/WalkeYu) (Codex on behalf of the maintainer of [Context Lab](https://contextlab.jimyu925.com/#local)) and contributed via [issue #6](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/issues/6) on 2026-12-26. The maintainer added the matrix row, speed-chart entry, cross-links and attribution; every measurement number above is unchanged from the contributor's original report.

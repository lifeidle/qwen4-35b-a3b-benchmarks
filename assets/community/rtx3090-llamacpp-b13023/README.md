# Qwen4-35B-A3B on one RTX 3090 with llama.cpp

> Contributed by [@2409324124](https://github.com/2409324124) via [PR #1](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/pull/1). Thank you for running and documenting these measurements.

Measured on 2026-12-06. This run varies actual input length and MTP max draft depth on the same machine. At 131,072 input tokens, depth 2 raised median decode throughput from 43.627 to 70.068 tok/s. Median end-to-end time went from 68.844 to 70.369 seconds for a 256-token response because prefill dominated.

## Setup

- One RTX 3090 (24 GiB), Intel Xeon Max 9470C, 62 GiB usable host RAM, Ubuntu 24.04 LTS x86-64, NVIDIA driver 595.112.07.
- Stock [llama.cpp b13023](https://github.com/ggml-org/llama.cpp/releases/tag/b13023) (7258196bf), CUDA 12.8. Target was ggml-org Q4_K_M and the optional draft head was Q8_0 from the same [GGUF repository](https://huggingface.co/ggml-org/Qwen4-35B-A3B-GGUF). The PLE embedding tensor was kept on the CPU.
- The 16,384-token slot used f16 K/V and GPU-resident expert weights. The 132,096-token slot used Q8_0 K/V and put routed expert weights for the first four layers on the CPU. Loading the MTP head with all experts on GPU ran out of VRAM at that slot size. No GPU expert cache was configured.
- VRAM in the CSV is board-wide usage sampled just after generation with `nvidia-smi`. It is the maximum of these samples in the summary. The run did not collect a continuous peak trace.

## Method

- Single-request, warmed `llama-server` runs. The three prompts at each length were a Chinese incident-analysis task, a Chinese handoff summary, and an English Python coding task over synthetic records. They are three different workloads, measured identically across depths. No quality score was collected.
- `/apply-template` set reasoning to off. `/tokenize` supplied exact token-ID input arrays. Native streaming `/completion` used `temperature: 0`, `seed: 42`, `n_predict: 256` and `cache_prompt: false`. Each measured request processed its full prompt and returned all 256 generated tokens.
- TTFT is wall-clock time from sending the request to the first SSE event with generated text. Prefill and decode rates are llama-server's final `timings.prompt_per_second` and `timings.predicted_per_second`. Draft acceptance is accepted tokens divided by proposed tokens. The CSV's decode gain is the median of the per-workload gains against matched MTP-off runs.
- See [all 32 configurations](summary.csv) and [all 96 requests](runs.csv).

## 128K input results

| MTP max depth | Prefill tok/s | Decode tok/s | TTFT (ms) | Total (ms) | Accepted / proposed | Board VRAM sampled (MiB) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 2081.853 | 43.627 | 62994.079 | 68844.44 | 0 / 0 | 21533 |
| 1 | 1992.121 | 66.846 | 65830.922 | 70048.328 | 347 / 417 | 23767 |
| 2 | 1986.161 | 70.068 | 66027.581 | 70369.437 | 432 / 663 | 23769 |
| 3 | 1975.219 | 60.058 | 66395.007 | 70961.817 | 449 / 940 | 23769 |

## Launch flags

Set `MODEL_DIR` to the directory with the three Q4_K_M shards, Q8_0 vision projector and Q8_0 MTP sidecar. The example shows depth 2 at the long slot size.

```bash
llama-server \
  --model "$MODEL_DIR/Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf" \
  --mmproj "$MODEL_DIR/mmproj-Qwen4-35B-A3B-Q8_0.gguf" --no-mmproj-offload \
  --host 127.0.0.1 --port 18080 --alias qwen4-35b-a3b \
  --ctx-size 132096 --parallel 1 --threads 24 --n-gpu-layers all --fit off \
  --override-tensor per_layer_token_embd=CPU --n-cpu-moe 4 \
  --flash-attn on --cache-type-k q8_0 --cache-type-v q8_0 \
  --spec-type draft-mtp --spec-draft-n-max 2 --spec-draft-ngl all \
  --spec-draft-model "$MODEL_DIR/mtp-Qwen4-35B-A3B-Q8_0.gguf" \
  --spec-draft-type-k q8_0 --spec-draft-type-v q8_0 \
  --cache-ram 0 --no-context-shift --offline
```

For the off baseline, use `--spec-type none` and omit all `--spec-draft-*` flags. For the 16,384-token slot, remove `--n-cpu-moe 4`, use the defaults of f16 K/V for target and draft, and leave Flash Attention on auto. The measured runs used the default logical batch size of 2,048 and microbatch size of 512.

## Provenance

Collected by [@2409324124](https://github.com/2409324124) on 2026-12-06 on a single RTX 3090 24 GiB machine, and contributed via [PR #1](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/pull/1). The maintainer added cross-links and the hardware-lookup / chart rows; every measurement number above is unchanged from the contributor's original report.

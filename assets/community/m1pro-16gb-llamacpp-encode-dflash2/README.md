# Qwen4-35B-A3B-Unbound v1.4 on Apple M1 Pro 16 GB with patched llama.cpp + DFlash2

> Contributed by [@what-name](https://github.com/what-name). Derivative uncensored dynamic 2-bit quant (`Qwen4-35B-A3B-Unbound v1.4 by nokeep`) with custom-trained `EnCode` `DFlash2` drafter — marked `⚠️` and kept distinct from official Alibaba base weights.

Measured on 2026-12-16 on a base 16 GB Apple M1 Pro (14-core GPU, 200 GB/s unified memory, stock `12,124 MiB` Metal wired cap, zero `sudo`) at a full **131,072-token** allocated slot (`q4_0` KV, `bf16` draft KV, `-ncmoe 2`).

## Setup

- **Hardware:** Apple M1 Pro (8-core CPU: 6P+2E, 14-core GPU), 16 GB unified memory, macOS 27.2.1 (`26B131`), stock Metal wired limit (no `sysctl` override). Note: normal desktop apps were open during the sweep; system-wide wired memory peaked at `13.08 GB` (`vm_stat`).
- **Engine:** Patched `llama.cpp` ([`what-name/llama.cpp` branch `mac-16gb-v2`](https://github.com/what-name/llama.cpp/tree/mac-16gb-v2), commit `eac0929`): bundles Metal sparse attention PR [`ggml-org/llama.cpp#34806`](https://github.com/ggml-org/llama.cpp/pull/34806) (inline `kv_rows` in 8x8 simdgroup FA + `ggml_internal_top_k_rows`), `#33695` (`attn_mix` tap), `#34202` (shared target/draft compute buffer), `#34165` (direct shared-memory `memcpy`), `#34110`, `#34042`, `#33645`, `#33976` (PLE RAM cache), and `#30047`.
- **Weights & drafter ([`oyacaro/Qwen4-35B-A3B-Unbound-v1.4-16GB-EnCode-GGUF`](https://huggingface.co/oyacaro/Qwen4-35B-A3B-Unbound-v1.4-16GB-EnCode-GGUF)):**
  - Main model: `Qwen4-35B-A3B-Unbound-v1.4-16GB-EnCode.gguf` (`10.26 GiB`, `9.76 GiB` GPU, dynamic 2-bit mixed precision keeping all 256/256 experts intact: `IQ2_XS`/`IQ2_XXS` routed experts, `Q5_K`/`Q6_K`/`Q8_0` attention/GDN/shared/HC/embeddings/head).
  - Engram table: unmodified `engram/Qwen4-35B-A3B-Unbound-engram-IQ4_NL.gguf_file` (`10.73 GiB`, streamed from SSD via `--ple --lazy-mode on`).
  - Drafter: custom Apache-2.0 `dflash2/Qwen4-35B-A3B-Unbound-v1.4-16GB-EnCode-DFlash2-Q4_0.gguf` (`222.8 MiB`, fine-tuned from `dymoo` `attn_mix` base over 5.80M English/code/CLI tokens directly on exact Top-64+tail logits from this 16 GB quant).

## Method

- Warmed `llama-server`, single slot (`-np 1`, `-c 131072`, `-cram 0`, `-ctxcp 1`), cold prompt cache (`cache_prompt: false`).
- Exact tokenized prompt lengths (`1,024`, `4,096`, `16,384`, `32,768` tokens) built via `/apply-template` (`enable_thinking: false`) + `/tokenize` across two English workloads (`incident_audit` and `python_code`), generating `256` tokens at `temperature: 0`, `seed: 42`.
- Matched plain-AR (`DFlash2 off`) baseline measured on the exact same quant, flags, and workloads at `1,024` and `4,096` tokens.
- Four additional short high-thinking probes (`math`, `python`, `rust`, `english`, `temp: 0.7`, `max_tokens: 350`, `seed: 42`, cold cache) plus a 3/3 deterministic quality gate (`temp: 0`).
- See [summary.csv](summary.csv) and [runs.csv](runs.csv).

## Cold-cache results (`131,072` slot allocated, `-ncmoe 2`)

| Prompt tokens | DFlash2 | Samples | Prefill tok/s | Decode tok/s | TTFT (ms) | Draft accept % | Decode gain vs off | Max system wired (GB) |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1,024 | off | 2 | 236.2 | 28.23 | 4,380.4 | - | 0.0% | 12.72 |
| 1,024 | on | 2 | 249.1 | **35.10** (`36.70` python) | 4,114.7 | 66.7% | **+24.3%** | 12.99 |
| 4,096 | off | 2 | 275.4 | 27.35 | 14,880.4 | - | 0.0% | 12.72 |
| 4,096 | on | 2 | 236.3 | **30.06** (`35.37` python) | 17,357.6 | 68.3% | **+9.7%** (`+28.0%` python) | 13.08 |
| 16,384 | on | 1 | 220.6 | **27.53** | 74,299.4 | 62.2% | - | 13.08 |
| 32,768 | on | 1 | 221.4 | **28.26** | 148,035.9 | 66.1% | - | 13.00 |

- **High-thinking probes (`temp=0.7`, `350` output tokens, `-ncmoe 2`):** `math` **40.51 tok/s** (72.3% draft acc), `python` **28.59 tok/s**, `rust` **27.69 tok/s**, `english` **27.78 tok/s** (4-task mean **31.14 tok/s**).
- **Quality gate (`temp=0`, cold cache):** `3/3` passed (`137 * 249 + 83 = 34196`, iterative Python `fib(n)` executed & asserted, 4-person age ordering `Charlie, Bob, Alice, Diana`).
- **Full quant capability benchmarks (same exact GGUF file):** HumanEval `90.9%` (`149/164`), HumanEval+ `85.4%`, Tool-Eval-Bench v3.2.0 Hard `86.7%` (`189/218`), MMLU-300 `74.0%` (`222/300`), GPQA Diamond `72.2%` (`143/198`, `0` loops), MBPP `86.2%`, `0/12` refusals/CJK leaks.

## Launch flags

```bash
LLAMA_QWEN4_PLE_CACHE=1 GGML_METAL_GDN_LANES8=1 llama-server \
  -m Qwen4-35B-A3B-Unbound-v1.4-16GB-EnCode.gguf \
  --ple engram/Qwen4-35B-A3B-Unbound-engram-IQ4_NL.gguf_file \
  --host 127.0.0.1 --port 8080 \
  --load-mode none --lazy-mode on -fit off \
  -ngl 99 -ot "token_embd=CPU" -ncmoe 2 \
  -np 1 -c 131072 -b 512 -ub 256 \
  -fa on -ctk q4_0 -ctv q4_0 \
  -cram 0 -ctxcp 1 --jinja \
  --temp 0.7 --top-p 0.95 --top-k 20 --min-p 0.05 \
  --spec-type draft-dflash2 \
  -md dflash2/Qwen4-35B-A3B-Unbound-v1.4-16GB-EnCode-DFlash2-Q4_0.gguf \
  -ctkd bf16 -ctvd bf16 \
  --spec-draft-n-ubatch 16 --spec-draft-n-max 6 \
  --spec-draft-p-min 0.55 --spec-draft-sampling greedy
```

For the `DFlash2 off` baseline, omit all `--spec-*`, `-md`, `-ctkd`, and `-ctvd` flags. On an idle 16 GB M1 Pro without background browser tabs, `-ncmoe 1 -b 1024 -ub 512` further increases decode and prefill throughput.

## Provenance

Collected by [@what-name](https://github.com/what-name) on 2026-12-16 on a single Apple M1 Pro 16 GB MacBook Pro (`macOS 27.2.1`).

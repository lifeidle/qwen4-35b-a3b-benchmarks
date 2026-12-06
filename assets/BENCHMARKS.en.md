# Qwen4-35B-A3B benchmark matrix: quantization × hardware × engine

简体中文 · [English](BENCHMARKS.en.md) · Back to [README](../README.en.md)

> Method: every number is taken from a public GitHub / Hugging Face repo, official model card or community report and kept as reported - **no cross-source recalculation**. Higher tok/s is better. Quality columns keep each source's own metric (accuracy / KLD / Top-1 / agreement).
> Prompt length, KV precision, reasoning effort and batch size differ between sources; check the "Context / conditions" column before comparing.

## 0. Author's own run: RTX 5090 Laptop 24GB

> **Measured by this repo's author**, source: [lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB](https://github.com/lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB). llama.cpp b12973, Windows x64 CUDA 13.5, UD-IQ4_XS, MTP depth 1, Q8 KV, 32K context, engram/PLE table in host RAM. One run per scenario; the source repo estimates +/-5-10% error.

| Scenario | Prompt tok | Completion tok | Prefill tok/s | Decode tok/s | Notes |
| --- | ---: | ---: | ---: | ---: | --- |
| Short chat, cold | 38 | 99 | 126.6 | 89.8 | draft 40/59 accepted |
| Short chat, warm | 30 | 31 | 50.6 | 84.2 | Too few output tokens, overhead dominates |
| Prompt 2K | 2,127 | 127 | 3,390.8 | 112.9 | Unique prefix, no cache reuse |
| Prompt 8K | 8,275 | 14 | 4,032.7 | 79.5 | Only 14 output tokens, decode value is low |
| Prompt 16K | 16,438 | 128 | 4,008.7 | 90.9 | Prefill stays at 3.4-4.0k |
| Prompt 29K | 30,059 | 128 | 3,765.7 | 96.3 | Long documents remain practical |
| Code / reasoning off | 46 | 345 | 230.3 | 133.4 | - |
| Code / reasoning low | 45 | 398 | 193.0 | 148.6 | MTP 193/204 accepted |
| Code / reasoning high | 45 | 611 | 302.1 | **157.3** | Best: 611 tokens / 4.05 s |
| Concurrency 1 / 2 / 4 | - | 158 / 283 / 444 | - | aggregate 122.7 / 146.5 / **156.3** | Per-request 139.6 / 95.0 / 55.3 tok/s |
| MTP off -> on (code low) | 45 | 307 -> 398 | 82.5 -> 193.0 | 121.3 -> **148.6** | **+22.5%**, ~94.6% draft acceptance |
| VRAM | - | - | - | - | **20,960 / 24,463 MiB (85.7%)** |

Takeaway: on a 24GB laptop 5090 you do **not** need to fit all 30GB into VRAM - keep the 20B engram/PLE table in host RAM. UD-IQ4_XS uses ~20.5GB weights plus Q8 KV, occupying 20.96 GiB with 3.5 GiB left. Prefill is a stable 3.4-4.0k tok/s from 2K to 30K; code/reasoning decode is 133-157 tok/s; MTP adds +22.5% on the same task.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="author/dark/prefill-by-length.svg">
  <source media="(prefers-color-scheme: light)" srcset="author/prefill-by-length.svg">
  <img src="author/prefill-by-length.svg" alt="Prefill by prompt length">
</picture>
*Prefill: 3.4-4.0k tok/s from 2K to 30K.*

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="author/dark/decode-by-scenario.svg">
  <source media="(prefers-color-scheme: light)" srcset="author/decode-by-scenario.svg">
  <img src="author/decode-by-scenario.svg" alt="Decode by scenario">
</picture>
*Decode: 133-157 tok/s on code/reasoning; short chat is lower because it emits few tokens.*

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="author/dark/mtp-on-off.svg">
  <source media="(prefers-color-scheme: light)" srcset="author/mtp-on-off.svg">
  <img src="author/mtp-on-off.svg" alt="MTP on vs off">
</picture>
*MTP on/off: 121.3 -> 148.6 tok/s on the same task (+22.5%).*

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="author/dark/concurrency.svg">
  <source media="(prefers-color-scheme: light)" srcset="author/concurrency.svg">
  <img src="author/concurrency.svg" alt="Concurrency scaling">
</picture>
*Concurrency: aggregate 123 -> 156 tok/s, but each request slows down.*

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="author/dark/vram-budget.svg">
  <source media="(prefers-color-scheme: light)" srcset="author/vram-budget.svg">
  <img src="author/vram-budget.svg" alt="VRAM budget">
</picture>
*VRAM: 20,960 / 24,463 MiB; engram table stays in host RAM.*

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="author/dark/quant-accuracy-vram.svg">
  <source media="(prefers-color-scheme: light)" srcset="author/quant-accuracy-vram.svg">
  <img src="author/quant-accuracy-vram.svg" alt="Quant accuracy vs VRAM">
</picture>
*Quant choice: UD-IQ4_XS at 95.2% accuracy and 20.5 GB weights.*

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="author/dark/engine-decision.svg">
  <source media="(prefers-color-scheme: light)" srcset="author/engine-decision.svg">
  <img src="author/engine-decision.svg" alt="Engine selection">
</picture>
*Engine selection: Strata pack had mismatched expert geometry, Basalt's Windows archive lacked the converter, so official llama.cpp nightly was used.*

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="author/dark/public-benchmark-comparison.svg">
  <source media="(prefers-color-scheme: light)" srcset="author/public-benchmark-comparison.svg">
  <img src="author/public-benchmark-comparison.svg" alt="Public benchmark comparison">
</picture>
*Comparison with public numbers (different hardware and methods - indicative only).*

**Not tested**: partial expert offload with `--moe-cache-mib`, MTP depth 2/3, vision `mmproj`, 64K+ context, Q4 KV, multi-GPU, formal quality benchmarks (PPL / GSM8K / BFCL). Raw JSON and repro scripts: [source repo](https://github.com/lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB/tree/main/benchmarks).

## 1. Matrix overview

| # | Hardware | Engine | Quant / precision | Context | Decode tok/s | Prefill tok/s | Quality | VRAM / RAM | Source |
| ---: | --- | --- | --- | ---: | --- | ---: | --- | --- | --- |
| **★** | **RTX 5090 Laptop 24GB** | **llama.cpp b12973** | **UD-IQ4_XS + MTP depth 1, Q8 KV** | **32K** | **84-157 (code/reasoning 133-157)** | **3,391-4,033 @2K-16K; 3,766 @30K** | **MTP +22.5%, ~94.6% draft acceptance** | **20,960 / 24,463 MiB (85.7%)** | **[Author's own run](https://github.com/lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB)** |
| 1 | B200 | llama.cpp | Unsloth UD-IQ4_XS | - | 172.3 (tg128) | 6,148 (pp4096) | 95.2% accuracy, KLD 0.0532, Top-1 91.83% | 20.5 GB resident | [Unsloth guide](https://unsloth.ai/docs/models/qwen4) |
| 2 | B200 | llama.cpp | Unsloth UD-Q4_K_XL | - | 167.3 | 7,533 | 95.0%, KLD 0.0375, Top-1 93.20% | 24.7 GB resident | [Unsloth guide](https://unsloth.ai/docs/models/qwen4) |
| 3 | RTX 5090 32GB | llama.cpp | UD-Q4_K_XL + MTP | - | 224.0 code / 205.3 prose (no draft 174.9 / 168.6) | - | depth 2 acceptance 0.68 | 32 GB | [Unsloth guide](https://unsloth.ai/docs/models/qwen4) |
| 4 | RTX 5090 32GB | Basalt | NVFP4 pack + MTP | 262K | 351 chat / 439 structured / 298 prose (MTP off 242) | 16,390 @16.7K | KLD 0.0196-0.0230, Top-1 95.2-95.7% | all experts resident | [Basalt PR #1263](https://github.com/jesdga95/basalt/pull/1263) |
| 5 | RTX 5090 32GB | Basalt / llama.cpp | UD-Q4_K_M GGUF | 512 | 206.4 / 204.6; llama.cpp b12973 187.5 / 190.2, +MTP 219.9 / 207.3 | - | coherent output, no quality suite | 21.4 GiB loaded | [Basalt PR #1258](https://github.com/jesdga95/basalt/pull/1258) |
| 6 | RTX 5060 Ti 16GB | Basalt | NVFP4 pack + MTP | - | 104 chat / 139 structured / 100 prose | - | expert hit rate 99.5% | 13.7 GiB card + 6.0 GiB RAM | [Basalt PR #1263](https://github.com/jesdga95/basalt/pull/1263) |
| 7 | RTX 3090 24GB | llama.cpp | UD-Q4_K_XL, F16 KV, draft-MTP, `-cmoe` offload | 35K | 60.0 | - | xhigh reasoning, generated in opencode | 24 GB | [llamaperf report](https://llamaperf.com/report/61a14a43-e42d-4358-9f70-664768f3463a) |
| 8 | RTX 3090 24GB | llama.cpp b12973 | UD-IQ4_XS | 57,344 | 109.6 baseline / 147.6 native MTP | 2,371 / 2,179 | 96/96 greedy MTP parity | 24 GiB + 32 GiB DDR3 RAM | [UnsignedChad/qwen4-freetoken-mtp](https://github.com/UnsignedChad/qwen4-freetoken-mtp) |
| 9 | RTX 3090 24GB | FreeToken 0.2.3 | UD-IQ4_XS + external Q8_0 MTP head | 8K / 57K | 177.0 offload / **198.0 fused** | 148 / **3,678** | 96/96 greedy parity, 103/168 proposed accepted | same as above | [same repo](https://github.com/UnsignedChad/qwen4-freetoken-mtp) |
| 10 | RTX 5080 16GB | llama.cpp | UD-IQ2_XXS + IQ4_NL Engram | 131K | ~120 | - | 2-bit, quality drops | 11.9 GB weights + 11.5 GB table on disk/RAM | [Jfish123 Smart-16GB](https://huggingface.co/Jfish123/Qwen4-35B-A3B-Smart-16GB-GGUF) |
| 11 | RTX 5080 16GB | llama.cpp | UD-IQ1_M + IQ4_NL Engram | 262K | ~89 | ~3,900 | 1-bit class, for very long context only | 10.8 GB + 11.5 GB | [Jfish123 256K-16GB](https://huggingface.co/Jfish123/Qwen4-35B-A3B-256K-16GB-GGUF) |
| 12 | 3× V100 16GB | Strata q4_lite | UD-Q4_K_M | 32K-1M | 100.6-104.3; 110-120 at 1M | 4K 2,550-2,626 / 16K 4,490-4,756 / long 2,883 | needle retrieval correct | 48 GiB total VRAM | [Strata PR #7774](https://github.com/Niko1221/Strata/pull/7774) |
| 13 | 1× V100 16GB | Strata q4_lite | UD-Q4_K_M | 256K | 77.8 | 2,498-2,606 | - | 16 GiB | [Strata PR #7774](https://github.com/Niko1221/Strata/pull/7774) |
| 14 | Mac M5 Ultra 96GB | Strata Metal | UD-IQ4_XS | 200K | ~150 no draft; MTP 147 / 167 / 215 / 230 | 4,700 @200K | 200K passphrase found | 23-26 GiB wired | [Strata PR comment](https://github.com/Niko1221/Strata/pull/7774#issuecomment-7400735313) |
| 15 | Mac M5 Max 128GB | MLX | Unsloth MLX 4-bit | 512 / 4,096 | 75 / 69 | 2,711 / 3,977 | KLD 0.0432, Top-1 92.80%, PPL +3.94% | peak 35.0 / 36.2 GB | [Unsloth guide](https://unsloth.ai/docs/models/qwen4) |
| 16 | MI355X (gfx950) | TokenSpeed | AMD Quark MXFP4 + monokernel | 8K/1K | 673 / user (c1), TTFT 0.115 s | - | GSM8K 94.5%, batch16 TPOT 5.0->3.2 ms | server class | [TokenSpeed PR #4173](https://github.com/lightseekorg/tokenspeed/pull/4173) |
| 17 | MI355X | SGLang | BF16 + EAGLE monokernel | ISL 8192 / OSL 1024 | c1 494.3 (+41.6%), c4 1,007.8 (+11.1%) | - | P90 interactivity +22-28% | server class | [sgl-amd PR #254](https://github.com/sgl-project/sgl-amd-mono/pull/254) |
| 18 | 2× B200 | vLLM Dynamo | FP8 recipe | 1M | throughput not published | - | text/image/video/tool calls pass | 2×B200 | [Dynamo PR #20058](https://github.com/ai-dynamo/dynamo/pull/20058) |
| 19 | RTX 4090D 24GB | Strata 0.2.27 q4_lite | Balanced 22.64GB + PLE-Q4 + MTP | 32K / int8 KV | 132-143 chat, **167.7 sustained decode** | 1,572 / 1,581 / 1,490 @512/4K/16K | ~97% experts resident; MTP +27.6-62.3%; 3/3 needle | 25.45 / 25.76 GB | [CN community test](https://mp.weixin.qq.com/s?__biz=MzAxNDMyODIzNA==&mid=2453330553&idx=1&sn=0d2a00ebe72030090615618856dbce3b) |
| 20 | RTX 5090 32GB | Strata 0.2.26 Ultra vs llama.cpp b12977 | `.strata` Ultra vs UD-Q4_K_XL | 256K | **157/133 (Strata)** vs 62.8/57.7 (llama) | 3,520/3,488 (llama) vs 3,120/1,920 (Strata) | same box/prompts, engine experience; different quant packs | 128 GB RAM | [Mykola Aleksandrov](https://www.mykolaaleksandrov.dev/posts/2026/12/strata-vs-llamacpp-qwen4) |
| 21 | 2× RTX 3090 48GB | vLLM FP8 TP=2 + MTP3 | FP8 + FP8 KV | 262K | **202.8** @48K, 192.7 @262K | **6,903** @48K, 6,621 @262K | no MTP drops to ~113; 4 slots | 46 GiB VRAM + 42 GiB RAM | [llamaperf](https://llamaperf.com/report/ff85ada4-b70f-41a4-8570-09ee351b8923) |
| 22 | 2× RTX 3090 48GB | exllamav3/TabbyAPI | EXL3 5.13 bpw | 262K | 150.0 @48K, 138.5 full depth | **7,333 / 6,975** | same-box comparison with row 21 | - | [same](https://llamaperf.com/report/ff85ada4-b70f-41a4-8570-09ee351b8923) |
| 23 | 2× RTX 3090 48GB | vLLM qwen4 + DFlash2 | Tech2wild W4A16 + FP8 PLE | 262K / 491K | 329.4 code / 152.2 prose | - | NLL 0.979 vs FP8 ref 0.987; top-1 92.7% | 12 GiB/card | [tonyd2wild](https://github.com/tonyd2wild/Qwen4-35B-A3B-RTX3090) |
| 24 | RTX 3090 24GB | inference.rs | UD-IQ4_XS | 128K | **141** -> MTP2 189 -> DFlash2 **265** | - | KLD 0.0652 (custom R1 recipe 0.0610) | 128 GB DDR4 | [llamaperf](https://llamaperf.com/report/94929935-5e8d-4b59-9d07-98228a99f368) |
| 25 | RTX 4090 24GB | llama.cpp b12973 | UD-Q4_K_XL + MTP1 | 32K | 149.6 (127.6 without MTP) | 5,233 | agent 12/12; MTP gives nothing on 12GB RTX 5070 | 24 GB + 11.5GB engram in RAM | [llamaperf](https://llamaperf.com/report/5e26a1ef-0321-4e6a-b057-3aef937a5cdf) |
| 26 | RTX 4090 / 3090 24GiB | seppia v0.5.0 | UD-IQ4_XS + DFlash2 + seal2 KV | 32K / 512K / **1M** | peak **854.3** (4090 HumanEval) / 598.3 (3090); 470.0 live chat | 18,891 @4K (4090 fp8); 12,733 @512K (seal2) | 1M ctx fits in 23.0/22.4 GiB; needle 2/2; 854 is a short-prompt peak, not comparable to long ctx | 23.0 GiB | [sfumato-ai/seppia](https://github.com/sfumato-ai/seppia) |
| 27 | RTX 4070 12GB / 4070+3060 | Strata 0.2.26 vs llama.cpp b12974 | ggml-org Q4_K_M | 64K / 256K | **104** (Strata single) vs 46.5 (llama); dual 75 vs 21 | 248K prompt: Strata 93 s vs llama 4:49 | 2014 Xeon X99 + 128GB DDR3; Strata 2.9 J/token vs llama 4.5 | 40-52 GB RAM | [Gian Luca Bailo](https://wpnews.pro/news/qwen4-on-a-2014-xeon-reaches-104-tokens-per-second-strata-against-llama-cpp) |
| 28 | M5 Max 36GB | oMLX v0.8.5 | oQ4e + MTP | 1K / 16K | 127.0 @1K, peak 149.5 @16K | 3,138 @4K | MTP off 64.6; oQ3e 58.5 | 21.9-27.3 GB | [RigBase/oMLX](https://getrigbase.com/builds/omlx-m5-max-32c-36gb-qwen4-35b-a3b-oq4e-mtp) |
| 29 | 2× RTX 3060 12GB | llama.cpp master | UD-IQ4_XS + q4_0 KV | 8K / 128K | 89.9 / 58.5 | 1,190 | tensor split 85.9; 4/40-layer offload drops 77 -> 12 | 24 GB + 64 GB | [llamaperf](https://llamaperf.com/report/6b8ef608-7fde-4a10-8a79-381994724334) |
| 30 | RTX 4090 24GB + 32GB RAM | LM Studio | UD-IQ4_XS, q8_0 KV, `--n-cpu-moe 6` | 165,888 | 67-84 (median 76) | - | 252K input (incl. image) TTFT 76.8 s; MTP code 74->93 | 24 GB | [llamaperf](https://llamaperf.com/report/c556d1bd-8f4a-486a-b8d0-8a9dac0b9224) |
| 31 | RX 7600 8GB + 60GB RAM | llama.cpp HIP | Q4_K_XL, q8_0 KV, `--n-cpu-moe 99` | 64K | 24-31 | 394 (batch 2048) | 16K/33K/61K/130K recall 4/4; TurboQuant KV costs ~20% | 8 GB | [llamaperf](https://llamaperf.com/report/443fac61-2aa9-4480-8975-6ae88be0daa5) |
| 32 | RTX 3090 24 GiB | llama.cpp b13023 CUDA 12.8 | ggml-org Q4_K_M, Q8_0 KV, `--n-cpu-moe 4`, MTP off | 131,072 | 43.627 | 2081.853 | 256 output, TTFT 62994.079 ms | 21533 MiB sampled / 62 GiB RAM | [Community run](community/rtx3090-llamacpp-b13023/README.md) |
| 33 | RTX 3090 24 GiB | llama.cpp b13023 CUDA 12.8 | ggml-org Q4_K_M, Q8_0 KV, `--n-cpu-moe 4`, MTP 1 | 131,072 | 66.846 | 1992.121 | 256 output, TTFT 65830.922 ms, 83.21% draft acceptance | 23767 MiB sampled / 62 GiB RAM | [Community run](community/rtx3090-llamacpp-b13023/README.md) |
| 34 | RTX 3090 24 GiB | llama.cpp b13023 CUDA 12.8 | ggml-org Q4_K_M, Q8_0 KV, `--n-cpu-moe 4`, MTP 2 | 131,072 | 70.068 | 1986.161 | 256 output, TTFT 66027.581 ms, 65.16% draft acceptance | 23769 MiB sampled / 62 GiB RAM | [Community run](community/rtx3090-llamacpp-b13023/README.md) |
| 35 | RTX 3090 24 GiB | llama.cpp b13023 CUDA 12.8 | ggml-org Q4_K_M, Q8_0 KV, `--n-cpu-moe 4`, MTP 3 | 131,072 | 60.058 | 1975.219 | 256 output, TTFT 66395.007 ms, 47.77% draft acceptance | 23769 MiB sampled / 62 GiB RAM | [Community run](community/rtx3090-llamacpp-b13023/README.md) |
| 36 | RTX 4060 Ti 16GB (Ada sm_89) | Basalt 0.5.7 community Ada build | UD-Q4_K_XL v3 (with MTP drafter) | 8K/32K/128K/256K/512K | 65.7 @8K int8; 58.6 @32K k8v4; 52.5 @128K; 46.9 @256K; 42.9 @512K | 3,214 @8K; 2,791 @32K; 2,870 @128K; 2,683 @256K; 2,381.5 @512K | Hybrid MTP at 8K: code 99.6 (depth 2) / json 114.3 (depth 3); 512K SSD session restore 233.89->17.54 s (one run) | peak 13,893 MiB + 32GB DDR5 RAM | [Community issue #2](community/rtx4060ti-16gb-basalt/README.md) |
| 37 | RTX 4060 Ti 16GB (Ada sm_89) | Basalt 0.5.7 community Ada build | UD-Q4_K_XL v3, `q4_0` KV | 1,048K (experimental) | 29.3-30.8 | 2,043-2,080 | PASS only with a short verification hint; failed without it; not a 1M reliability claim | same as above | [Community issue #2](community/rtx4060ti-16gb-basalt/README.md) |
| 38 | RTX 4060 Ti 16GB (Ada sm_89) | Basalt 0.5.7 community Ada build | UD-Q4_K_XL v3, teacher-forced BF16 | - | - | - | KLD 0.068-0.082 / top-1 94.75-95.06% (short); 13-21K KLD 0.114-0.167 / top-1 88.54-89.58%; not "retained intelligence %" | - | [Community issue #2](community/rtx4060ti-16gb-basalt/README.md) |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="dark/qwen4-rtx3090-freetoken.png">
  <source media="(prefers-color-scheme: light)" srcset="qwen4-rtx3090-freetoken.png">
  <img src="qwen4-rtx3090-freetoken.png" alt="RTX 3090 multi-engine comparison">
</picture>
*Chart from the UnsignedChad repo; see rows 8-9 above for the setup.*

## 2. Quantization quality baseline (Unsloth, all 21 tiers)

Same llama-bench setup on a B200; full table in [README section 2](../README.en.md#2-all-unsloth-dynamic-v31-ggufs). Key inflection points:

| Quant | Accuracy | KLD | Top-1 | pp4096 | tg128 | Resident weights |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| UD-IQ3_XXS | 94.8% | 0.0760 | 89.96% | 6,881 | 163.1 | 17.2 GB |
| UD-IQ4_XS | 95.2% | 0.0532 | 91.83% | 6,148 | 172.3 | 20.5 GB |
| UD-Q4_K_XL | 95.0% | 0.0375 | 93.20% | 7,533 | 167.3 | 24.7 GB |
| UD-Q6_K_XL | 94.9% | 0.0247 | 94.52% | 7,119 | 167.9 | 30.5 GB |
| UD-Q8_K_XL | 94.8% | 0.0171 | 95.49% | 7,727 | 152.5 | 40.5 GB |

BF16 reference accuracy: 95.3%. 4-bit is already inside the 1-point noise band.

> **Cross-model quality comparison**: moved out of this repo into the separate llm-kill-zone project. ⚠️ Cross-publisher protocols differ — compare curve shape, not absolute height.
>
> **Same-benchmark absolute score matrix**: moved out of this repo into the separate llm-kill-zone project. ⚠️ Compare strictly within a panel; across panels compare shape only.

## 3. Detail by engine

**llama.cpp**
- 24GB consumer GPUs with `--moe-cache-mib`: 131-138 tok/s; without 69-72; 16GB 127, 8GB 95.
- MTP depth 2 is fastest (`--spec-draft-n-max 2`); depth 3/4 are slower. Drop to 1 when experts spill to CPU RAM.
- RTX 3090 with UD-IQ4_XS: baseline 109.6 -> native MTP 147.6 -> FreeToken fused 198.0 tok/s.
- RTX 3090 with UD-Q4_K_XL + `-cmoe` + draft-MTP: 60 tok/s at 35K context (single community report).
- `--load-mode none` nearly doubles prefill vs default mmap; needs a build after PR #33626 (first build B12969).
- KV precision is not "higher is better": on a 2080 Ti q4_0 KV gives 72.6 tok/s vs 54.5 for q8_0 (the latter evicts experts from VRAM).
- 14GB expert cache + no mmap: 3090 at 256K with Q8 KV improves 32.7 -> **109.7 tok/s**; 22.1 GB VRAM / 38 GB RAM / zero swap.
- On Windows 8-12GB cards, avoid spilling into Shared GPU Memory; leave ~1.5 GB headroom or speed collapses to 7-15 tok/s.

**Basalt**
- NVFP4 pack: 5090 32GB 351 tok/s chat; 16GB RTX 5060 Ti 104 tok/s, expert hit rate 99.5%.
- Can run Unsloth GGUFs directly (UD-Q4_K_M), but PR #1258 is unmerged; a missing profile reports misleading VRAM errors, see FAQ.
- Upstream branch is still Blackwell only (sm_120, PR #1263 unmerged); **a community CUDA 13 build adapted to Ada `sm_89` now exists**: RTX 4060 Ti 16GB + UD-Q4_K_XL v3 measured 65.7 tok/s @8K and 42.9 @512K, JSON 114.3 with Hybrid MTP ([issue #2](community/rtx4060ti-16gb-basalt/README.md)). This does not validate 3090/4090 — still a single machine.
- On Windows + CUDA 13.1 use the VS2022 toolchain (VS2026 crashes); defaults eat nearly all 32GB system RAM.

**Strata (officially released, Qwen4 family built in since 0.2.26; CLI 0.1.74+)**
- q4_lite geometry + UD-Q4_K_M: 1-3× V100 16GB measured 77.8-104.3 tok/s; Mac Metal UD-IQ4_XS ~150 tok/s, 147-230 with MTP.
- 1M-context needle correct, 3.09 GiB pinned KV; MTP ships as a 0.38 GB sidecar.
- Three packs: `Compact 11.49GB/89.3%`, `Balanced 22.64GB/96.788%`, `Ultra 28.08GB/97.6%` (official next-token agreement, 36 prompts); PLE table is a separate GGUF (Q4 11.52GB / Q8_0 21.76GB).
- **Engine profile: decode 2.3-2.5× llama.cpp, but long prefill ~1.8× slower**, crossover around 50K tokens; gains come from a VRAM-resident expert cache (95-99%) + streamed 8-bit KV, suffix drafting is only worth 3-6%.
- Gotchas: Qwen4 family only in 0.2.26+; stale standalone CLI hides the model; `.strata` packs need `strata-q4-lite.exe` while GGUFs use `strata.exe`; 128GB-RAM boxes auto-select Q8_0 PLE (download grows ~40GB -> ~50GB); `drafts_offered` metric is unreliable, check the engine log.

**seppia / tqllm (bare-metal C++)**
- seppia v0.5.0: UD-IQ4_XS + seal2 KV + DFlash2, 1M context on a single 24GiB card, needle 2/2; on the same 3090 + UD-IQ4_XS, code 598.3 tok/s vs tqllm 278.0 and llama.cpp cold prefill 4,085.
- 12/16 GiB via per-expert GPU LRU: 16 GiB plain 149 -> DFlash2 470.9; 12 GiB plain 125.3 -> DFlash2 280.9 tok/s, top-1 18/18 identical, KL=0.
- ⚠️ 854/598 tok/s are HumanEval short-prompt peaks with block-diffusion drafting; do not compare them directly with long-context decode.

**Server engines (not consumer GPUs)**
- TokenSpeed MI355X MXFP4: 673 tok/s/user, GSM8K 94.5%.
- SGLang MI355X BF16 EAGLE monokernel: +41.6% throughput at c1, +11.1% at c4; 5090 NVFP4 official 248.7 tok/s.
- 2×3090 vLLM FP8: 202.8 tok/s, 6,903 prefill; DFlash2 beats MTP by 76% on code.
- vLLM Dynamo 2×B200 FP8: functional validation passed, throughput not published.

## 4. How to contribute a row

Use the template in [`benchmarks/README.md`](benchmarks-README.md): GPU / VRAM / RAM / driver / engine version / quant / context / KV precision / MTP depth / peak VRAM / pp / tg / command / source link. Rules:
- one config per row; never mix prompt lengths or batch sizes;
- keep original numbers, do not round into "about";
- prefer a public repo or issue link over a paraphrase.

## 5. Sources

- **[Author's own measurements: RTX 5090 Laptop 24GB](https://github.com/lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB)** (raw `results.json`, repro scripts, 8 charts)
- [Unsloth Qwen4 guide](https://unsloth.ai/docs/models/qwen4) and [model repo](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF)
- [ggml-org official GGUF](https://huggingface.co/ggml-org/Qwen4-35B-A3B-GGUF)
- [Strata PR #7774](https://github.com/Niko1221/Strata/pull/7774)
- [Basalt PR #1263](https://github.com/jesdga95/basalt/pull/1263) · [PR #1258](https://github.com/jesdga95/basalt/pull/1258) · [issue #1256](https://github.com/jesdga95/basalt/issues/1256)
- [UnsignedChad/qwen4-freetoken-mtp](https://github.com/UnsignedChad/qwen4-freetoken-mtp)
- [Jfish123 16GB](https://huggingface.co/Jfish123/Qwen4-35B-A3B-Smart-16GB-GGUF) · [256K](https://huggingface.co/Jfish123/Qwen4-35B-A3B-256K-16GB-GGUF)
- [llamaperf RTX 3090 report](https://llamaperf.com/report/61a14a43-e42d-4358-9f70-664768f3463a) · [llamaperf Qwen4 model page](https://llamaperf.com/model/qwen4) (110+ community reports)
- [TokenSpeed PR #4173](https://github.com/lightseekorg/tokenspeed/pull/4173) · [sgl-amd PR #254](https://github.com/sgl-project/sgl-amd-mono/pull/254) · [Dynamo PR #20058](https://github.com/ai-dynamo/dynamo/pull/20058)

**Added 2026-12-06 (personal repos / community measurements)**
- [sfumato-ai/seppia](https://github.com/sfumato-ai/seppia) (C++20/CUDA, 1M context on one 24GiB card)
- [tonyd2wild/Qwen4-35B-A3B-RTX3090](https://github.com/tonyd2wild/Qwen4-35B-A3B-RTX3090) · [Tech2wild W4A16-FP8PLE](https://huggingface.co/Tech2wild/Qwen4-35B-A3B-W4A16-FP8PLE)
- [Mykola Aleksandrov: 5090 Strata vs llama.cpp](https://www.mykolaaleksandrov.dev/posts/2026/12/strata-vs-llamacpp-qwen4)
- [Gian Luca Bailo: 2014 Xeon, Strata vs llama.cpp](https://wpnews.pro/news/qwen4-on-a-2014-xeon-reaches-104-tokens-per-second-strata-against-llama-cpp)
- [Strata on RTX 4090D 24G (CN)](https://mp.weixin.qq.com/s?__biz=MzAxNDMyODIzNA==&mid=2453330553&idx=1&sn=0d2a00ebe72030090615618856dbce3b)
- [oMLX community M5 Max / M3 Ultra / M4 Pro](https://getrigbase.com/models/qwen4-35b-a3b/) · [QDNA deployment review](https://qdna.fr/en/blog/qwen4-27b-qwen4-max)
- [AtomicChat Uncensored GGUF quality metrics](https://huggingface.co/datasets/AtomicChat/Qwen4-35B-A3B-Uncensored-GGUF-public-metrics) (edited model; KLD not comparable to stock Unsloth quants)

> Collected 2026-12-04, extended 2026-12-06. Engines and quants change fast; refer to the linked sources. ⚠️ Never mix numbers across sources; short-prompt peaks with block-diffusion drafting are not the same metric as long-context decode.

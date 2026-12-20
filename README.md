# Qwen4-35B-A3B Benchmark Matrix: Quantization × Hardware × Engine

![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue?style=flat-square) ![Stars](https://img.shields.io/github/stars/lifeidle/qwen4-35b-a3b-benchmarks?style=flat-square) ![Last commit](https://img.shields.io/github/last-commit/lifeidle/qwen4-35b-a3b-benchmarks?style=flat-square) ![106 data rows](https://img.shields.io/badge/114-data%20rows-blue?style=flat-square) ![27 engines](https://img.shields.io/badge/29-engines-purple?style=flat-square) ![9 charts](https://img.shields.io/badge/9-charts-orange?style=flat-square) ![11 quant families](https://img.shields.io/badge/11-quant%20families-green?style=flat-square)

English · [简体中文](README.zh.md)

## Three steps: pick a model -> choose engine & quant -> read the runs

### 1. Pick a model: estimated score after quantization (shared first image)

> X = GGUF size (log), Y = **estimated score after quantization** = full score x tier fidelity. Filled = quant tier, hollow = full-precision baseline, dashed = 24GB single-GPU ceiling. **Start here**: see what fits your card and how much score survives quantization.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/unified/local-quant/unified-quant-dark-en.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/unified/local-quant/unified-quant-light-en.png">
  <img src="assets/unified/local-quant/unified-quant-light-en.png" alt="Estimated score after quantization: GGUF size x full score x fidelity">
</picture>

> One-line method: full score = geometric mean of 6 AA v5.0.2 sub-scores normalized per-item (best=100); fidelity = Unsloth official per-tier Top-1 (vs each lossless/BF16); estimate = product / 100. Directional, not measured. Sources in [data.json](assets/unified/local-quant/data.json). Offline per-tier duel: [decision.html](assets/decision.html).

### 2. Choose the engine & quant tier: match your VRAM

> All **114 runs** laid out by **VRAM tier x engine family**: each cell = record count + representative decode range, colour = engine family, ⚠ special methodology excluded from ranges. **This image picks the engine and quant tier**; filter by tier / engine / quant -> [interactive hardware guide](assets/hardware-guide.html).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/decision/hardware-map-en-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/decision/hardware-map-en.png">
  <img src="assets/decision/hardware-map-en.png" alt="Hardware lookup map: VRAM tier x engine family x speed range">
</picture>

### 3. Read each run (three-layer taxonomy)

> Each run carries three tags: **L1 hardware/VRAM** (what fits, bandwidth) x **L2 quantization** (quality loss and size) x **L3 engine/driver** (llama.cpp / vLLM / MLX + MTP / DFlash2 / KV-cache techniques). Filter by any combination -> [offline matrix](assets/matrix3d.html); all per-run configs and sources -> [BENCHMARKS](assets/BENCHMARKS.md).

**Online 4D selection -> [Quantization Selection Matrix 4D](https://models.specul.com/benchmark/matrix4d.html)** (cross-protocol estimates are direction-only).

**Keywords:** Qwen4-35B-A3B benchmark, quantization matrix, speed and quality comparison, GGUF, Unsloth, llama.cpp, Basalt, Strata, vLLM, SGLang, TokenSpeed, FreeToken, RTX 3090, RTX 5090, RTX 5060 Ti, V100, Mac M5, MI355X, B200, MTP, Engram, HIP EP, Emerald, Strix Halo, 千问4 量化 速度 对比.

> The core of this repo is the public "quant × hardware × engine" speed table and details (below and in [BENCHMARKS.md](assets/BENCHMARKS.md)); charts follow light/dark themes.

### Three-layer view: reading every run

> Every run carries three tags: **L1 hardware/VRAM** (what fits, memory bandwidth), **L2 quantization** (quality loss and size), **L3 engine/driver** (llama.cpp / Strata / vLLM plus MTP / DFlash2 / MoE-cache techniques). 114 runs: 84 first-hand (78 community + 6 author), 30 official/institutional; derivative weights (uncensored / custom mixed-precision) are marked ⚠️ and kept separate from official original weights. Filter by any combination in the [offline interactive matrix](assets/matrix3d.html) (no network needed); the static overview chart, per-run configs and sources are in [BENCHMARKS](assets/BENCHMARKS.md).

### Hardware quick reference

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/decision/hardware-map-en-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/decision/hardware-map-en.png">
  <img src="assets/decision/hardware-map-en.png" alt="Hardware quick reference map: VRAM tier × engine × speed">
</picture>

> This map lays all **114 measured runs** out as **6 VRAM tiers × 6 engine families**: each cell shows the record count and a representative decode range, colour = engine family, ⚠ = special methodology (excluded from the range). Below, the same tiers organise the full lookup table. Use the [interactive hardware guide](assets/hardware-guide.html) to filter all 106 runs by tier / engine / quant / caveat.

**Start here: pick a tier**

| Tier | First-choice route | Representative decode | Watch out |
| --- | --- | --- | --- |
| **≤12GB** | UD-IQ2_XXS + llama.cpp, Engram on SSD | 24–104 tok/s; 8GB+big RAM 95; Magnitude 77 ⚠ | 2-bit quality loss; most experts on CPU/RAM |
| **16GB** | UD-Q4_K_XL + llama.cpp / Basalt Ada; seppia short prompt | 43–120 tok/s; Hybrid MTP 114.3 | Ada build is community-only; sensitive to KV / pinned memory |
| **24GB** | UD-IQ4_XS + llama.cpp/MTP; Strata; Basalt NVFP4; FreeToken | 109–344 tok/s; Basalt 344 / Strata 265 (5090 Laptop, same box) | Use llama.cpp for long prefill; 8-stream aggregates are not single-stream |
| **32GB+** | NVFP4 + MTP (Basalt); UD-Q4_K_XL + MTP | 224–351 tok/s | Chat vs structured prompt differ; do not mix with short-prompt peaks |
| **Unified RAM** | Strata Metal / oMLX / Splash / Emerald / HIP EP; Magnitude ⚠ | 36–230 tok/s; Emerald solo 208–213 | SSD session / mmap depends on host memory |
| **Server / multi-GPU** | TokenSpeed MXFP4, SGLang+EAGLE, vLLM FP8 TP2; 2×5060 Ti Strata | 153–673 tok/s | Concurrency and ISL/OSL differ; not a single-stream race |

**Full lookup, grouped by tier (fastest first within each tier)**

| Tier | Hardware | Engine | Quant | Decode tok/s | Quality / conditions | Source |
| --- | --- | --- | --- | ---: | --- | --- |
| ≤12GB | RTX 4070 12GB (2014 Xeon) | Strata 0.2.26 | ggml-org Q4_K_M | **104** | llama.cpp on the same card: 46.5; 90.9% expert hit | [test](https://wpnews.pro/news/qwen4-on-a-2014-xeon-reaches-104-tokens-per-second-strata-against-llama-cpp) |
| ≤12GB | 8GB + big RAM | Unsloth Desktop | 4-bit + expert cache | 95 | 128GB RAM | [Unsloth](https://unsloth.ai/docs/models/qwen4) |
| ≤12GB | RX 7600 8GB + 60GB RAM | llama.cpp HIP | Q4_K_XL + q4_0 KV | 24-31 | all experts on CPU, 64K; prefill 394 | [llamaperf](https://llamaperf.com/report/443fac61-2aa9-4480-8975-6ae88be0daa5) |
| 16GB | RTX 5070 Ti 16GB | Strata fork | UD-IQ3_XXS + MTP | 180.2 median | 128K, 8h33m agent run, 3.87M tokens | [llamaperf](https://llamaperf.com/report/93582c93-a393-4de3-b35c-5099193a74f0) |
| 16GB | RTX 5080 16GB | llama.cpp | UD-IQ2_XXS | ~120 | 128K context | [Jfish123](https://huggingface.co/Jfish123/Qwen4-35B-A3B-Smart-16GB-GGUF) |
| 16GB | RTX 4060 Ti 16GB (Ada) | Basalt 0.5.7 community Ada build | UD-Q4_K_XL v3 + Hybrid MTP3 | **114.3 JSON** (code depth2 99.6) | 8K int8 KV; one card, one stream | [@zefstones](https://github.com/zefstones) · [issue #2](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/issues/2) · [run](assets/community/rtx4060ti-16gb-basalt/README.md) |
| 16GB | RTX 5060 Ti 16GB | Basalt | NVFP4 + MTP | 104 chat | 99.5% expert hit rate | [PR #1263](https://github.com/jesdga95/basalt/pull/1263) |
| 16GB ⚠ | RTX 4080 SUPER 16GB | seppia v0.6.3 (Windows) | UD-IQ4_XS + Seal2 + DFlash2 | 100.03 e2e / 127.5 decode | three-run median; short prompts 32–736 tokens, host memory freed | [@luckiday](https://github.com/luckiday) · [PR #3](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/pull/3) · [test](assets/community/rtx4080super-seppia/README.md) · [768-token follow-up](assets/community/rtx4080super-seppia/streaming/README.md) |
| 16GB | RTX 4060 Ti 16GB (Ada) | Basalt 0.5.7 community Ada build | UD-Q4_K_XL v3 | 65.7 @8K; 42.9 @512K | 512K SSD session restore 233.89->17.54 s (one run); peak 13.9GB + 32GB RAM | [@zefstones](https://github.com/zefstones) · [issue #2](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/issues/2) · [run](assets/community/rtx4060ti-16gb-basalt/README.md) |
| 16GB | RTX 5060 Ti 16GB (i7-14700KF, 64GB DDR5) | Strata 0.2.33 (engine 0.1.83) | Strata Ultra experts (baseline) | 76.5 prose / 153.8 code edit / 140.1 thinking | 2,232–2,431 prefill; Hybrid is 1.42–1.74× decode | [test](https://github.com/CheneyX2000/qwen4-strata-16gb) |
| 16GB | RTX 5060 Ti 16GB (i7-14700KF, 64GB DDR5) | Strata 0.2.33 + RadixArk NVFP4 experts | Hybrid: NVFP4 experts + Unsloth Q8 trunk | 126.1 prose / 268.2 code edit / 209.1 JSON | prefill 3,591–3,837 (1.58–1.61× Ultra) | [test](https://github.com/CheneyX2000/qwen4-strata-16gb) |
| 16GB ⚠ | RTX 4060 Ti 16GB + Ryzen 7 9700X + 32GB DDR5 | PolyStrata v0.2.20-poly.16 (STRATA_QSA_V3) | dealignai Q4_K_M (uncensored) + Q4 MTP + Q8 engram | 99.4–118.8 code / 129.2 thinking; 488K 76.5–97.6 | 512K 15/15; 15.45 GiB peak; 0 memory pressure | [test](https://github.com/Drwho9726/qwen4-16gb-512k-steady) |
| 24GB ⚠ | RTX 4090 24GiB | seppia | UD-IQ4_XS + seal2 + DFlash2 | peak **854.3** | 1M ctx in 23.0 GiB; HumanEval short-prompt peak | [repo](https://github.com/sfumato-ai/seppia) |
| 24GB ⚠ | RTX 3090 24GiB | seppia | UD-IQ4_XS + seal2 + DFlash2 | peak 598.3 | 1M ctx in 22.4 GiB, needle 2/2 | [repo](https://github.com/sfumato-ai/seppia) |
| 24GB ⚠ | RTX 4090 24GB | Strata (qwen4-opt branch) | ⚠ Kvark-Sparkle-2.0 derivative finetune + IQ4_XS graft | 380.0 single stream (thinking off, 512 out) | derivative finetune: median thinking tokens -47%, AIME slightly lower; int8 KV 128K | [llamaperf](https://llamaperf.com/report/b89df61f-6e41-46b0-98f7-262d41b67132) |
| 24GB | **RTX 5090 Laptop 24GB** | **Basalt 0.7.2 (author run)** | calibrated NVFP4 + int8 dense + DFlash2 | **344.0** code·reasoning off / 335.5 high | 16K prefill 15,736; 8-stream spec6 aggregate 829.5 ⚠ not single-stream; 1M-token request passed (decode 113.9) | [own measurements](https://github.com/lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB/blob/main/docs/basalt-matrix.md) |
| 24GB ⚠ | RTX 3090 24GB + 64GB RAM | Magnitude v0.3.20 | NVFP4 44GB, SSD streaming + DFlash2 | 277 (prefill 4,294) | ⚠️ developer self-test, +214% vs its own old version (not cross-engine); 64K + speculative decoding, experts on SSD | [official](assets/community/magnitude-v0320-nvfp4/README.md) |
| 24GB | RTX 3090 24GB | FreeToken | UD-IQ4_XS + Q8_0 MTP | **198.0** | 96/96 greedy parity | [repo](https://github.com/UnsignedChad/qwen4-freetoken-mtp) |
| 24GB | RTX 4090 24GB | llama.cpp b12973 | UD-Q4_K_XL + MTP1 | 149.6 | prefill 5,233 @32K | [llamaperf](https://llamaperf.com/report/5e26a1ef-0321-4e6a-b057-3aef937a5cdf) |
| 24GB | RTX 5090 Laptop 24GB | Magnitude 0.3.23 (author run) | NVFP4 (NVFP4 experts + Q8_0 core) + DFlash2 | 137.0 high / 4-stream aggregate 90.8 | official ~192 estimate not reproduced; not recommended here | [own measurements](https://github.com/lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB/blob/main/docs/engine-benchmarks.md) |
| 24GB | RTX 3090 24GB | inference.rs | UD-IQ4_XS | 141 -> MTP2 189 -> DFlash2 **265** | 128K context | [llamaperf](https://llamaperf.com/report/94929935-5e8d-4b59-9d07-98228a99f368) |
| 24GB | **RTX 5090 Laptop 24GB** | **Strata 0.2.29 (author run)** | same-dir UD-IQ4_XS + MTP sidecar | **265.0** code·reasoning high / 258.7 off | 16K prefill 5,819; 4-stream aggregate 190.8; four-engine same-box check in BENCHMARKS §0.1 | [own measurements](https://github.com/lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB/blob/main/docs/engine-benchmarks.md) |
| 24GB | RTX 4090D 24GB | Strata 0.2.27 | Balanced + MTP | 132-143, **167.7 sustained** | MTP +27.6-62.3%; 25.45/25.76 GB VRAM | [test](https://mp.weixin.qq.com/s?__biz=MzAxNDMyODIzNA==&mid=2453330553&idx=1&sn=0d2a00ebe72030090615618856dbce3b) |
| 24GB | RTX 3090 24GB | llama.cpp | UD-IQ4_XS | 109.6 | b12973 baseline, 57K | [repo](https://github.com/UnsignedChad/qwen4-freetoken-mtp) |
| 24GB | **RTX 5090 Laptop 24GB** | **llama.cpp b12973 (author run)** | **UD-IQ4_XS + MTP depth 1** | **84-157 (code 133-157)** | 30K prefill 3,766 tok/s; MTP +22.5% | [own measurements](https://github.com/lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB) |
| 24GB | RTX 3090 24GB | llama.cpp b13023 CUDA 12.8 | ggml-org Q4_K_M + Q8_0 KV, `--n-cpu-moe 4` | 43.6 -> 70.1 (MTP2) | 128K input; 96 requests / 32 configs; MTP depth 2 best, depth 3 drops to 60.1 | [@2409324124](https://github.com/2409324124) · [PR #1](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/pull/1) · [run](assets/community/rtx3090-llamacpp-b13023/README.md) |
| 32GB+ ⚠ | RTX 5090 32GB + 64GB RAM | Magnitude v0.3.20 | NVFP4 44GB, SSD streaming + DFlash2 | **710** (prefill 14,696) | ⚠️ developer self-test, **+195% vs its own old version** (not cross-engine); 64K + speculative decoding, model > VRAM, experts on SSD | [official](assets/community/magnitude-v0320-nvfp4/README.md) |
| 32GB+ | RTX 5090 32GB | Basalt | NVFP4 + MTP | **351 chat / 439 structured** | KLD 0.0196-0.0230 | [PR #1263](https://github.com/jesdga95/basalt/pull/1263) |
| 32GB+ | RTX 5090 32GB | llama.cpp | UD-Q4_K_XL + MTP | 224.0 code | depth 2 | [Unsloth](https://unsloth.ai/docs/models/qwen4) |
| 32GB+ | Radeon AI PRO R9700 32GB | hrx-loom 0.3.0 | quantized | 191 | AMD early testing, Windows / Linux | [AMD](https://www.amd.com/en/blogs/2026/run-qwen4-35b-a3b-on-amd-ryzen-ai-max-agentic-and-pcs-radeon-gpus.html) |
| 32GB+ | RTX 5090 32GB | Strata 0.2.26 Ultra | `.strata` Ultra | 157/133 @44K/176K | 2.3-2.5× tuned llama.cpp; prefill 1.8× slower | [test](https://www.mykolaaleksandrov.dev/posts/2026/12/strata-vs-llamacpp-qwen4) |
| 32GB+ / multi-GPU | 2× RTX 5060 Ti 16GB (32GB total VRAM) | Strata / vLLM / llama.cpp | llama.cpp tensor split + MTP1; NVFP4 comparison | Strata **153** JSON / 107 prose; vLLM 147/103; llama.cpp 135/123 | 233K prompt: Strata 38s; 524K window, 421K prompt 78s; vLLM day-0 recipe does not fit | [gshell.dev](https://gshell.dev/blog/qwen4-35b-rtx-5060-ti/) |
| 32GB+ | Raspberry Pi 5 8GB + Radeon Instinct MI50 32GB (gfx906) | RustingStrata (Vulkan) | UD-Q4_K_S + Q8 engram | 48.8 @0 / 43.9 @128K (MTP; 32.0 without MTP) | 524K ctx; MTP acceptance 71.6%; 3-run mean | [test](https://github.com/kotowski-app/rpi5-mi50) |
| Unified RAM | Mac M5 Ultra 96GB | Strata Metal | UD-IQ4_XS | ~150, 147-230 with MTP | 200K passphrase found | [PR comment](https://github.com/Niko1221/Strata/pull/7774#issuecomment-7400735313) |
| Unified RAM | RTX Spark N1X 64GB (Windows on Arm) | Emerald v0.4.0 | Emerald dedicated build (CUDA 13 / sm_121) | solo code **208–213** / prose 98–109; 4-stream code aggregate 369–386 | 47–50W / 0.13 J/tok; 262K ctx; multi-agent 201 tok/s, zero expert eviction | [NVIDIA forum](https://forums.developer.nvidia.com/t/391223) |
| Unified RAM | ASUS Ascent GX10 · GB10 128GB | Infernix | NVFP4 FastQ-RHT16 + MTP1 | **112.03** | 250K recall passed; Qwen3.6 baseline 106.39 | [HF discussion](https://huggingface.co/Qwen/Qwen4-35B-A3B/discussions/70) |
| Unified RAM | Ryzen AI Max+ 395 (Strix Halo) 128GB | HIP EP v0.5.4 (ONNX Runtime) | amd INT4 pack (19GB n-gram table on disk) | 63.8 plain / 95.9 MTP / **109.5 DFlash2** | AMD official Day-0; GPU peak 21–24GB; 32K TTFT 14.5s | [AMD official](https://www.amd.com/en/developer/resources/technical-articles/2026/day-0-qwen4-35b-a3b-on-amd-ryzen-ai-max.html) |
| Unified RAM | Ryzen AI Max+ PRO 395 128GB | hrx-loom 0.3.0 | quantized | 92 | AMD early testing, Windows / Linux | [AMD](https://www.amd.com/en/blogs/2026/run-qwen4-35b-a3b-on-amd-ryzen-ai-max-agentic-and-pcs-radeon-gpus.html) |
| Unified RAM | Ryzen AI Max+ PRO 395 128GB | Gufo | UD-Q4_K_XL + built-in MTP | **82.1** | 2K prompt / 128 out; llama.cpp ROCm 42.5 AR | [GitHub](https://github.com/gufo-org/gufo/blob/616aafff9f1a7f34e5614e7b950dbad840685812/docs/models/qwen4-35b-a3b.md) |
| Unified RAM | Mac M2 Max 64GB | oMLX v0.8.5 | oQ4e + MTP | 73.1 @1K | 4K 53.1 / 8K 67.8; SSD n-gram offload | [oMLX](https://omlx.ai/benchmarks/performance/4lksohfl) |
| Unified RAM | Mac M3 Ultra 512GB | Rapid-MLX 1.1.4 | 4-bit + MTP | 66.6 | median of 5; ~56 without MTP | [changelog](https://rapidmlx.com/changelog/1.1.4) |
| Unified RAM | MSI EdgeMesa N AI+ · RTX Spark 128GB | llama.cpp + MTP2 | Unsloth Q4 23.5 GiB | 57.8 -> **67.3** | MTP energy 0.71->0.49 J/tok; 110K tokens in ~1 min | [Frandroid](https://www.frandroid.com/culture-tech/intelligence-artificielle/3354453_qwen4-face-a-claude-opus-5-5-et-gpt-6-2-jusquou-peut-vraiment-aller-une-ia-gratuite-qui-tourne-sur-votre-ordinateur) |
| Unified RAM | Ryzen AI Max+ PRO 495 (Gorgon Halo) 192GB | HIP EP v0.5.4 | same amd INT4 pack | 62.6 @16K | fills the previous "no public PRO 495 single-stream figure" gap; TTFT 0.82s @2K | [AMD official](https://www.amd.com/en/developer/resources/technical-articles/2026/day-0-qwen4-35b-a3b-on-amd-ryzen-ai-max.html) |
| Unified RAM | DGX Spark GB10 128GB | vLLM / SGLang | RadixArk NVFP4 + MTP1 / DFlash2 | 48.06 / **49.10** single | 4-stream 140.9 / 115.6; 256K, 512-token output | [GitHub](https://github.com/tonyd2wild/Qwen4-35B-A3B-DGX-Spark) |
| Unified RAM | Mac M1 Pro 32GB | oMLX v0.8.5 | oQ3e + MTP | 36.7 @1K | 8K 39.5; SSD n-gram offload | [oMLX](https://omlx.ai/benchmarks/performance/iyvwgal3) |
| Server / multi-GPU | MI355X | TokenSpeed | MXFP4 | **673 / user** | GSM8K 94.5% | [PR #4173](https://github.com/lightseekorg/tokenspeed/pull/4173) |
| Server / multi-GPU | MI355X | SGLang | BF16 + EAGLE | 494.3 (c1) | ISL 8192 / OSL 1024 | [PR #254](https://github.com/sgl-project/sgl-amd-mono/pull/254) |
| Server / multi-GPU | 2× RTX 3090 48GB | vLLM FP8 TP2 | FP8 + FP8 KV + MTP3 | **202.8** | prefill 6,903 @262K; DFlash2 code 329.4 | [llamaperf](https://llamaperf.com/report/ff85ada4-b70f-41a4-8570-09ee351b8923) |
| Server / multi-GPU | B200 | llama.cpp | UD-IQ4_XS | 172.3 | 95.2% accuracy | [Unsloth](https://unsloth.ai/docs/models/qwen4) |
| Server / multi-GPU | 3× V100 16GB | Strata | UD-Q4_K_M | 104.3 | q4_lite, 1M context | [PR #7774](https://github.com/Niko1221/Strata/pull/7774) |
| 8GB ⚠ | 8GB 显存游戏本（Windows 便携包） | Qwen4-8G-Turbo 自研引擎 | 无审查混合精度（⚠ 衍生）+ 多模态 | 峰值 186.67 tok/s；99.80% Agent 前缀缓存 | 1M 上下文；峰值口径、无第三方复现 | [test](https://github.com/appergb/Qwen4-8G-Turbo) |
| 16GB ⚠ | RX 9070 XT 16GB（gfx1201，Windows 11） | Strata 0.1.84（HIP） | UD-IQ4_XS abliterated + MTP（--spec 4） | 151.0（波动 68–263） | 4,381 @14.7K prefill；262K、视觉开启 | [test](https://github.com/kaze985/qwen4-35b-strata-tuning) |
| 24GB | RTX 4090 24GB（i9-13900K） | Strata 0.1.83 + DFlash2 / Basalt-RTX40 | GSQ-RCO Q4_K_S / UD-IQ4_XS | 263.0 @128K（+20.3% vs MTP）；242.7 @120K | T1–T6 三引擎审计；Basalt +14.4–19.9% | [test](https://github.com/adeism/qwen4-35b-a3b-rtx4090-audit) |
| 32GB+ | 2× Tesla P100 16GB（2016） | q4e（自研，4 并发逐位一致） | UD-Q4_K_XL | 156.3 单流；4 并发聚合 220 | 代码编辑 300 / 312；36K 预填 2,239 | [test](https://github.com/Megla123/Scream-P100) |

> Cells in the map are representative ranges, not one shared benchmark. seppia peaks and Magnitude SSD-streaming runs are flagged ⚠ and excluded from the ranges; PRO 495 (192GB): AMD Day-0 reports 62.6 @16K (HIP EP INT4). Per-run prompts, KV precision, concurrency and context differ — see [BENCHMARKS](assets/BENCHMARKS.md) for strict comparison.

> 🤝 **Community measurements**: rows whose Source column reads `@author · PR/issue · run` were contributed by [@2409324124 (PR #1)](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/pull/1), [@zefstones (issue #2)](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/issues/2) and [@luckiday (PR #3)](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/pull/3). **Open an Issue or Pull Request to share your own measurements** — attribution and the raw data are added to this table together.

## Cross-model quality reference: Mistral 5 Nano

New model **Mistral 5 Nano Preview** (NemoChonk-Nano-95B-A7B, 95.2B/6.7B MoE) scores ~8 points above Qwen4-35B-A3B on the AA v5.0.2 same-protocol table cited by Mistral (geometric mean of 5 shared tests: 38.9 vs 23.0). Full benchmarks: [mistral-5-nano-nemochonk-95b-benchmarks](https://github.com/lifeidle/mistral-5-nano-nemochonk-95b-benchmarks).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/decision/cross-model-quality-en-dark.svg">
  <img src="assets/decision/cross-model-quality-en.svg" alt="Cross-model quality: AA v5.0.2 same protocol">
</picture>

> ⚠ Only 5 tests share the same protocol with the Qwen4 panel (AA-Briefcase / AutomationBench / Terminal-Bench 4.1 / FrontierCode / HLE-Diamond). Not local benchmarks, not part of the 11-test decision tool below — direction only.

## TL;DR

- **On 24GB, pick `UD-IQ4_XS`**: 20.5 GB resident, 95.2% accuracy (BF16 95.3%), 131-138 tok/s with expert cache.
- **Engine choice can double speed**: same RTX 3090, llama.cpp 109.6 -> FreeToken fused 198.0 tok/s; on the 5090 Laptop 24GB the same-box four-engine check gives llama.cpp 157.3 -> Strata 265.0 -> **Basalt NVFP4 344.0 tok/s** (different weight recipes; [BENCHMARKS §0.1](assets/BENCHMARKS.en.md)).
- **Switching engines on the same box helps more**: 5090 Laptop Basalt NVFP4 344.0 vs llama.cpp 157.3 (+119%, different weight recipes); Strata 0.2.26 hits 167.7 tok/s on a 4090D where llama.cpp makes 53-63; on a 2014 Xeon + RTX 4070 it is 104 vs 46.5. **Use llama.cpp for prefill-bound work (RAG / long documents)** - crossover is around 50K tokens.
- **Strata officially supports Qwen4 since 0.2.26** (no longer a PR): Compact 11.49GB / Balanced 22.64GB / Ultra 28.08GB packs, with the PLE table kept in RAM.
- **1M context now runs on a single 24GB card**: [seppia](https://github.com/sfumato-ai/seppia) with UD-IQ4_XS + seal2 KV uses 23.0 GiB on a 4090 / 22.4 GiB on a 3090, needle 2/2. ⚠️ Its 854/598 tok/s figures are HumanEval short-prompt peaks with DFlash2 block diffusion, not conversational speed.

**Aliases** (for search):

| Spelling | Meaning |
| --- | --- |
| `Qwen4-35B-A3B` | Official Hugging Face repo name |
| `Qwen 4 35B A3B` | Common spaced form |
| `千问4 35B A3B` / `通义千问4` | Common Chinese search terms |
| `Qwen4 A3B` | Short form |
| `qwen4exp` | Internal architecture id in llama.cpp / Strata / Basalt |

### Key charts: quantization loss at a glance

Charts from the [official Unsloth Qwen4 guide](https://unsloth.ai/docs/models/qwen4); copyright stays with Unsloth. These four show the quality cost of each tier; more charts are in section 2.





> Model: Alibaba Qwen4-35B-A3B (open-sourced 2026-12-03, Apache-2.0)
> Architecture: 35B total / 3B active MoE + 20B n-gram embedding (Engram/PLE) + 2B MTP, native 1M context, text / image / video
> Scope of this repo: public measurements crossing quantization tiers, hardware and engines. Full data and sources: [BENCHMARKS.md](assets/BENCHMARKS.md).

## 1. What to use on 24GB

Unsloth's official recommendation: **start with `UD-IQ4_XS` on 24GB devices (RTX 4090 / RX 7900 XTX / other 24GB-class GPUs)**.

| Use case | Quant | Resident weights (Engram on SSD) | Download | Accuracy |
| --- | --- | ---: | ---: | --- |
| Default for 24GB | **UD-IQ4_XS** | 20.5 GB | 32.0 GB | 95.2% (BF16 95.3%) |
| More headroom for KV / vision | UD-IQ3_XXS | 17.2 GB | 28.7 GB | 94.8% |
| Longer context, better scores, speed matters less | UD-Q3_K_XL | 19.4 GB | 30.9 GB | 94.0% |
| Only for 32GB cards | UD-Q4_K_XL | 24.7 GB | 36.2 GB | 95.0% |

The column that matters on a 24GB card is **resident weights**, not download size. The Engram lookup table (11.5 GB, IQ4_NL) can stay on SSD and be read on demand, so it does not consume VRAM. UD-Q4_K_XL needs 24.7 GB of resident weights, already above 24GB, and squeezes the KV cache.

Unsloth's total memory tiers (RAM+VRAM, or unified memory): 1-bit 10–11 GB / 2-bit 12–16 GB / 3-bit 17–19 GB / **4-bit 21–25 GB** / 5-bit 26–28 GB / 6-bit 29–31 GB / 8-bit 41 GB.

### Hardware tiers at a glance

| VRAM / memory | Usable quants | Measured reference | Notes |
| --- | --- | --- | --- |
| 8GB + big RAM | Unsloth 4-bit + `--moe-cache-mib` | 95 tok/s with 128GB RAM | Expert cache holds spilled experts in RAM |
| 16GB | `UD-IQ2_XXS` / `UD-IQ1_M` | RTX 5080 ~120 / 89 tok/s; 5060 Ti Basalt 104-139 | Jfish123 has 128K / 256K configs |
| 24GB | **`UD-IQ4_XS`** | RTX 3090 FreeToken 198 tok/s; official cache 131-138 | Main tier of this repo |
| 32GB+ | `UD-Q4_K_XL` + MTP | RTX 5090 llama.cpp 224 tok/s; Basalt 351-439 | All experts can be resident |
| 64GB+ unified | MLX 4-bit / `UD-Q6_K_XL` | M5 Max MLX 69-75 tok/s | Mac path |
| Server GPUs | NVFP4 / MXFP4 / BF16 | MI355X 494-673 tok/s; B200 172-195 | See BENCHMARKS matrix |

## 2. All Unsloth Dynamic v3.1 GGUFs

Accuracy is the mean over GSM8K, MATH-500, CRUXEval-O and MMLU-Pro, 300 questions, thinking on; BF16 = 95.3%.
Speed is llama-bench on a single B200 with `-fa on` and the Engram on CPU; pp4096 = prompt processing, tg128 = decode (tok/s).
Mean KLD / Top-1 are measured against BF16; lower KLD and higher Top-1 are better.

| Quant | Engram table | Download | Resident weights | Accuracy | Top-1 | KLD | pp4096 | tg128 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| UD-IQ1_S | IQ4_NL / 11.5 GB | 21.3 GB | 9.8 GB | 89.6% | 80.10% | 0.3008 | 6887 | 168.2 |
| UD-IQ1_M | IQ4_NL / 11.5 GB | 22.3 GB | 10.8 GB | 93.4% | 81.99% | 0.2458 | 6697 | 165.9 |
| UD-IQ2_XXS | IQ4_NL / 11.5 GB | 23.4 GB | 11.9 GB | 93.6% | 84.00% | 0.1935 | 6942 | 165.0 |
| UD-IQ2_XS | IQ4_NL / 11.5 GB | 24.5 GB | 13.0 GB | 93.8% | 85.42% | 0.1616 | 6647 | 162.4 |
| UD-IQ2_S | IQ4_NL / 11.5 GB | 25.5 GB | 14.0 GB | 94.7% | 86.80% | 0.1312 | 6431 | 157.3 |
| UD-IQ2_M | IQ4_NL / 11.5 GB | 26.6 GB | 15.1 GB | 94.3% | 88.00% | 0.1084 | 6511 | 156.9 |
| UD-Q2_K_XL | IQ4_NL / 11.5 GB | 27.7 GB | 16.2 GB | 94.8% | 88.98% | 0.0928 | 6588 | 159.0 |
| UD-IQ3_XXS | IQ4_NL / 11.5 GB | 28.7 GB | 17.2 GB | 94.8% | 89.96% | 0.0760 | 6881 | 163.1 |
| UD-IQ3_S | IQ4_NL / 11.5 GB | 29.8 GB | 18.3 GB | 94.7% | 90.66% | 0.0664 | 6561 | 168.0 |
| UD-Q3_K_XL | IQ4_NL / 11.5 GB | 30.9 GB | 19.4 GB | 94.0% | 91.39% | 0.0569 | 6606 | 170.6 |
| **UD-IQ4_XS** | IQ4_NL / 11.5 GB | 32.0 GB | **20.5 GB** | **95.2%** | 91.83% | 0.0532 | 6148 | 172.3 |
| UD-IQ4_NL | IQ4_NL / 11.5 GB | 33.1 GB | 21.6 GB | 95.0% | 92.34% | 0.0474 | 7075 | 171.8 |
| UD-Q4_K_S | IQ4_NL / 11.5 GB | 34.2 GB | 22.7 GB | 94.5% | 92.72% | 0.0429 | 6159 | 171.4 |
| UD-Q4_K_M | IQ4_NL / 11.5 GB | 35.2 GB | 23.7 GB | 94.4% | 93.20% | 0.0387 | 7450 | 169.7 |
| UD-Q4_K_XL | IQ4_NL / 11.5 GB | 36.2 GB | 24.7 GB | 95.0% | 93.20% | 0.0375 | 7533 | 167.3 |
| UD-Q5_K_S | Q5_1 / 15.4 GB | 41.3 GB | 25.9 GB | 95.3% | 93.78% | 0.0319 | 6503 | 168.7 |
| UD-Q5_K_M | Q5_1 / 15.4 GB | 42.4 GB | 27.0 GB | 95.2% | 94.00% | 0.0292 | 6849 | 169.1 |
| UD-Q5_K_XL | Q5_1 / 15.4 GB | 43.2 GB | 27.8 GB | 95.0% | 94.20% | 0.0278 | 6698 | 168.7 |
| UD-Q6_K | Q8_0 / 21.8 GB | 50.9 GB | 29.2 GB | 95.3% | 94.35% | 0.0259 | 6816 | 167.0 |
| UD-Q6_K_XL | Q8_0 / 21.8 GB | 52.2 GB | 30.5 GB | 94.9% | 94.52% | 0.0247 | 7119 | 167.9 |
| UD-Q8_K_XL | Q8_0 / 21.8 GB | 62.3 GB | 40.5 GB | 94.8% | 95.49% | 0.0171 | 7727 | 152.5 |

Takeaway: **4-bit is the sweet spot.** UD-IQ4_XS is only 0.1 point below BF16; going higher in bit depth barely moves the accuracy score and mainly improves KLD / Top-1. On RULER long-context retrieval at 32K / 64K / 128K, UD-IQ3_XXS, UD-IQ4_XS, UD-Q4_K_XL and UD-Q8_K_XL all score 1.000.

### More quantization charts

Also from the [official Unsloth guide](https://unsloth.ai/docs/models/qwen4); copyright stays with Unsloth. The four key charts are at the top of this page; here are the remaining comparisons.





## 3. Speed: MTP and 24GB expert cache

**Expert cache on 24GB VRAM** (Unsloth Desktop, `--moe-cache-mib`, 4-bit decode tok/s):

| VRAM | Cache on | Cache off |
| --- | ---: | ---: |
| 24 GB | **131–138** (about 2x) | 69–72 |
| 16 GB | 127 | 70 |
| 8 GB | 95 | 53 |

**MTP speculative decoding** (UD-Q4_K_XL, greedy, thinking off, decode tok/s; official numbers are for a 32GB 5090, use as a directional reference for 24GB cards):

| Device | No draft (code / prose) | n-max 1 | n-max 3 |
| --- | --- | ---: | ---: |
| RTX 5090 32GB | 174.9 / 168.6 | 224.0 / 205.3 | 221.2 / 174.9 |
| Mac M5 Max 128GB | 91.2 / 91.2 | 118.5 / 111.1 | 118.8 / 95.9 |

Acceptance rate: about 0.89 at depth 1, 0.68 at depth 2, 0.48–0.51 at depth 3. **Depth 2 is the recommended default** (`--spec-draft-n-max 2`); depth 3 and 4 are slower. Every GGUF includes the MTP head, so there is no separate MTP file; the head is Q4_K / Q5_K / Q6_K / Q8_0 / BF16 (0.49–1.72 GB) depending on the quant.

### Find a recipe for your hardware (community measurements, 2026-12-06)

> Each row is one **same-box, same-config** measured recipe: hardware -> engine -> quant/precision -> key flags -> result. Do not compare numbers across rows; match your hardware, then reproduce the settings. Full conditions are in [BENCHMARKS section 1](assets/BENCHMARKS.en.md#1-matrix-overview).

| Your hardware | Engine | Quant / precision | Key flags & method | Measured result | Best for |
| --- | --- | --- | --- | --- | --- |
| 8-12GB + 32-60GB RAM | llama.cpp HIP | Q4_K_XL, q4_0 KV | `--n-cpu-moe 99`, MTP2, micro-batch 2048 | 24-31 tok/s, prefill 394 (RX 7600 8GB) | entry level |
| 12GB laptop | Strata / llama.cpp | UD-IQ4_XS | Strata expert cache vs llama.cpp `-ncmoe`, 1.9-2.2× | 104 tok/s (4070 12GB, 2014 Xeon) | reviving old cards |
| 16GB + 32GB RAM | Strata fork | UD-IQ3_XXS, int8 KV | 128K ctx + MTP, suffix drafting | 180.2 tok/s median, 66.5% MTP acceptance | coding agents |
| 16GB + 64GB RAM | llama.cpp | UD-Q4_K_XL + MTP | 256K ctx, q8 KV; MTP gives nothing at 12GB | 45 tok/s (Cline, no hallucination in repo) | long context |
| 24GB (3090/4090) | llama.cpp | **UD-IQ4_XS**, Q8 KV | `--moe-cache-mib`, `--load-mode none`, MTP depth 2 | 131-170 tok/s, cache ~2× | daily driver |
| 24GB (4090D) | **Strata 0.2.27 q4_lite** | Balanced 22.64GB + PLE-Q4 | `--kv int8 --mtp on --context 32k`, ~97% experts resident | 132-143 chat, 167.7 sustained decode | maximum speed |
| 24GB laptop (5090 Laptop) | **Basalt 0.7.2 / Strata 0.2.29** | calibrated NVFP4 + DFlash2 / UD-IQ4_XS + MTP sidecar | same box, same prompts, 32K single runs, four-engine check | Basalt **344.0** / Strata 265.0 / llama.cpp 157.3 tok/s; Basalt 8-stream aggregate 829.5 ⚠ | maximum decode speed |
| 24GB + big RAM | **seppia** | UD-IQ4_XS + seal2 KV | `--embed-host --quant kv=seal2 --ctx 1048576` + DFlash2 | **1M ctx in 23.0 GiB**, needle 2/2 | very long context |
| 32GB (5090) | llama.cpp | UD-Q4_K_XL + MTP | depth 2, all experts resident | 224 code tok/s | best quality |
| 32GB (5090) | Strata 0.2.26 Ultra | `.strata` Ultra + Q8_0 PLE | single `launch` command, int8 KV | 157/133 tok/s; 2.3-2.5× tuned llama.cpp | zero tuning |
| 32GB (5090) | Basalt | NVFP4 pack + MTP | Blackwell sm_120 only | 351 chat / 439 structured | peak throughput |
| 2× 3090 48GB | vLLM qwen4 image | W4A16 INT4 + FP8 PLE + DFlash2 | TP2 + NVLink, MTP1 / DFlash2 k=7 | 163.8-329.4 tok/s, 4 streams 499-855 | multi-GPU concurrency |
| 36-64GB Mac | oMLX v0.8.5 | oQ4e + MTP | SSD n-gram offload, Lightning MTP | 127 @1K, peak 149.5 @16K (M5 Max 36GB) | Mac first choice |
| 16GB Mac mini M4 | llama.cpp | UD-IQ2_XXS | `-ot per_layer_token_embd=CPU`, 16K ctx | 31 tok/s, prefill 335, 20/20 requests clean | Mac floor |

**Three tuning rules**: (1) keep the 20B Engram/PLE table in RAM or on SSD, never in VRAM; (2) pick KV precision by free VRAM - q4_0 sometimes beats q8_0 because it does not evict experts; (3) start with MTP depth 2, drop to 1 as soon as experts spill to CPU. **Use llama.cpp for prefill-bound work (RAG / document ingestion) and Strata or DFlash2 for decode-bound work (chat / agents).**

## 4. Swappable Engram tables (mix & match)

The last GGUF shard is the Engram table; the `engram/` folder has the same table at other precisions, and any quant can swap it in:

| Table | Size | Relative RMSE vs BF16 | KLD with UD-Q4_K_XL |
| --- | ---: | ---: | ---: |
| BF16 | 40.96 GB | 0 | 0.0319 |
| Q8_0 | 21.76 GB | 0.0053 | 0.0325 |
| Q5_1 | 15.36 GB | 0.0377 | 0.0321 |
| IQ4_NL | 11.52 GB | 0.0758 | 0.0334 |

Swapping trades accuracy for memory. Recent llama.cpp uses `--ple`; older builds can use `engram/set_split.py` to stamp the table as shard 2 of 2. Move the original table shard aside first.

## 5. Other formats

- **MLX 4-bit** (`unsloth/Qwen4-35B-A3B-MLX-4bit`): 34.0 GB, text only, no vision encoder and no MTP. On a MacBook Pro M5 Max (128GB), 512-token prompt: 2,711 tok/s prefill, 75 tok/s decode, 35.0 GB peak; 4,096-token prompt: 3,977 / 69 tok/s, 36.2 GB peak. KLD 0.0432, far better than a standard MLX 4-bit conversion (0.3356).
- **Basalt / Strata**: **Strata supports Qwen4 officially since 0.2.26** (the `qwen4-35b-a3b` family, CLI 0.1.74+; see the recipe table above) - no PR needed. Basalt upstream still has only an unmerged PR [#1263](https://github.com/jesdga95/basalt/pull/1263): a 16GB RTX 5060 Ti measured 13.7 GiB on card + 6.0 GiB experts in RAM, ~100-139 tok/s; upstream is Blackwell-only (sm_120). **A community Ada `sm_89` build now exists**: RTX 4060 Ti 16GB + UD-Q4_K_XL v3 measured 65.7 tok/s @8K, 42.9 @512K and 114.3 JSON with Hybrid MTP ([issue #2](assets/community/rtx4060ti-16gb-basalt/README.md), one machine). **On 24GB, GGUF + llama.cpp is still the least painful route; switch to Strata for decode speed.**

## 6. Other quant sources that fit 24GB

Besides the full Unsloth GGUF lineup above, these are the other 24GB-capable options found on 2026-12-04, ordered by reliability:

| Source | Quant | Download / resident | 24GB verdict | Notes |
| --- | --- | ---: | --- | --- |
| [ggml-org official GGUF](https://huggingface.co/ggml-org/Qwen4-35B-A3B-GGUF) | Q4_K_M | 36.0 GB / **21.9 GB resident** | Fits, but less KV headroom than UD-IQ4_XS | imatrix-calibrated; KLD 0.1252, top-token 87.9%, clearly behind UD-IQ4_XS at 0.0532 / 91.83%; MTP is a separate sidecar |
| [Jfish123 Smart-16GB](https://huggingface.co/Jfish123/Qwen4-35B-A3B-Smart-16GB-GGUF) | UD-IQ2_XXS + IQ4_NL Engram | 11.9 GB weights + 11.5 GB table (disk/RAM) | Fits with lots of headroom | Measured on an RTX 5080 16GB, 128K context, ~120 tok/s; but 2-bit, so quality drops; Unsloth weights + tuned settings |
| [Jfish123 256K-16GB](https://huggingface.co/Jfish123/Qwen4-35B-A3B-256K-16GB-GGUF) | UD-IQ1_M + IQ4_NL Engram | 10.8 GB weights + 11.5 GB table | Fits with lots of headroom | Measured on a 16GB card at 262K context, ~89 tok/s and ~3,900 tok/s prefill; 1-bit class, only for very long context |
| Community single-file GGUFs ([Heretic](https://huggingface.co/synthetic0x/Qwen4-35B-A3B-Heretic-GGUF), Uncensored, etc.) | IQ2_M / IQ3_M | 22.4–25.8 GB single file | 22GB barely fits, 25GB does not | No Engram split, small KV headroom; derivative weights, verify provenance and quality yourself |
| [Basalt NVFP4 pack](https://huggingface.co/kaushikvira/Qwen4-35B-A3B-nvfp4-basalt) | NVFP4 + experts in RAM | 42.2 GB pack, 13.7 GiB resident on a 16GB card | Theoretically works on a 5090 Laptop (Blackwell), but needs an unmerged PR | Requires the Basalt `qwen4-35b` branch + CUDA 13; 16GB RTX 5060 Ti measured at 100–139 tok/s, 24GB should be roomier |

Takeaways:
- Best "works and keeps quality": still **UD-IQ4_XS**.
- Want an official GGUF without Unsloth's two-file layout: **ggml-org Q4_K_M** fits, but quality metrics are a clear tier lower and KV headroom on 24GB is tight.
- Want a measured long-context / 16GB recipe to copy: the two Jfish123 repos work, at the cost of 1–2 bit quality.
- No ISTA-DASLab Qwen4 quant found so far; Ollama has day-0 support, but no public size/speed table was found.

## 7. llama.cpp launch example for 24GB

Qwen4 support entered llama.cpp mainline in [#33626](https://github.com/ggml-org/llama.cpp/pull/33626); build the latest master.

```bash
# Thinking mode (recommended for coding / agents)
./llama.cpp/build/bin/llama-server \
  -hf unsloth/Qwen4-35B-A3B-GGUF:UD-IQ4_XS \
  -ngl 999 -fa on --jinja -c 32768 \
  --load-mode mmap --lazy-mode on -ot per_layer_token_embd=CPU \
  --spec-type draft-mtp --spec-draft-n-max 2 \
  --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0.0
```

```bash
# Non-thinking mode
./llama.cpp/build/bin/llama-server \
  -hf unsloth/Qwen4-35B-A3B-GGUF:UD-IQ4_XS \
  -ngl 999 -fa on --jinja -c 32768 \
  --load-mode mmap --lazy-mode on -ot per_layer_token_embd=CPU \
  --reasoning off \
  --temp 0.7 --top-p 0.8 --top-k 20 --min-p 0.0 --presence-penalty 1.5
```

One-command launchers: [`run-24gb.sh`](assets/run-24gb.sh) / [`run-24gb.ps1`](assets/run-24gb.ps1), with overridable parameters. For measurements, append a row using [`benchmarks/README.md`](assets/benchmarks-README.md).

Gotchas:
- Disable thinking with top-level `reasoning_effort` or `--reasoning off`; putting it in `chat_template_kwargs` causes HTTP 500.
- If experts spill to CPU RAM, change `--spec-draft-n-max` from 2 to 1.
- Keep the default `high` reasoning level for multi-turn agents; `low` is faster per turn but often needs more retries.
- For long video, set `longest_edge` to 469762048 in `video_preprocessor_config.json` (about 224K video tokens); add `--no-mmproj` if you do not need vision.

## 8. FAQ

**Q: `UD-IQ4_XS` or `UD-Q4_K_XL` on 24GB?**
A: `UD-IQ4_XS`. It uses 20.5 GB resident weights and leaves about 3 GB for KV cache and the vision encoder. `UD-Q4_K_XL` needs 24.7 GB, already over the limit, and squeezes context.

**Q: HTTP 500 after sending `{"chat_template_kwargs":{"reasoning_effort":"off"}}`?**
A: That nested field conflicts. Use top-level `{"reasoning_effort":"off"}` or the launch flag `--reasoning off`.

**Q: `verify: needs the profile-filled VRAM expert tier` / `no expert profile for qwen4exp-40x256` - is VRAM short?**
A: No. The expert profile is missing and the message is misleading. Pass `--expert-profile` in Basalt (see [issue #1264](https://github.com/jesdga95/basalt/issues/1264)).

**Q: Engine exits with `fused_gr_read_multi: invalid arguments`?**
A: Qwen4's 2048-wide non-Flash shape breaks when a batch window exceeds 8 rows. Workaround: `--max-running 1`, until Basalt PR #1262 / #1263 is merged.

**Q: MTP gets slower once experts spill to CPU RAM?**
A: Change `--spec-draft-n-max` from 2 to 1; depth 3 and 4 are slower. Official measurements put the sweet spot at depth 2.

**Q: Can 24GB run the full 1M context?**
A: With GGUF you need Engram on SSD and int8 KV; whether 1M fits depends on RAM and SSD speed. Official 1M numbers were measured with 128GB RAM or multiple cards. For 16GB single-card setups, see the Jfish123 128K / 256K repos.

**Q: Can RTX 3090 / 4090 run Basalt?**
A: Upstream still cannot (Blackwell sm_120 only, PR #1263 unmerged). A community Ada `sm_89` build has been measured on an RTX 4060 Ti 16GB ([issue #2](assets/community/rtx4060ti-16gb-basalt/README.md)), but 3090 / 4090 are not validated with that build; llama.cpp or Strata remain the safe options.

## 9. Changelog

- 2026-12-04: Initial version. Full Unsloth 21-quant table, 24GB recommendations, MTP / Engram notes, other 24GB quant sources, 8 official Unsloth charts; repo renamed and given bilingual READMEs, SEO description / topics / aliases / FAQ, benchmark template and one-command scripts.
- 2026-12-04: Rebuilt as a quantization × hardware × engine benchmark library. Added [BENCHMARKS.md](assets/BENCHMARKS.md) / [BENCHMARKS.en.md](assets/BENCHMARKS.en.md) with public measurements on RTX 3090 / 5090 / 5060 Ti, V100, Mac M5, MI355X and B200 across llama.cpp / Basalt / Strata / FreeToken / TokenSpeed / SGLang / vLLM; repo renamed to `qwen4-35b-a3b-benchmarks`.
- 2026-12-04: Added author's own RTX 5090 Laptop 24GB run (llama.cpp b12973 + UD-IQ4_XS + MTP depth 1): 3,391-4,033 tok/s prefill, up to 157.3 tok/s decode, +22.5% from MTP, 20,960/24,463 MiB VRAM; 8 theme-aware charts and raw data link.
- 2026-12-06: Added 13 measurements from a cross-source sweep (matrix 18 -> 31 rows): official Strata support (0.2.26+), seppia 1M context on one card, three-engine comparison on 2×3090, a 2014 Xeon old-card test, plus oMLX / LM Studio / RX 7600 personal reports. Added the "Find a recipe for your hardware" table and corrected the stale claim that Strata support was still a PR.
- 2026-12-06: Added cross-model quantization quality comparison — Top-1 / KLD / benchmark-retention curves (Artificial Analysis style) for Qwen4-35B-A3B / Qwen3.8-27B / Inkling-2-Mini / Qwen3.8-Flash-Next, with 4 theme-aware SVGs, an offline interactive explorer `quality-explorer.html` and bilingual `QUALITY_COMPARISON.md`; cross-publisher protocols are explicitly marked non-comparable.
- 2026-12-06: Added the "same-benchmark absolute score matrix" — 8 same-protocol panels / 66 quant variants, tests on the x-axis with one line per variant; includes an offline explorer `benchmark-matrix.html`, bilingual `BENCHMARK_MATRIX.md` and 16 theme-aware SVGs. Sources include ISTA GSQ-RCO's absolute reasoning scores, Qwen4's official four-model table, and KLX / LAMQ personal-repo paired evaluations; every protocol and dispute is annotated.
- 2026-12-06: Added the [Decision Explorer](assets/decision.html) — turns "which model / quant to pick" into an actionable verdict: a conclusion-first card at the top (why 24GB users should pick Qwen4 Q4 over 27B / Inkling / Flash-Next), a panorama scatter plot (size × estimated comparable score with a 24GB line), and a duel bench with an inequality check. Method: Qwen's official 12-test same-ruler baseline × each tier's fidelity, a directional cross-evaluation-set estimate. Data: `assets/decision/data.json`.
- 2026-12-06: Expanded the explorer 37→51 tiers across 7 real publisher panels (27B: ISTA/KLX/superalesha, 18 tiers; Inkling: LAMQ/QUASAR, 8 tiers); filled circle = primary panel, diamond = supplementary. Qwen4's other quantizers are flagged as a data gap (no same-protocol per-tier measurements) rather than fabricated. Added a static panorama `assets/decision/panorama.svg` (light/dark) at the top of the README; removed 13 old comparison-image embeds from the homepage (image files kept for the interactive explorers).
- 2026-12-06: Added a **color legend to the bottom-right of the homepage panorama** (static SVG) — one entry per line (8 lines = model × quantizer), color-coded by model, solid = primary / dashed = supplementary publisher, with tier counts. The legend is generated from data.json panels and grouped by model. GitHub homepage `<img>` does not execute JS so hover details are not possible there; the legend stands in, while hover interaction remains in `decision.html`.
- 2026-12-06: The panorama now has **two switchable lenses**. Lens A (task-score retention, for the verdict) adds 27B's 3 UD@ISTA same-protocol re-test tiers → 51→54 tiers / 8 panels, giving **an Unsloth line for all four models**. Lens B (Unsloth same-source Top-1) is new: same publisher, same Dynamic v3.1, comparing per-tier Top-1 curves of Qwen4 (21) / Flash-Next (10) / Inkling (9); 27B's official tier table is image-only with only scattered anchors, explicitly flagged as a gap rather than fabricated. Lens B is token-level agreement, not capability retention — it is not subtracted from Lens A scores and does not feed the duel bench. Unsloth's four official model pages were re-checked online for per-tier metric coverage.
- 2026-12-06: Slimmed the homepage — the panorama explanation is now one short paragraph (why Qwen4 + roughly where it lands), with details routed to `decision.html`, and a note that the repo's core is the device measurements. Panorama legend now uses full recognizable model names (Flash → Qwen3.8 Flash-Next, 27B → Qwen3.8-27B). Added `assets/decision/speed-by-hardware.svg` (zh/en × light/dark) — a horizontal bar chart of 18 representative device × engine combos from the speed table, colored by engine, placed above the hardware table; seppia's HumanEval peaks are noted as excluded.
- 2026-12-06: Added real Qwen4 quantized numbers for RTX Spark (MSI EdgeMesa 57.8->67.3), DGX Spark (48.06/49.10, 140.9 at 4 streams), ASUS GX10 (112.03), Apple M1/M2/M3/M5, AMD PRO 395 (92 / 82.1) and R9700 (191). **All merged into the existing "Hardware speed lookup" table and the same `speed-by-hardware.svg`, sorted by tok/s descending** — no separate home-device chart or section; the proxy chart and `unified-speed*.svg` were removed. No public PRO 495 single-stream figure was found as of this date, and that gap is stated explicitly.
- 2026-12-06: Added the repository URL at the bottom-right of the top charts. Since SVG does not render reliably in WeChat, homepage images now use **2x-resolution PNG** (hero / panorama / speed, zh-en × light-dark, 8 files; new generator `.workbuddy/tools/svg_to_png.py` renders via Edge), and both READMEs now reference `.png`. SVGs are kept for the interactive pages. The panorama canvas was also made taller so its footnote no longer overlaps the X-axis ticks.
- 2026-12-06: Merged community PR #1 (@2409324124): single RTX 3090 / llama.cpp b13023 measurements; Q4_K_M + Q8_0 MTP at 128K input lifts decode from 43.627 to 70.068 tok/s at depth 2 (96 requests / 32 configs raw CSV in `assets/community/rtx3090-llamacpp-b13023/`); matrix 31 -> 35 rows. Thanks for the contribution.
- 2026-12-07: Added a **Qwen4-35B-A3B x ISTA-DASLab GSQ-RCO** panel to the explorer (4 tiers: IQ2_S / Q2_K_XL / IQ3_XXS / IQ3_S) — the first per-tier quality measurements for Qwen4 from a second independent publisher. Official AIME25/GPQA-D/LCB v6 + task average vs BF16: IQ3_XXS 99.60% fidelity (14.03GB on-GPU), IQ3_S 99.27% (15.11GB). Different protocol from the Unsloth panel — compare shape, not absolute scores. Panorama / explorer / PNGs regenerated, 54->58 tiers, 8->9 panels.
- 2026-12-07: Charts now use **two-layer colors to distinguish quantizers**: line color and point outline still encode the model (keep the original "color = model" reading), while the point **fill** encodes the publisher — **Unsloth orange, GSQ-RCO purple**, UD@ISTA light orange, KLX blue, superalesha green, LAMQ teal, QUASAR pink. Filled circle / dashed diamond still mark primary / supplementary panels. The static panorama (light/dark PNG+SVG) and `decision.html` legends are updated; Qwen4 Unsloth and GSQ points are no longer confusable.
- 2026-12-07: Merged community [issue #2](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/issues/2) from @zefstones: single **RTX 4060 Ti 16GB Ada `sm_89` + Basalt 0.5.7 community Ada build + UD-Q4_K_XL v3** — 65.7 tok/s @8K, 58.6 @32K, 52.5 @128K, 46.9 @256K, 42.9 @512K; Hybrid MTP JSON 114.3 (depth 3), code 99.6 (depth 2); 512K SSD session restore 233.89->17.54 s (one run); experimental 1M `q4_0` KV at 29.3-30.8 tok/s (needs a verification hint, not a reliability claim), plus teacher-forced BF16 fidelity. Raw tables and limits in `assets/community/rtx4060ti-16gb-basalt/`; matrix 35->38 rows. Corrected the stale "Basalt Blackwell-only" claim — **upstream is still sm_120 only, but a community Ada build exists; 3090/4090 remain unvalidated**.

- 2026-12-07: Completed contributor attribution — added real-change authored commits for [@2409324124](https://github.com/2409324124) ([PR #1](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/pull/1)) and [@zefstones](https://github.com/zefstones) ([issue #2](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/issues/2)), each with a `## Provenance` note in their data directory. Thanks to both for the single-machine measurements.
- 2026-12-08: Added a **three-layer classified benchmark matrix** — every run carries three tags: **L1 hardware/VRAM** (tier x platform), **L2 quantization** (family x bit width), **L3 engine/driver** (engine x MTP/DFlash2/MoE-cache techniques); 48 runs total. New offline filter page `assets/matrix3d.html` (linked 3D filtering, sorting, author/derivative views), static overview chart (light/dark PNG+SVG), and `assets/matrix3d/data.json` as the single source; BENCHMARKS (both languages) gained a "3-layer tags" column. Added 9 first-hand local runs from a web search (N1-N9): Jeena RTX 3060 12GB 37->71 tok/s, Wanke Notes RTX 3060/V100 16GB ablation, CyberQ RTX 5060 Ti MTP-depth comparison, Mac mini M4 16GB, Splash+DFlash2 on M5 Max, V100 32GB 3.4GB-VRAM cache curve, custom mixed-precision quants. Derivative weights are marked ⚠️ and kept separate from official original weights.
- 2026-12-08: Added the working [online Quantization Selection Matrix 4D](https://models.specul.com/benchmark/matrix4d.html) to the top of the README and the GitHub About section — filter by task x model x VRAM tier x quant family / bit width x publisher protocol across 54 tiers with live estimated scores; cross-protocol results are directional only. Offline counterparts: `decision.html` and `matrix3d.html`.
- 2026-12-09: Merged community [PR #3](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/pull/3) (@luckiday): RTX 4080 SUPER 16GB + native Windows seppia v0.6.3 + DFlash2, 12 short prompts over three runs, median 100.03 tok/s end-to-end / 127.50 decode, TTFT P50 219.6 ms. ⚠️ Required freeing host memory and a 5,600 MiB host-pinning cap; inputs 32–736 tokens only — not a long-context claim. Matrix 48→49, lookup + speed chart synced; raw CSVs in `assets/community/rtx4080super-seppia/`. Thanks for the contribution.
- 2026-12-09: Added [Magnitude v0.3.20 official developer self-test](https://magnitude.dev/benchmarks#qwen4) (Tom Greenwald's 12-08 X post, verified against the first-party table): RTX 5090 decode **710** / prefill 14,696 tok/s (3090 277, DGX Spark 162, M5/M4/M2 Pro 99/96/36). ⚠️ NVFP4 44GB model larger than VRAM with experts streamed from SSD, 64K + speculative decoding (DFlash2) + defaults, rounded numbers; "nearly 3x" is speedup vs its own older version (241→710), **not cross-engine, not third-party, no quality metrics, do not mix with resident-VRAM rows** — not the general speed. BENCHMARKS rows 40-46, three-layer matrix 49→56, two lookup rows; special methodology excluded from the speed chart per the rule. Verbatim table + Methodology in `assets/community/magnitude-v0320-nvfp4/`.
- 2026-12-09: **Hardware lookup redesigned** — the old speed ranking is archived; the homepage now uses the [hardware quick-reference map](assets/decision/hardware-map-en.png): 6 VRAM tiers × 6 engine families plus 6 same-card engine-gain pairs. seppia peaks / Magnitude SSD streaming / derivative weights are ⚠ and excluded from cell ranges. The lookup is now a tier route table plus 37 tier-grouped detail rows, with a new [interactive hardware guide](assets/hardware-guide.html) (click a cell to see all 56 runs; filter by tier / engine / quant / methodology).
- 2026-12-09: **Homepage charts slimmed** — the three-layer overview duplicated the hardware map on the "hardware × engine" axis, so its image was removed from the homepage top and replaced with a short text entry plus the [offline interactive matrix](assets/matrix3d.html); the static overview moved to the top of [BENCHMARKS](assets/BENCHMARKS.en.md) (file kept). The homepage now reads as one chain: selection panorama → hardware map → detail table.
- 2026-12-09: **Community contributions attributed in the homepage table** — added [@2409324124's (PR #1)](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/pull/1) RTX 3090 / llama.cpp b13023 row (previously only in the changelog) and gave all three community runs a `@author · PR/issue · run` Source column: [@zefstones (issue #2)](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/issues/2), [@luckiday (PR #3)](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/pull/3). Added an "open an Issue/PR" callout below the table; detail rows 37 → 38.
- 2026-12-10: Matrix 56→**64 runs** (47–54): the 5090 Laptop four-engine same-box check entered the lookup (Strata 0.2.29 **265.0** / Basalt 0.7.2 NVFP4 **344.0** / Magnitude 0.3.23 137.0, author runs, [BENCHMARKS §0.1](assets/BENCHMARKS.en.md)); Basalt's 72-config full matrix + 1M context (§0.2; 8-stream aggregate 829.5 ⚠ kept separate); AMD official Day-0 HIP EP v0.5.4 (Strix Halo 395 **109.5** DFlash2, Gorgon Halo PRO 495 **62.6** — fills the PRO 495 gap); gshell.dev dual RTX 5060 Ti three-engine (Strata 153 JSON); Emerald v0.4.0 on RTX Spark N1X (solo code 208–213); llamaperf 4090 Kvark-Sparkle derivative (380.0 ⚠). Hardware map + interactive guide regenerated with 64 runs; new engines HIP EP / Emerald join the "Other / MLX" family; same-card gains add 5090 Laptop 157.3→344.0 (+119%, different weight recipes); the three-layer overview grew taller for the new engine tags.
- 2026-12-12: Matrix 64→**74 runs** (55–64): radeon-arena AMD three-device full-engine matrix (R9700 single/dual/quad Radiance IQ8R **187.4** single / 945 @32 slots, SGLang RDNA4 **64.0**, W7900 Radiance **98.6**, Strix Halo **45.5**, rows 55–59, leaderboard method, speed only); GPUwerk DGX Spark first-hand (llama.cpp MTP **64.4** / vLLM FP8 **38.2**, rows 60–61, ⚠ concurrency is aggregate); RTX 5090 desktop tuning (HF blog Abdelkareem: stock 204.3 → tuned **275.1** +34.6%, adaptive spec 809.8 / 1007.9, row 62); dev.to 5090 first-hand (UD-Q4_K_M 8K **197–202**, 250K 150.3, row 63); llamaperf 5090 basalt (**512.9** single, 8-slot aggregate 1,258.5 ⚠ not mixed, row 64). New engines Radiance / LexiEngine / Betelgeuse / Polystrata registered in the "Other / MLX" family; hardware map + interactive guide regenerated with 74 runs.
- 2026-12-13: Matrix 74→**77 runs** (65–67): three 12-12 first-hand additions via llamaperf — M3 Ultra 96GB Inco Splash Q6_K+DFlash2 (**199.0** short ctx; 185.8/150.6/159.5/117.5 at 262K–943K, 5/5 retrieval); 2× RTX Pro 4000 SFF Blackwell 70W Basalt NVFP4 (**185.0** average, peak 387; Strata 84 / llama.cpp 71 on the same hardware); RX 9070 XT 16GB Radiance 2.9.0 IQ5R-DF2 (HumanEval+ **373.7** avg / 553.6 peak, 16-slot aggregate 944.2, AIME 2025 93.33%). Charts and interactive guide regenerated with 77 runs.
- 2026-12-13: Matrix 77→**80 runs** (68–70): new engine **Atomic Engine** (Atomic Chat's own, a PolyStrata fork, `AtomicBot-ai/atomic-engine`) enters the lookup — official bench RTX 4070 Laptop 8GB **62.8** @2K / RTX 5090 Laptop 24GB **158.6** @2K (2.6–3.1× vs llama.cpp on 8GB/12GB cards, ~2× on 24GB/32GB); dev.to RTX 3070 Ti 8GB same-file engine swap **70.4** vs Strata plain 51.22 (1.4×, MTP acceptance ~98%). Also notes the Atomic Llama.cpp TurboQuant fork (KV cache up to 4.3× smaller). Charts and interactive guide regenerated with 80 runs.
- 2026-12-13: Matrix 80→**88 runs** (81–88): five more genuinely independent new engines entered the lookup — **qwengine** (satellitedown C++20/CUDA, 5090 DFlash2 **1,144.6** @coding-turn1, pp32768 peak 1,448.7 ⚠ code-peak methodology), **NInfer-all** (iamwavecut, 4090 UD-IQ4_XS+DFlash2 **378.3**, 35-min sustained load zero crash), **tqLLM** (YTan2000, 3090 peak 514.1 / V100 2.97× / 5060 Ti 1.40×, 100% --exact parity), **DankAttn** (Dankpaws from-scratch Metal 4 engine, M5 Ultra Burst edit peak **914.1**, ⚠ only speeds up editing existing text). Engines 28→32, all join the "Other / MLX" family. Charts and interactive guide regenerated with 88 runs.
- 2026-12-14: Matrix 88→**92 runs** (89–92): four 12-13 first-hand Reddit additions — Gauss8D RTX 3060 12GB invram-run 2.13-bit (86.5, ⚠ extreme quant), Strix Halo 128GB Q8_0 llama.cpp Vulkan (42.0, same-box Flash-Next/27B refs), Heretic v3 RTX 3080 10GB Strata (134.4, ⚠ derivative quant), M5 Max 128GB oMLX+Splash UD-Q8_K_XL (~150). New runtime invram-run joins the "Other / MLX" family. Charts and interactive guide regenerated with 92 runs.


- 2026-12-20: Matrix 106→**110 runs** — added four first-hand community runs: RTX 5060 Ti 16GB Strata Ultra vs Hybrid NVFP4-expert A/B (76.5→126.1 prose, 268.2 code edit; rows 107–108), RTX 4060 Ti 16GB PolyStrata Q4_K_M 512K steady (129.2 thinking, 488K 15/15; row 109, ⚠ derivative uncensored), Raspberry Pi 5 + MI50 32GB RustingStrata (48.8 MTP @0; row 110). Engines 27→28; new engine RustingStrata. Community archive: `assets/community/github-2026-12-20/` · `assets/community/github-2026-12-20b/`.

- 2026-12-20 (wave 5): Matrix 110→**114 runs** — four community first-hand runs: 8GB laptop Qwen4-8G-Turbo peak 186.67 (114, ⚠ uncensored derivative), RX 9070 XT Strata HIP 151.0 / prefill 4,381 (112, ⚠ abliterated), RTX 4090 audit 263.0 @128K / 242.7 @120K (113), 2× Tesla P100 q4e 156.3 / 4-way aggregate 220 (111). Engines 28→29 (q4e / Qwen4-8G-Turbo).

## 10. Sources

- Community archive (2026-12-20, rows 107–110): [assets/community/github-2026-12-20/README.md](assets/community/github-2026-12-20/README.md)
- Sister benchmark repos: [mistral-5-nano-nemochonk-95b-benchmarks](https://github.com/lifeidle/mistral-5-nano-nemochonk-95b-benchmarks) · [muse-glimmer-1.5-30b-benchmarks](https://github.com/lifeidle/muse-glimmer-1.5-30b-benchmarks) · [llm-quant-benchmarks](https://github.com/lifeidle/llm-quant-benchmarks) · [qwen4-27b-flash-air-forecast](https://github.com/lifeidle/qwen4-27b-flash-air-forecast)

- Project docs: [Project summary](assets/PROJECT_SUMMARY.en.md) · [AI handoff](assets/HANDOFF.en.md)
- [Unsloth: Qwen4-35B-A3B run guide](https://unsloth.ai/docs/models/qwen4) (quant table, speeds, MTP, Engram swapping, 24GB advice)
- [unsloth/Qwen4-35B-A3B-GGUF](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF)
- [Qwen/Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B)
- [ggml-org/Qwen4-35B-A3B-GGUF](https://huggingface.co/ggml-org/Qwen4-35B-A3B-GGUF) (official Q4_K_M / Q6_K / Q8_0 and KLD numbers)
- [Jfish123 16GB setup](https://huggingface.co/Jfish123/Qwen4-35B-A3B-Smart-16GB-GGUF) / [256K setup](https://huggingface.co/Jfish123/Qwen4-35B-A3B-256K-16GB-GGUF) (measured launch configs)
- [sfumato-ai/seppia](https://github.com/sfumato-ai/seppia) (bare-metal C++, 1M context on one 24GiB card) · [tonyd2wild](https://github.com/tonyd2wild/Qwen4-35B-A3B-RTX3090) (W4A16 + DFlash2)
- [llamaperf Qwen4 model page](https://llamaperf.com/model/qwen4) · [Mykola Aleksandrov 5090 engine comparison](https://www.mykolaaleksandrov.dev/posts/2026/12/strata-vs-llamacpp-qwen4) · [2014 Xeon Strata vs llama.cpp](https://wpnews.pro/news/qwen4-on-a-2014-xeon-reaches-104-tokens-per-second-strata-against-llama-cpp)
- Quality comparison sources: [AtomicChat 27B](https://huggingface.co/AtomicChat/Qwen3.8-27B-GGUF) · [Bartowski+SINQ 27B](https://huggingface.co/Anbeeld/Qwen3.8-27B-GGUF-Bartowski-SINQ) · [QUASAR-QAT Inkling-2-Mini](https://huggingface.co/QUASAR-QAT/Inkling-2-Mini-GGUF) · [AtomicChat Inkling-2-Mini](https://huggingface.co/AtomicChat/Inkling-2-Mini-GGUF) · [Unsloth Flash-Next D3.1](https://www.unsloth.ai/docs/zh/ji-chu/dynamic-3.0-ggufs) · [ISTA GSQ-RCO](https://huggingface.co/pfeifferj/Qwen3.8-Flash-Next-GSQ-RCO-GGUF)
- [ISTA-DASLab Qwen4 GSQ-RCO](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF) (per-tier Qwen4 quality: AIME25/GPQA-D/LCB v6, 4 tiers)
- [@zefstones' RTX 4060 Ti 16GB Ada measurements](assets/community/rtx4060ti-16gb-basalt/README.md) (Basalt 0.5.7 community `sm_89` build + UD-Q4_K_XL v3; [issue #2](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/issues/2))
- Same-benchmark matrix sources: [ISTA 27B GSQ-RCO](https://huggingface.co/ISTA-DASLab/Qwen3.8-27B-GSQ-RCO-GGUF) · [ISTA Flash-Next GSQ-RCO](https://huggingface.co/ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF) · [Unsloth's rebuttal of ISTA](https://unsloth.ai/docs/models/qwen3.8.md) · [KLX 27B (personal repo)](https://huggingface.co/KarLexAI/Qwen3.8-27B-GGUF) · [LAMQ Inkling 5.4GB (personal repo)](https://huggingface.co/shinmegamiboson/Inkling-2-Mini-LookAtMyQuant-5.4GB) · [27B 300-task + agentic](https://vramcalculator.com/qwen-3-8-27b-quantization) · [GSQ-RCO table mirror](https://eogee.com/article/226)
- Engine status: Strata officially supported since 0.2.26; Basalt is still [PR #1263](https://github.com/jesdga95/basalt/pull/1263)

> Checked 2026-12-04, extended through 2026-12-10 / 2026-12-12. Engines and quants move fast; refer to the linked sources. ⚠️ Short-prompt peaks with block-diffusion drafting are not the same as sustained decode.
- 2026-12-16: Matrix 92→**95 runs**: PR #5 merged (93, Apple M1 Pro 16GB derivative 2-bit Unbound + self-trained EnCode DFlash2, 28.23→35.10 tok/s +24.3%, ⚠ derivative) plus two 12-15 first-hand llamaperf runs (94 2× RTX 5060 Ti Basalt NVFP4 TP2 315.5 tok/s, ⚠ single smoke pass; 95 AMD MI50 32GB Strata Q6_K_XL 89.96, median of 5). Charts and interactive guide regenerated with 95 runs.
- 2026-12-17: Matrix 95→**97 runs**: two 12-16 first-hand llamaperf additions, both ⚠ derivative weights — 96 RTX 3060 12GB Basalt abliterated UD-Q4_K_XL (75.0, 512K); 97 RTX 5090 Basalt Apex MXFP8 (peak **776.9**, highest 5090 single-stream in this repo, but a BF16 MoE post-training fine-tuned derivative, not official stock weights; several benchmarks improved vs stock but IFEval/HumanEval+ regressed). Charts and interactive guide regenerated with 97 runs.
- 2026-12-18: Matrix 97→**102 runs**: five first-hand 12-17/18 additions — RX 9070 XT GSQ-RCO IQ3_XXS (171.3, self-claimed 16GB record, HumanEval+ 94.51%); JetBrains official Junie Local Strata fork (RTX 4070 SUPER 12GB **167** / 5070 Ti 16GB 324 / RTX 3090 321, 500K ctx, 57/100 quality ties FP8, ⚠ early preview); Google **LiteRT-LM** new engine single-file build (5080 Laptop Q2 125 / 4090 Q4 198, MTP off); W7900D 48GB MTP comparison (Q4_K_XL 101→137). Engines 33→34 (LiteRT-LM). Charts and interactive guide regenerated with 102 runs.
- 2026-12-19: Matrix 102→**104 runs**: two 12-18 first-hand llamaperf runs — 103 RX 9070 XT 16GB Strata v0.2.34 + DFlash2 (**174.4** avg / 326 peak, Strata peak record; HE+ 92.68%, LCB v6 76.67%); 104 R9700 32GB Radiance Heretic v3 (180.2, ⚠ derivative uncensored). Charts and interactive guide regenerated with 104 runs.
- 2026-12-19: Matrix 104→**106 runs**: merged author self-test repo `qwen4-35b-a3b-5090-laptop-24gb` (full raw archive at `assets/community/author-5090-laptop/`) — 105 Swift NVFP4 production stack (xhigh output tokens −41%, wall clock −12%, ⚠ derivative base); 106 Basalt 72-config matrix + full 1M (8u aggregate 829.5, 1M TTFT 117.6s). ★/47/48/49 source links now point to the in-repo archive. Original repo renamed to `mistral-5-nano-nemochonk-95b-benchmarks` and rebuilt as a Mistral 5 Nano benchmark repo.
- 2026-12-20: Streamlined homepage - removed the selection panorama image (`assets/decision/panorama.png`, file kept) that overlapped with the unified first chart; the "estimated score after quantization" chart is now the sole cross-model comparison. The "Why Qwen4" rationale moved under the first chart, with `decision.html` kept as a text link. Aligns with the muse-glimmer repo's 12-19 simplification.
- 2026-12-20: Streamlined first-chart prose - compressed the generic template blurb, long method paragraph, and verbose "why pick" into a read-guide + one-line method + one-line rationale; rationale and decision.html entry kept, aligned with the muse repo.
- 2026-12-20: Added interactive first chart `assets/unified/local-quant/interactive.html` (one shared engine, per-repo embedded data) - view 1 six-model comparison, click this repo's model to reach view 2 per-tier per-provider fidelity with provider/bit/size/fidelity filters and a sortable pick table; cross-provider compares relative-to-full retention only. Homepage first-chart prose trimmed again; static image kept as offline fallback.

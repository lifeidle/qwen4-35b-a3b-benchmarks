# Qwen4-35B-A3B benchmark matrix: quantization × hardware × engine

简体中文 · [English](BENCHMARKS.en.md) · Back to [README](../README.en.md)

> Method: every number is taken from a public GitHub / Hugging Face repo, official model card or community report and kept as reported - **no cross-source recalculation**. Higher tok/s is better. Quality columns keep each source's own metric (accuracy / KLD / Top-1 / agreement).
> Prompt length, KV precision, reasoning effort and batch size differ between sources; check the "Context / conditions" column before comparing.
> To filter all 104 runs by VRAM tier / engine / quant and click the map → [interactive hardware guide](hardware-guide.html); static homepage chart: [hardware map](decision/hardware-map-en.png).

> Every run carries three tags: **L1 hardware/VRAM × L2 quantization × L3 engine/driver technique**. The static overview (record count per tag) is below; filter by any dimension in the [offline interactive matrix](matrix3d.html).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="matrix3d/overview-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="matrix3d/overview.png">
  <img src="matrix3d/overview.png" alt="Three-layer overview: hardware/VRAM x quantization x engine technique">
</picture>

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

**Not tested**: partial expert offload with `--moe-cache-mib`, MTP depth 2/3, vision `mmproj`, 64K+ context, Q4 KV, multi-GPU, formal quality benchmarks (PPL / GSM8K / BFCL). Raw JSON and repro scripts: [source repo](https://github.com/lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB).

### 0.1 Four-engine benchmark on the same laptop (2026-12-09)

Same machine, same `run_bench.py` and prompts, 32K context, single runs. The four combinations use **different weight recipes**, so the speed gaps are engine + weight recipe, not a pure engine A/B.

| Combination | Weight / quant | Code·reasoning high | 16K prefill | 4-slot aggregate | Peak VRAM |
| --- | --- | ---: | ---: | ---: | ---: |
| llama.cpp b12973 | Unsloth UD-IQ4_XS + MTP depth 1 | 157.3 | 4,009 | 156.3 | 20,960 MiB |
| **Strata 0.2.29** | same-dir UD-IQ4_XS + MTP sidecar | 265.0 | 5,819 | 190.8 | 22,024 MiB |
| **Basalt 0.7.2** | calibrated NVFP4 + int8 dense + DFlash2 | **344.0** (off) / 335.5 (high) | **15,736** | **325.7** | 22,214 MiB |
| Magnitude 0.3.23 | NVFP4 (NVFP4 experts + Q8_0 core) + DFlash2 | 137.0 | 2,795 | 90.8 | 22,290 MiB |

Selection: **switch weight packs → Basalt (fastest); keep UD-IQ4_XS → Strata; want simplicity → llama.cpp; Magnitude not recommended here** (official ~192 tok/s estimate not reproduced). On quality, Basalt NVFP4 over 417 conversations: KLD 0.0711 / Top-1 93.67% / code 97.62% / reasoning 97.79% / chat 91.36% — strong on code/reasoning, slightly weaker on chat/multilingual.

### 0.2 Basalt NVFP4 full matrix (2026-12-10, 72 configs + long context)

8 concurrency × 9 spec levels = 72 configs, 5 rounds each:

- **8 concurrent / DFlash2 spec 6: 829.5 tok/s aggregate** (5-round range 719.3–844.3). ⚠️ This is 8-slot aggregate throughput, **do not rank it together with single-stream numbers above**.
- Single request / DFlash2 spec 8: 374.4 tok/s aggregate; in-engine decode median 438.6.
- MTP control: 315.8 single / 527.0 at 8 concurrent, both below DFlash2.
- Long context: 32K / 64K / 128K / 256K / 512K all pass; **a 1,048,446-token request: TTFT 117.6s, prefill 8,912, decode 113.9 tok/s**.
- Basalt MXFP8 is closer to BF16 (KLD 0.0390 / Top-1 95.37%) but 61.9GB — impractical on a 24GB machine.

Full matrix, stability metrics and charts: [source repo basalt-matrix.md](https://github.com/lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB/blob/main/docs/basalt-matrix.md).

## 1. Matrix overview

> **Three-layer view**: every run carries three tags — **L1 hardware/VRAM** (hardware column + VRAM tier), **L2 quantization** (quant column + bit width), **L3 engine/technique** (engine column + MTP/DFlash2/MoE-cache etc.). The last table column gives machine-readable tags; filter by any dimension in the offline [matrix3d.html](matrix3d.html), or see the static [overview.png](matrix3d/overview.png).
> **9 new first-hand local runs (2026-12-08, N1-N9)**: RTX 3060 12GB / V100 16GB / V100 32GB cache curves, RTX 5060 Ti 16GB MTP-depth comparison, Mac mini M4 16GB, Splash + DFlash2, custom mixed-precision quants. Derivative weights are marked ⚠️ and **never ranked together with official original weights**.
> **7 Magnitude v0.3.20 official developer self-test rows added 2026-12-09 (40-46)**: ⚠️ these are **v0.3.20 vs its own older version** (the media "nearly 3x" comes from this), not a cross-engine comparison. Quant is NVFP4 44GB, model larger than VRAM with experts streamed from SSD, 64K context + speculative decoding + engine defaults, numbers rounded. **Do not mix with the "resident VRAM / regular chat" rows** — these are not the general speed of Qwen4-35B-A3B on those cards. Raw data and Methodology: [community table](community/magnitude-v0320-nvfp4/README.md).
> **8 rows added 2026-12-10 (47-54)**: same-laptop four-engine cross-check on the 5090 Laptop (Strata 0.2.29 / Basalt 0.7.2 NVFP4 / Magnitude 0.3.23, rows 47-49, incl. Basalt's 72-config full matrix and 1M context), AMD official Day-0 HIP EP v0.5.4 (Strix Halo 395 + Gorgon Halo PRO 495, 50-51), gshell.dev dual RTX 5060 Ti three engines (52), Emerald v0.4.0 on RTX Spark N1X (53), llamaperf 4090 Kvark-Sparkle derivative (54, ⚠️ derivative). Rows 47-49 are author self-tests on one machine; **829.5 is 8-slot aggregate throughput** and must not be ranked with single-stream numbers.
> **10 rows added 2026-12-12 (55-64)**: radeon-arena AMD three-device full-engine matrix (R9700 single/dual/quad, W7900, Strix Halo; Radiance / SGLang RDNA4 / Strata / llama.cpp / vLLM, rows 55-59, leaderboard method tg512, speed only no quality), GPUwerk DGX Spark first-hand tests (llama.cpp + vLLM, 60-61), RTX 5090 desktop tuning (HF blog Abdelkareem, 62), dev.to 5090 first-hand (63), llamaperf 5090 basalt 512.9 (64, ⚠ 8-slot aggregate 1,258.5 kept separate). **Concurrency figures in 55-59 and 60-61 are aggregate — do not mix with single stream.**
> **3 rows added 2026-12-13 (65-67)**: three first-hand 12-12 additions via llamaperf — M3 Ultra 96GB Inco Splash (65), 2× RTX Pro 4000 SFF Blackwell Basalt (66), RX 9070 XT 16GB Radiance (67, ⚠ 16-slot aggregate 944.2 kept separate).
> **3 rows added 2026-12-13 (68-70)**: new engine **Atomic Engine** (Atomic Chat's own, a PolyStrata fork) — official bench on RTX 4070 Laptop 8GB / RTX 5090 Laptop 24GB (68-69), dev.to RTX 3070 Ti 8GB same-file engine-swap test (70). Atomic Engine joins the "Other / MLX" family.
> **8 rows added 2026-12-13 (81-88)**: five more independent new engines — qwengine (81/88, 5090 NVFP4 DFlash2), NInfer-all (82, 4090), tqLLM (83–85, 3090/V100/5060 Ti), DankAttn (86–87, M5 Ultra/M5 MBP). Row 88 is a long-prefill peak methodology (⚠ not mixed); row 86 is an edit-task peak (⚠ edit-only speedup).
> **4 rows added 2026-12-14 (89-92)**: four 12-13 first-hand Reddit additions — Gauss8D RTX 3060 (89, ⚠ extreme quant), Strix Halo Q8_0 (90), Heretic v3 RTX 3080 (91, ⚠ derivative quant), M5 Max oMLX+Splash (92, ⚠ aggregate methodology).
> **3 rows added 2026-12-16 (93-95)**: PR #5 Apple M1 Pro 16GB derivative 2-bit (93, ⚠ derivative); 2× RTX 5060 Ti Basalt NVFP4 TP2 (94, ⚠ single smoke pass); AMD MI50 32GB Strata (95).
> **2 rows added 2026-12-17 (96-97)**: two 12-16 first-hand llamaperf runs — RTX 3060 abliterated (96, ⚠ derivative), RTX 5090 Apex MXFP8 (97, ⚠ derivative fine-tune, peak 776.9).
> **5 rows added 2026-12-18 (98-102)**: RX 9070 XT GSQ-RCO (98), JetBrains Junie Local Strata fork (99-100), Google LiteRT-LM new engine (101), W7900D MTP comparison (102).
> **2 rows added 2026-12-19 (103-104)**: RX 9070 XT + DFlash2 Strata peak record (103), R9700 Heretic v3 (104, ⚠ derivative).

| # | Hardware | Engine | Quant / precision | Context | Decode tok/s | Prefill tok/s | Quality | VRAM / RAM | 3-layer tags | Source |
| ---: | --- | --- | --- | ---: | --- | ---: | --- | --- | --- | --- |
| **★** | **RTX 5090 Laptop 24GB** | **llama.cpp b12973** | **UD-IQ4_XS + MTP depth 1, Q8 KV** | **32K** | **84-157 (code/reasoning 133-157)** | **3,391-4,033 @2K-16K; 3,766 @30K** | **MTP +22.5%, ~94.6% draft acceptance** | **20,960 / 24,463 MiB (85.7%)** | L1:24GB·NVIDIA / L2:UD-IQ·4-bit / L3:llama.cpp·MTP·KV量化 | **[Author's own run](https://github.com/lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB)** |
| 1 | B200 | llama.cpp | Unsloth UD-IQ4_XS | - | 172.3 (tg128) | 6,148 (pp4096) | 95.2% accuracy, KLD 0.0532, Top-1 91.83% | 20.5 GB resident | L1:服务器·服务器卡 / L2:UD-IQ·4-bit / L3:llama.cpp·基线 | [Unsloth guide](https://unsloth.ai/docs/models/qwen4) |
| 2 | B200 | llama.cpp | Unsloth UD-Q4_K_XL | - | 167.3 | 7,533 | 95.0%, KLD 0.0375, Top-1 93.20% | 24.7 GB resident | L1:服务器·服务器卡 / L2:UD-Q·4-bit / L3:llama.cpp·基线 | [Unsloth guide](https://unsloth.ai/docs/models/qwen4) |
| 3 | RTX 5090 32GB | llama.cpp | UD-Q4_K_XL + MTP | - | 224.0 code / 205.3 prose (no draft 174.9 / 168.6) | - | depth 2 acceptance 0.68 | 32 GB | L1:32GB·NVIDIA / L2:UD-Q·4-bit / L3:llama.cpp·MTP | [Unsloth guide](https://unsloth.ai/docs/models/qwen4) |
| 4 | RTX 5090 32GB | Basalt | NVFP4 pack + MTP | 262K | 351 chat / 439 structured / 298 prose (MTP off 242) | 16,390 @16.7K | KLD 0.0196-0.0230, Top-1 95.2-95.7% | all experts resident | L1:32GB·NVIDIA / L2:NVFP4·FP / L3:Basalt·MTP | [Basalt PR #1263](https://github.com/jesdga95/basalt/pull/1263) |
| 5 | RTX 5090 32GB | Basalt / llama.cpp | UD-Q4_K_M GGUF | 512 | 206.4 / 204.6; llama.cpp b12973 187.5 / 190.2, +MTP 219.9 / 207.3 | - | coherent output, no quality suite | 21.4 GiB loaded | L1:32GB·NVIDIA / L2:UD-Q·4-bit / L3:llama.cpp·Basalt·基线 | [Basalt PR #1258](https://github.com/jesdga95/basalt/pull/1258) |
| 6 | RTX 5060 Ti 16GB | Basalt | NVFP4 pack + MTP | - | 104 chat / 139 structured / 100 prose | - | expert hit rate 99.5% | 13.7 GiB card + 6.0 GiB RAM | L1:16GB·NVIDIA / L2:NVFP4·FP / L3:Basalt·MTP | [Basalt PR #1263](https://github.com/jesdga95/basalt/pull/1263) |
| 7 | RTX 3090 24GB | llama.cpp | UD-Q4_K_XL, F16 KV, draft-MTP, `-cmoe` offload | 35K | 60.0 | - | xhigh reasoning, generated in opencode | 24 GB | L1:24GB·NVIDIA / L2:UD-Q·4-bit / L3:llama.cpp·MTP·MoE缓存·KV量化 | [llamaperf report](https://llamaperf.com/report/61a14a43-e42d-4358-9f70-664768f3463a) |
| 8 | RTX 3090 24GB | llama.cpp b12973 | UD-IQ4_XS | 57,344 | 109.6 baseline / 147.6 native MTP | 2,371 / 2,179 | 96/96 greedy MTP parity | 24 GiB + 32 GiB DDR3 RAM | L1:24GB·NVIDIA / L2:UD-IQ·4-bit / L3:llama.cpp·MTP | [UnsignedChad/qwen4-freetoken-mtp](https://github.com/UnsignedChad/qwen4-freetoken-mtp) |
| 9 | RTX 3090 24GB | FreeToken 0.2.3 | UD-IQ4_XS + external Q8_0 MTP head | 8K / 57K | 177.0 offload / **198.0 fused** | 148 / **3,678** | 96/96 greedy parity, 103/168 proposed accepted | same as above | L1:24GB·NVIDIA / L2:UD-IQ·4-bit / L3:FreeToken·MTP | [same repo](https://github.com/UnsignedChad/qwen4-freetoken-mtp) |
| 10 | RTX 5080 16GB | llama.cpp | UD-IQ2_XXS + IQ4_NL Engram | 131K | ~120 | - | 2-bit, quality drops | 11.9 GB weights + 11.5 GB table on disk/RAM | L1:16GB·NVIDIA / L2:UD-IQ·2-bit / L3:llama.cpp·PLE卸载 | [Jfish123 Smart-16GB](https://huggingface.co/Jfish123/Qwen4-35B-A3B-Smart-16GB-GGUF) |
| 11 | RTX 5080 16GB | llama.cpp | UD-IQ1_M + IQ4_NL Engram | 262K | ~89 | ~3,900 | 1-bit class, for very long context only | 10.8 GB + 11.5 GB | L1:16GB·NVIDIA / L2:UD-IQ·1-bit / L3:llama.cpp·PLE卸载 | [Jfish123 256K-16GB](https://huggingface.co/Jfish123/Qwen4-35B-A3B-256K-16GB-GGUF) |
| 12 | 3× V100 16GB | Strata q4_lite | UD-Q4_K_M | 32K-1M | 100.6-104.3; 110-120 at 1M | 4K 2,550-2,626 / 16K 4,490-4,756 / long 2,883 | needle retrieval correct | 48 GiB total VRAM | L1:48GB+·多卡 / L2:UD-Q·4-bit / L3:Strata·基线 | [Strata PR #7774](https://github.com/Niko1221/Strata/pull/7774) |
| 13 | 1× V100 16GB | Strata q4_lite | UD-Q4_K_M | 256K | 77.8 | 2,498-2,606 | - | 16 GiB | L1:16GB·NVIDIA / L2:UD-Q·4-bit / L3:Strata·基线 | [Strata PR #7774](https://github.com/Niko1221/Strata/pull/7774) |
| 14 | Mac M5 Ultra 96GB | Strata Metal | UD-IQ4_XS | 200K | ~150 no draft; MTP 147 / 167 / 215 / 230 | 4,700 @200K | 200K passphrase found | 23-26 GiB wired | L1:统一内存·Apple / L2:UD-IQ·4-bit / L3:Strata·基线 | [Strata PR comment](https://github.com/Niko1221/Strata/pull/7774#issuecomment-7400735313) |
| 15 | Mac M5 Max 128GB | MLX | Unsloth MLX 4-bit | 512 / 4,096 | 75 / 69 | 2,711 / 3,977 | KLD 0.0432, Top-1 92.80%, PPL +3.94% | peak 35.0 / 36.2 GB | L1:统一内存·Apple / L2:其他·4-bit / L3:MLX·基线 | [Unsloth guide](https://unsloth.ai/docs/models/qwen4) |
| 16 | MI355X (gfx950) | TokenSpeed | AMD Quark MXFP4 + monokernel | 8K/1K | 673 / user (c1), TTFT 0.115 s | - | GSM8K 94.5%, batch16 TPOT 5.0->3.2 ms | server class | L1:服务器·AMD / L2:MXFP4·FP / L3:TokenSpeed·基线 | [TokenSpeed PR #4173](https://github.com/lightseekorg/tokenspeed/pull/4173) |
| 17 | MI355X | SGLang | BF16 + EAGLE monokernel | ISL 8192 / OSL 1024 | c1 494.3 (+41.6%), c4 1,007.8 (+11.1%) | - | P90 interactivity +22-28% | server class | L1:服务器·AMD / L2:BF16·FP / L3:SGLang·基线 | [sgl-amd PR #254](https://github.com/sgl-project/sgl-amd-mono/pull/254) |
| 18 | 2× B200 | vLLM Dynamo | FP8 recipe | 1M | throughput not published | - | text/image/video/tool calls pass | 2×B200 | L1:服务器·服务器卡 / L2:FP8·FP / L3:vLLM·基线 | [Dynamo PR #20058](https://github.com/ai-dynamo/dynamo/pull/20058) |
| 19 | RTX 4090D 24GB | Strata 0.2.27 q4_lite | Balanced 22.64GB + PLE-Q4 + MTP | 32K / int8 KV | 132-143 chat, **167.7 sustained decode** | 1,572 / 1,581 / 1,490 @512/4K/16K | ~97% experts resident; MTP +27.6-62.3%; 3/3 needle | 25.45 / 25.76 GB | L1:24GB·NVIDIA / L2:其他·混合 / L3:Strata·MTP·PLE卸载 | [CN community test](https://mp.weixin.qq.com/s?__biz=MzAxNDMyODIzNA==&mid=2453330553&idx=1&sn=0d2a00ebe72030090615618856dbce3b) |
| 20 | RTX 5090 32GB | Strata 0.2.26 Ultra vs llama.cpp b12977 | `.strata` Ultra vs UD-Q4_K_XL | 256K | **157/133 (Strata)** vs 62.8/57.7 (llama) | 3,520/3,488 (llama) vs 3,120/1,920 (Strata) | same box/prompts, engine experience; different quant packs | 128 GB RAM | L1:32GB·NVIDIA / L2:UD-Q·4-bit / L3:llama.cpp·Strata·基线 | [Mykola Aleksandrov](https://www.mykolaaleksandrov.dev/posts/2026/12/strata-vs-llamacpp-qwen4) |
| 21 | 2× RTX 3090 48GB | vLLM FP8 TP=2 + MTP3 | FP8 + FP8 KV | 262K | **202.8** @48K, 192.7 @262K | **6,903** @48K, 6,621 @262K | no MTP drops to ~113; 4 slots | 46 GiB VRAM + 42 GiB RAM | L1:48GB+·多卡 / L2:FP8·FP / L3:vLLM·MTP·张量切分 | [llamaperf](https://llamaperf.com/report/ff85ada4-b70f-41a4-8570-09ee351b8923) |
| 22 | 2× RTX 3090 48GB | exllamav3/TabbyAPI | EXL3 5.13 bpw | 262K | 150.0 @48K, 138.5 full depth | **7,333 / 6,975** | same-box comparison with row 21 | - | L1:48GB+·多卡 / L2:EXL3·FP / L3:exllamav3·基线 | [same](https://llamaperf.com/report/ff85ada4-b70f-41a4-8570-09ee351b8923) |
| 23 | 2× RTX 3090 48GB | vLLM qwen4 + DFlash2 | Tech2wild W4A16 + FP8 PLE | 262K / 491K | 329.4 code / 152.2 prose | - | NLL 0.979 vs FP8 ref 0.987; top-1 92.7% | 12 GiB/card | L1:48GB+·多卡 / L2:W4A16·FP / L3:vLLM·DFlash2·PLE卸载 | [tonyd2wild](https://github.com/tonyd2wild/Qwen4-35B-A3B-RTX3090) |
| 24 | RTX 3090 24GB | inference.rs | UD-IQ4_XS | 128K | **141** -> MTP2 189 -> DFlash2 **265** | - | KLD 0.0652 (custom R1 recipe 0.0610) | 128 GB DDR4 | L1:24GB·NVIDIA / L2:UD-IQ·4-bit / L3:inference.rs·基线 | [llamaperf](https://llamaperf.com/report/94929935-5e8d-4b59-9d07-98228a99f368) |
| 25 | RTX 4090 24GB | llama.cpp b12973 | UD-Q4_K_XL + MTP1 | 32K | 149.6 (127.6 without MTP) | 5,233 | agent 12/12; MTP gives nothing on 12GB RTX 5070 | 24 GB + 11.5GB engram in RAM | L1:24GB·NVIDIA / L2:UD-Q·4-bit / L3:llama.cpp·MTP·PLE卸载 | [llamaperf](https://llamaperf.com/report/5e26a1ef-0321-4e6a-b057-3aef937a5cdf) |
| 26 | RTX 4090 / 3090 24GiB | seppia v0.5.0 | UD-IQ4_XS + DFlash2 + seal2 KV | 32K / 512K / **1M** | peak **854.3** (4090 HumanEval) / 598.3 (3090); 470.0 live chat | 18,891 @4K (4090 fp8); 12,733 @512K (seal2) | 1M ctx fits in 23.0/22.4 GiB; needle 2/2; 854 is a short-prompt peak, not comparable to long ctx | 23.0 GiB | L1:24GB·NVIDIA / L2:UD-IQ·4-bit / L3:seppia·DFlash2·KV量化 | [sfumato-ai/seppia](https://github.com/sfumato-ai/seppia) |
| 27 | RTX 4070 12GB / 4070+3060 | Strata 0.2.26 vs llama.cpp b12974 | ggml-org Q4_K_M | 64K / 256K | **104** (Strata single) vs 46.5 (llama); dual 75 vs 21 | 248K prompt: Strata 93 s vs llama 4:49 | 2014 Xeon X99 + 128GB DDR3; Strata 2.9 J/token vs llama 4.5 | 40-52 GB RAM | L1:12GB·NVIDIA / L2:Q4_K·4-bit / L3:llama.cpp·Strata·基线 | [Gian Luca Bailo](https://wpnews.pro/news/qwen4-on-a-2014-xeon-reaches-104-tokens-per-second-strata-against-llama-cpp) |
| 28 | M5 Max 36GB | oMLX v0.8.5 | oQ4e + MTP | 1K / 16K | 127.0 @1K, peak 149.5 @16K | 3,138 @4K | MTP off 64.6; oQ3e 58.5 | 21.9-27.3 GB | L1:统一内存·Apple / L2:其他·4-bit / L3:oMLX·MLX·MTP | [RigBase/oMLX](https://getrigbase.com/builds/omlx-m5-max-32c-36gb-qwen4-35b-a3b-oq4e-mtp) |
| 29 | 2× RTX 3060 12GB | llama.cpp master | UD-IQ4_XS + q4_0 KV | 8K / 128K | 89.9 / 58.5 | 1,190 | tensor split 85.9; 4/40-layer offload drops 77 -> 12 | 24 GB + 64 GB | L1:48GB+·多卡 / L2:UD-IQ·4-bit / L3:llama.cpp·KV量化·专家卸载·张量切分 | [llamaperf](https://llamaperf.com/report/6b8ef608-7fde-4a10-8a79-381994724334) |
| 30 | RTX 4090 24GB + 32GB RAM | LM Studio | UD-IQ4_XS, q8_0 KV, `--n-cpu-moe 6` | 165,888 | 67-84 (median 76) | - | 252K input (incl. image) TTFT 76.8 s; MTP code 74->93 | 24 GB | L1:24GB·NVIDIA / L2:UD-IQ·4-bit / L3:LM Studio·MTP·KV量化·专家卸载 | [llamaperf](https://llamaperf.com/report/c556d1bd-8f4a-486a-b8d0-8a9dac0b9224) |
| 31 | RX 7600 8GB + 60GB RAM | llama.cpp HIP | Q4_K_XL, q8_0 KV, `--n-cpu-moe 99` | 64K | 24-31 | 394 (batch 2048) | 16K/33K/61K/130K recall 4/4; TurboQuant KV costs ~20% | 8 GB | L1:8GB·AMD / L2:Q4_K·4-bit / L3:llama.cpp·KV量化·专家卸载 | [llamaperf](https://llamaperf.com/report/443fac61-2aa9-4480-8975-6ae88be0daa5) |
| 32 | RTX 3090 24 GiB | llama.cpp b13023 CUDA 12.8 | ggml-org Q4_K_M, Q8_0 KV, `--n-cpu-moe 4`, MTP off | 131,072 | 43.627 | 2081.853 | 256 output, TTFT 62994.079 ms | 21533 MiB sampled / 62 GiB RAM | L1:24GB·NVIDIA / L2:Q4_K·4-bit / L3:llama.cpp·MTP·KV量化·专家卸载 | [Community run](community/rtx3090-llamacpp-b13023/README.md) |
| 33 | RTX 3090 24 GiB | llama.cpp b13023 CUDA 12.8 | ggml-org Q4_K_M, Q8_0 KV, `--n-cpu-moe 4`, MTP 1 | 131,072 | 66.846 | 1992.121 | 256 output, TTFT 65830.922 ms, 83.21% draft acceptance | 23767 MiB sampled / 62 GiB RAM | L1:24GB·NVIDIA / L2:Q4_K·4-bit / L3:llama.cpp·MTP·KV量化·专家卸载 | [Community run](community/rtx3090-llamacpp-b13023/README.md) |
| 34 | RTX 3090 24 GiB | llama.cpp b13023 CUDA 12.8 | ggml-org Q4_K_M, Q8_0 KV, `--n-cpu-moe 4`, MTP 2 | 131,072 | 70.068 | 1986.161 | 256 output, TTFT 66027.581 ms, 65.16% draft acceptance | 23769 MiB sampled / 62 GiB RAM | L1:24GB·NVIDIA / L2:Q4_K·4-bit / L3:llama.cpp·MTP·KV量化·专家卸载 | [Community run](community/rtx3090-llamacpp-b13023/README.md) |
| 35 | RTX 3090 24 GiB | llama.cpp b13023 CUDA 12.8 | ggml-org Q4_K_M, Q8_0 KV, `--n-cpu-moe 4`, MTP 3 | 131,072 | 60.058 | 1975.219 | 256 output, TTFT 66395.007 ms, 47.77% draft acceptance | 23769 MiB sampled / 62 GiB RAM | L1:24GB·NVIDIA / L2:Q4_K·4-bit / L3:llama.cpp·MTP·KV量化·专家卸载 | [Community run](community/rtx3090-llamacpp-b13023/README.md) |
| 36 | RTX 4060 Ti 16GB (Ada sm_89) | Basalt 0.5.7 community Ada build | UD-Q4_K_XL v3 (with MTP drafter) | 8K/32K/128K/256K/512K | 65.7 @8K int8; 58.6 @32K k8v4; 52.5 @128K; 46.9 @256K; 42.9 @512K | 3,214 @8K; 2,791 @32K; 2,870 @128K; 2,683 @256K; 2,381.5 @512K | Hybrid MTP at 8K: code 99.6 (depth 2) / json 114.3 (depth 3); 512K SSD session restore 233.89->17.54 s (one run) | peak 13,893 MiB + 32GB DDR5 RAM | L1:16GB·NVIDIA / L2:UD-Q·4-bit / L3:Basalt·MTP·SSD会话 | [Community issue #2](community/rtx4060ti-16gb-basalt/README.md) |
| 37 | RTX 4060 Ti 16GB (Ada sm_89) | Basalt 0.5.7 community Ada build | UD-Q4_K_XL v3, `q4_0` KV | 1,048K (experimental) | 29.3-30.8 | 2,043-2,080 | PASS only with a short verification hint; failed without it; not a 1M reliability claim | same as above | L1:16GB·NVIDIA / L2:UD-Q·4-bit / L3:Basalt·KV量化 | [Community issue #2](community/rtx4060ti-16gb-basalt/README.md) |
| 38 | RTX 4060 Ti 16GB (Ada sm_89) | Basalt 0.5.7 community Ada build | UD-Q4_K_XL v3, teacher-forced BF16 | - | - | - | KLD 0.068-0.082 / top-1 94.75-95.06% (short); 13-21K KLD 0.114-0.167 / top-1 88.54-89.58%; not "retained intelligence %" | - | L1:16GB·NVIDIA / L2:UD-Q·4-bit / L3:Basalt·基线 | [Community issue #2](community/rtx4060ti-16gb-basalt/README.md) |
| 39 | RTX 4080 SUPER 16GB | Seppia v0.6.3 (native Windows) | UD-IQ4_XS + Seal2 + DFlash2; 5,600 MiB host-pinning cap | 8,192 configured; 32–736 input | 127.50 | 949 (short prompts) | Three-run median 100.03 tok/s end to end; TTFT P50 219.6 ms; host memory freed | 32 GB RAM; peak VRAM — | L1:16GB·NVIDIA / L2:UD-IQ·4-bit / L3:seppia·DFlash2·MoE cache | [Community report](community/rtx4080super-seppia/README.md) |
| 40 | RTX 5090 32GB + 64GB RAM | Magnitude v0.3.20 (developer self-test) | NVFP4 (RadixArk ModelOpt) 44GB, experts streamed from SSD | 64K + speculative decoding | **710** (old 241, +195% vs self) | 14,696 | ⚠️ developer self-test, not third-party; v0.3.20 vs its own older version, **not cross-engine**; PCIe 5.0 SSD streaming, do not mix with resident-VRAM rows | 32GB VRAM + 64GB RAM + SSD | L1:32GB·NVIDIA / L2:NVFP4·FP / L3:Magnitude·DFlash2·SSD streaming·speculative | [Official benchmark](community/magnitude-v0320-nvfp4/README.md) |
| 41 | RTX 3090 24GB + 64GB RAM | Magnitude v0.3.20 (developer self-test) | NVFP4 (RadixArk ModelOpt) 44GB, experts streamed from SSD | 64K + speculative decoding | 277 (old 88, +214% vs self) | 4,294 | ⚠️ same caveat; PCIe 4.0 SSD streaming, not third-party, not cross-engine | 24GB VRAM + 64GB RAM + SSD | L1:24GB·NVIDIA / L2:NVFP4·FP / L3:Magnitude·DFlash2·SSD streaming·speculative | [Official benchmark](community/magnitude-v0320-nvfp4/README.md) |
| 42 | DGX Spark 128GB | Magnitude v0.3.20 (developer self-test) | NVFP4 (RadixArk ModelOpt) 44GB, experts streamed from SSD | 64K + speculative decoding | 162 (old 73, +122% vs self) | 3,477 | ⚠️ same caveat; unified memory + internal SSD streaming, not third-party, not cross-engine | 128GB unified + SSD | L1:unified·NVIDIA / L2:NVFP4·FP / L3:Magnitude·DFlash2·SSD streaming·speculative | [Official benchmark](community/magnitude-v0320-nvfp4/README.md) |
| 43 | Mac mini M5 Pro 48GB | Magnitude v0.3.20 (developer self-test) | NVFP4 (RadixArk ModelOpt) 44GB, experts streamed from SSD | 64K + speculative decoding | 99 (old 75, +31% vs self) | 2,176 | ⚠️ same caveat; unified memory + internal SSD streaming, not third-party, not cross-engine | 48GB unified + SSD | L1:unified·Apple / L2:NVFP4·FP / L3:Magnitude·DFlash2·SSD streaming·speculative | [Official benchmark](community/magnitude-v0320-nvfp4/README.md) |
| 44 | Mac mini M4 Pro 48GB | Magnitude v0.3.20 (developer self-test) | NVFP4 (RadixArk ModelOpt) 44GB, experts streamed from SSD | 64K + speculative decoding | 96 (old 62, +55% vs self) | 922 | ⚠️ same caveat; unified memory + internal SSD streaming, not third-party, not cross-engine | 48GB unified + SSD | L1:unified·Apple / L2:NVFP4·FP / L3:Magnitude·DFlash2·SSD streaming·speculative | [Official benchmark](community/magnitude-v0320-nvfp4/README.md) |
| 45 | RTX 3060 12GB + 32GB RAM | Magnitude v0.3.20 (developer self-test) | NVFP4 (RadixArk ModelOpt) 44GB, experts streamed from SSD | 64K + speculative decoding | 77 (old 46, +67% vs self) | 1,788 | ⚠️ same caveat; PCIe 3.0 SSD streaming, not third-party, not cross-engine | 12GB VRAM + 32GB RAM + SSD | L1:12GB·NVIDIA / L2:NVFP4·FP / L3:Magnitude·DFlash2·SSD streaming·speculative | [Official benchmark](community/magnitude-v0320-nvfp4/README.md) |
| 46 | Mac mini M2 Pro 32GB | Magnitude v0.3.16 (developer self-test, older) | NVFP4 (RadixArk ModelOpt) 44GB, experts streamed from SSD | 64K + speculative decoding | 36 | 531 | ⚠️ only v0.3.16 row, do not mix with v0.3.20; unified memory + internal SSD streaming, not third-party | 32GB unified + SSD | L1:unified·Apple / L2:NVFP4·FP / L3:Magnitude·DFlash2·SSD streaming·speculative | [Official benchmark](community/magnitude-v0320-nvfp4/README.md) |
| N1 | RTX 3060 12GB + i5-14600K + 32GB RAM | llama.cpp master | UD-IQ2_XXS（权重 11.9GB，Engram 留 SSD） | 262K 无衰减 / 500K 可用 / 1M 可启动但变慢 | 37 → 60（MoE缓存）→ ~71（KV q8_0/q4_0 + MTP n=1） | — | 个人 54 题测试集表现优于此前所有本地模型；agent 任务可用 | 12GB 显存 + 32GB RAM | L1:12GB·NVIDIA / L2:UD-IQ·2-bit / L3:llama.cpp·MTP·MoE缓存·KV量化 | [Jeena 个人博客（2026-12-05）](https://jeena.net/qwen4-35b-a3b) |
| N2 | RTX 3060 12GB + Ryzen 7 3700X + 96GB DDR4 | llama.cpp b12973 CUDA 12.4 | UD-Q4_K_M + MTP Q8_0（下载 37.19GB，跳过 21.76GB Engram） | 128K（120K 长文 needle 6/6 全中） | 16.04（默认）→ 28.08（Q8 KV）→ 40.49（n-max2 + b1024 + cache5120）；32K 41.70；256K 21.21 | 447.9 @120K 长文；12/16GB 卡显存 34–35（无缓存） | 120K needle 6/6；冷启动读盘 87s；系统内存峰值 25–38GB | 12,066 MiB 峰值 + 25–38GB 系统内存（建议 48GB+） | L1:12GB·NVIDIA / L2:UD-Q·4-bit / L3:llama.cpp·MTP·MoE缓存·KV量化 | [玩客笔记（2026-12-04）](https://blog.757688.xyz/qwen4-35b-a3b-local-test-rtx-3060-12gb-40-tps-guide) |
| N3 | Tesla V100-SXM2-16GB（HBM2 900GB/s）+ Ryzen 7 3700X + 96GB DDR4 | llama.cpp b12973 CUDA 12.4 | UD-Q4_K_M + MTP Q8_0 | 128K / 256K | 128K 69.47（cache 7424MiB）；256K 55.20（cache 4608MiB） | 97.01 短提示（128K）；59.42（256K） | MTP 接受率 52–54%；1024 生成预算全用于思考；满长文检索 not_run | 15,531 / 15,901 MiB 峰值 + 30.3 / 29.9GB 系统内存 | L1:16GB·NVIDIA / L2:UD-Q·4-bit / L3:llama.cpp·MTP·MoE缓存·KV量化 | [玩客笔记（2026-12-04）](https://blog.757688.xyz/qwen4-35b-a3b-local-test-rtx-3060-12gb-40-tps-guide) |
| N4 | RTX 5060 Ti 16GB + 128GB RAM（驱动 621.47） | llama.cpp b12977 CUDA 13.5 | ggml-org Q4_K_M（36GB），f16 KV，--n-cpu-moe 26 | 128K（needle 9/9） | 43 基线 → 48–51（MTP n=1，+26%）；草稿 n=3 掉到 31–34（接受率仅 37%） | 523 @6K；696 @23K；128K 取针总耗时 219–221s（约 582 tok/s） | 工具 JSON 格式 10/10；思考 token 273 vs 前代 2292（-88%）；繁中有简体泄漏 | 15,500 MiB 显存 + 18–26GB 系统内存工作集 | L1:16GB·NVIDIA / L2:Q4_K·4-bit / L3:llama.cpp·MTP·PLE卸载·专家卸载 | [CyberQ（2026-12-04）](https://cyberq.tw/2026/12/04/qwen4-35b-a3b-real-world-test-16gb) |
| N5 | Mac mini M4 16GB 统一内存（macOS 27.0.1, Metal 4） | llama.cpp v1.1.1（编译安装，brew 仅 1.1.0） | UD-IQ2_XXS（23.4GB，Engram 表留 SSD mmap） | 16K（15326 tokens 成功）；超限静默截断 | 29–31（中位 31.0）；长上下文 30.5 | 309–346 @0.7K–6K；297.7 @15K | 20 次请求 0 错误；质量 10 项全过；峰值 swap 6.2GB，内存可用仅 7% | 峰值 wired 12.8GB + swap 6.2GB | L1:统一内存·Apple / L2:UD-IQ·2-bit / L3:llama.cpp·PLE卸载·KV量化 | [天海沙（2026-12-05）](https://www.cnblogs.com/zhaolongisme/p/23881942) |
| N6 | MacBook Pro M5 Max 128GB（Metal，40GB 内存上限） | Splash 1.7.6 + DFlash2 草稿 | Heretic Q6_K（51GB，无审查衍生权重） | 50 万（SSD 会话持久化；128K 另测） | 193–213（Splash bf16 缓存）；llama.cpp + MTP 95–116 | 短题 ~4,500；8.5 万 token ~3,900 | 4 道写码题 3 合格 1 基本可用；llama.cpp 同分但内存从 34.9 涨到 49.1GB；SSD 读回 1.1s vs 重算 21.8s | 锁 40GB（实测 33–36GB） | ⚠️衍生 · L1:统一内存·Apple / L2:其他·6-bit / L3:Splash·DFlash2·PLE卸载·SSD会话 | [人生攻略研究所（2026-12-04）](https://lifecheatslab.com/qwen4-35b-uncensored-mac-local-test) |
| N7 | V100 32GB（Xeon W-2155, DDR4-2666） | llama.cpp | UD-Q4_K_XL（固定占 3.4GB，专家留 RAM，缓存 0/4/8/12/16/24GB） | 12K（8K prompt 读 347–2134 tok/s） | 无缓存 34 → 4GB 41 → 8GB 52 → 16GB 64 → 24GB 65；全放显存 75；+草稿头 98–113 | 8K prompt 等待 24s→4s（347–2134 tok/s） | 显存换速度的完整曲线；系统 RAM 32GB（专家 20.4GB + 查找表 10.7GB） | 3.4GB（无缓存）→ 23.9GB（全放 + 草稿） | L1:32GB·NVIDIA / L2:UD-Q·4-bit / L3:llama.cpp·MTP·MoE缓存·KV量化 | [Reddit r/LocalLLaMA（2026-12-04）](https://www.reddit.com/r/LocalLLaMA/comments/1ycnndz/qwen435ba3b_4bit_needs_only_34_gb_of_vram_34_toks/) |
| N8 | RTX 4090 24GB（单卡） | llama.cpp | DP-20GB-RTX4090-PLE-CPU（敏感感知混合精度，衍生权重） | 16K | Q4_K_M CUDA smoke test 191.0（提示 159.7） | — | WikiText-2 PPL 6.4624 / OOD PPL 2.2102 / KL 0.017159；20.49GiB 显存 + 10.7GiB RAM 查表，优于 28.4GiB IQ4_XS | 20.49 GiB + 10.7 GiB RAM（查表） | ⚠️衍生 · L1:24GB·NVIDIA / L2:混合·混合 / L3:llama.cpp·PLE卸载·专家卸载 | [master-is-six HF（2026-12-04）](https://huggingface.co/master-is-six/Qwen4-35B-A3B-Uncensored-GGUF) |
| N9 | AMD Ryzen AI Max+ 395 128GB 共享内存 | llama.cpp | UD-Q4_K_M | 1M | 42.56 平均 / 峰值 ~49；TTFT 0.2–0.3s | — | 1M 上下文下可读；单条视频转述，未独立复核 | 128GB 共享内存（64+64） | L1:统一内存·AMD / L2:UD-Q·4-bit / L3:llama.cpp·KV量化 | [AIPick 转述视频（2026-12-04）](https://aipick.news/items/iu5ghbnaizv4ld6mroteqvacj) |
| 47 | RTX 5090 Laptop 24GB | Strata 0.2.29 + q4-lite 0.1.77 | same-dir Unsloth UD-IQ4_XS + MTP sidecar | 32K | 84–265 (code/reasoning high 265.0; off 258.7) | 4,960–5,926 @2K–30K | same-machine four-engine cross-check, best choice when keeping current weights; short-warm 214.4 (only 23–31 output tokens, noisy) | 22,024 MiB peak; raw GGUF dir, no conversion | L1:24GB·NVIDIA / L2:UD-IQ·4-bit / L3:Strata·MTP | [Author's own run](https://github.com/lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB/blob/main/docs/engine-benchmarks.md) |
| 48 | RTX 5090 Laptop 24GB | Basalt 0.7.2 | calibrated NVFP4 + int8 dense + DFlash2 | 32K / 1M | 163–344 (code/reasoning off 344.0; 4-slot aggregate 325.7; 8-slot spec6 aggregate 829.5) | 8,549–15,736 @2K–30K | 417 conversations: KLD 0.0711 / Top-1 93.67% / code 97.62% / reasoning 97.79% / chat 91.36%; 1M-token request passes (TTFT 117.6s / decode 113.9) | 22,214 MiB peak; 19.1GB GPU + 10.7GB PLE in RAM | L1:24GB·NVIDIA / L2:NVFP4·FP / L3:Basalt·DFlash2 | [Author's own run](https://github.com/lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB/blob/main/docs/basalt-matrix.md) |
| 49 | RTX 5090 Laptop 24GB | Magnitude 0.3.23 | NVFP4 (NVFP4 experts + Q8_0 core) + DFlash2 | 32K | 58–137 (code/reasoning high 137.0; 4-slot aggregate 90.8) | 1,331–3,566 @2K–30K | ⚠️ official ~192 tok/s estimate not reproduced locally; GSM8K 98.5% / AIME 2025 88.33% (RadixArk upstream); not recommended here | 22,290 MiB peak; 22.1GB shard1 + 21.8GB shard2 | L1:24GB·NVIDIA / L2:NVFP4·FP / L3:Magnitude·DFlash2 | [Author's own run](https://github.com/lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB/blob/main/docs/engine-benchmarks.md) |
| 50 | AMD Ryzen AI Max+ 395 (Strix Halo) 128GB shared | HIP EP v0.5.4 (ONNX Runtime / FastFlow) | amd INT4 (`amd/Qwen4-35B-A3B-fp16-ve-fp16-int4-rtn-gs32`, 19GB n-gram table on disk) | 16K (32K TTFT separate) | 63.8 plain / 95.9 MTP / **109.5 DFlash2** (thinking off 101.27) | 32K TTFT 14.54s; 16K TTFT 7.13s (9.2s with image) | Day-0 support; drafter RadixArk/Qwen4-35B-A3B-Dflash2; GPU peak 21–24GB + CPU ~1.2GB | GPU 21–24GB + CPU ~1.2GB | L1:统一内存·AMD / L2:INT4·4-bit / L3:HIP EP·DFlash2·MTP | [AMD official Day-0 article (2026-12-09)](https://www.amd.com/en/developer/resources/technical-articles/2026/day-0-qwen4-35b-a3b-on-amd-ryzen-ai-max.html) |
| 51 | AMD Ryzen AI Max+ PRO 495 (Gorgon Halo) 192GB | HIP EP v0.5.4 | same amd INT4 pack | 16K | 62.6 @16K | TTFT 0.82s @2K / 6.29s @16K | fills the previous "no public single-stream number for PRO 495" gap; same pack and engine as 395 | 192GB shared memory | L1:统一内存·AMD / L2:INT4·4-bit / L3:HIP EP·基线 | [AMD official Day-0 article (2026-12-09)](https://www.amd.com/en/developer/resources/technical-articles/2026/day-0-qwen4-35b-a3b-on-amd-ryzen-ai-max.html) |
| 52 | 2× RTX 5060 Ti 16GB (32GB total VRAM) | llama.cpp / vLLM / Strata | llama.cpp tensor split + MTP1; vLLM NVFP4 / Strata for comparison | 233K–524K (Strata) | llama.cpp 123/135; vLLM NVFP4 103/147; Strata 107/153 (prose/JSON) | 233K prompt: Strata 38s / vLLM 49s; 524K window, 421K prompt 78s | vLLM day-0 recipe does not fit 2×16GB (fixed KV size + prefill shrunk to 512); agent tasks level with best earlier profiles | 2× 16GB | L1:48GB+·多卡 / L2:NVFP4·FP / L3:llama.cpp·vLLM·Strata·MTP·张量切分 | [gshell.dev author self-test (2026-12-05)](https://gshell.dev/blog/qwen4-35b-rtx-5060-ti/) |
| 53 | RTX Spark N1X (Windows on Arm, 64GB) | Emerald v0.4.0 | Emerald dedicated build (CUDA 13 / sm_121) | 262K | solo code 208–213 / prose 98–109; 4-slot code aggregate 369–386; mixed 185–193 | ~7,100 @70K (9.9s); ~6,500 @193K (29–30s); cached follow-ups start in 0.17s | 47–50W GPU / 0.13 J/tok; multi-agent stress 201 tok/s with zero expert eviction; Qwen3.8-27B solo 89–90 on same engine | 64GB unified memory, 100% Blackwell GPU | L1:统一内存·NVIDIA / L2:其他·混合 / L3:Emerald·2-bit screened verify | [NVIDIA developer forums release post (2026-12-05)](https://forums.developer.nvidia.com/t/391223) |
| 54 | RTX 4090 24GB (single) | Strata (qwen4-opt branch) | ⚠️ derivative: Kvark-Sparkle-2.0 reasoning-compression tune + IQ4_XS graft | 128K | 380.0 single stream (thinking off, 512 output); TTFT ~4.8s @10K | — | ⚠️ derivative tune: median thinking tokens -47%, slightly lower AIME accuracy; Reddit user report via llamaperf | 24GB; int8 KV | ⚠️衍生 · L1:24GB·NVIDIA / L2:其他·4-bit / L3:Strata·MTP | [llamaperf user report (2026-12-06)](https://llamaperf.com/report/b89df61f-6e41-46b0-98f7-262d41b67132) |
| 55 | AMD Radeon AI PRO R9700 32GB ×2 | Radiance (official image, TP2) | IQ8R (8-bit, ships DFlash2 draft pack) + int8 KV | 512 prompt / 128 gen (leaderboard) | 187.4 single / 945 @32 slots (leaderboard); real tasks spec off 184.6 / on 346.5 | — | speed only, no quality; spec-on group kept off the leaderboard (repeated prompts overstate acceptance); code/SQL single 449–485 | TP2 dual cards | L1:32GB·AMD / L2:其他·8-bit / L3:Radiance·DFlash2 | [radeon-arena leaderboard method (2026-12-11)](https://radeon-arena.com/zh/blog/model-qwen4-35b-a3b) |
| 56 | AMD Radeon AI PRO R9700 32GB ×1 | llama.cpp (post-Qwen4 support, commit 59b7165) | UD-Q4_K_M (n-gram table in host RAM, 22.0 GiB weights on GPU) | 512 prompt / 128 gen (leaderboard) | 57.0 single / 209 @32 slots (leaderboard); MTP on 94.8 (real tasks) but 32-slot drops to 246 | — | speed only, no quality; llama.cpp speculation only helps single user, slower at high concurrency; Q8_0 4-card 50.8 / 176 | single card 22.0 GiB + host-RAM lookup | L1:32GB·AMD / L2:UD-Q·4-bit / L3:llama.cpp·MTP·PLE卸载 | [radeon-arena leaderboard method (2026-12-11)](https://radeon-arena.com/zh/blog/model-qwen4-35b-a3b) |
| 57 | AMD Radeon AI PRO R9700 32GB ×2 | SGLang RDNA4 community build (TP2) | official FP8 weights | 512 prompt / 128 gen (leaderboard) | 64.0 single / 365 @32 slots | — | speed only, no quality; different machine and weights vs Radiance / llama.cpp — rough comparison only; MTP on 91.2 but 32-slot drops to 371 | TP2 dual cards | L1:32GB·AMD / L2:FP8·FP / L3:SGLang·MTP | [radeon-arena leaderboard method (2026-12-11)](https://radeon-arena.com/zh/blog/model-qwen4-35b-a3b) |
| 58 | AMD Radeon PRO W7900 48GB ×1 | Radiance single card | IQ4R-V4 (4-bit, n-gram table on disk) | 512 prompt / 128 gen (leaderboard) | 98.6 single / 520 @32 slots (leaderboard); DFlash2 on 192.7 (real tasks, draft 3, 55% acceptance) | — | speed only, no quality; DFlash2 needs bf16 KV and caps concurrency 32→16; llama.cpp UD-Q4_K_M 53.8 / 211 for contrast | single card (n-gram table on SSD) | L1:48GB+·AMD / L2:其他·4-bit / L3:Radiance·DFlash2·PLE卸载 | [radeon-arena leaderboard method (2026-12-11)](https://radeon-arena.com/zh/blog/model-qwen4-35b-a3b) |
| 59 | AMD Strix Halo (Ryzen AI Max+ 395-class iGPU) | Radiance (needs RADIANCE_HC_WRITE_READ=0) | IQ4R-V4 (4-bit) | 512 prompt / 128 gen (leaderboard) | 45.5 single / 218 @32 slots (leaderboard); llama.cpp UD-Q4_K_M 35.2 / 129 for contrast | — | speed only, no quality; DFlash2 loads with defaults but only 33% acceptance, slower at 16 slots | 128GB shared memory | L1:统一内存·AMD / L2:其他·4-bit / L3:Radiance·DFlash2 | [radeon-arena leaderboard method (2026-12-11)](https://radeon-arena.com/zh/blog/model-qwen4-35b-a3b) |
| 60 | NVIDIA DGX Spark (GB10, 128GB unified) | llama.cpp v1.1.1 (CUDA 121a build, 16 slots) | Q4_K_M + MTP Q8_0 draft (ggml-org) | 262144 config | 64.4 single (MTP) / 54.6 (no MTP); @16 slots aggregate 199.4 / 218.2 | — | 12 prompts × 2 runs, temp 0, 512 output; GPU median 2.46GHz / 40W / 76°C; slower than Qwen3.6 on the same box (FP8 moves more bytes + n-gram lookup) | ~50 GiB (16 slots) | L1:统一内存·NVIDIA / L2:Q4_K·4-bit / L3:llama.cpp·MTP | [GPUwerk first-hand test (2026-12-06)](https://gpuwerk.com/blog/qwen4-35b-a3b-dgx-spark) |
| 61 | NVIDIA DGX Spark (GB10, 128GB unified) | vLLM qwen4 image (GB10 recipe) | official FP8 weights + FP8 KV (NVFP4 KV unsupported on GB10, SM121 lacks kernels) | 32768 config | 38.2 single (MTP) / 31.0 (no MTP); @32 slots aggregate 261.8 / 207.2 | — | 12 prompts × 2 runs, temp 0, 512 output; MTP accepts 2.2–2.5 tok/step, +23% single / +26% at 32 slots; thinking off unmeasurable | ~99 GiB / 122 GiB (incl. 32 GiB host-pinned n-gram table) | L1:统一内存·NVIDIA / L2:FP8·FP / L3:vLLM·MTP·KV量化 | [GPUwerk first-hand test (2026-12-06)](https://gpuwerk.com/blog/qwen4-35b-a3b-dgx-spark) |
| 62 | RTX 5090 32GB + Ryzen 9 9950X | tuned llama.cpp (CCD pin + L2 GDN residency + QSA indexer bypass #33873) | UD-Q4_K_XL + q8_0 KV | full 256K context | stock 204.3 → tuned 275.1 (+34.6%, 64/64 exact); adaptive spec 809.8 (reasoning) / 1007.9 (code edits) | 5,380 → 10,853 (pp512, 2.02×) | 64/64 greedy parity hard gate; 256K no-swap 27.87 GiB; 128K TTFT 15.4s → 92.9ms (166×); DFloat11 kernel-only beats GDDR7 peak | 27.87 GiB (256K, q8_0 KV) | L1:32GB·NVIDIA / L2:UD-Q·4-bit / L3:llama.cpp·MTP·KV量化 | [HF blog Abdelkareem (2026-12-06)](https://huggingface.co/blog/Abdelkareem/qwen4-35b-a3b-at-the-silicon-limit-32-gb-rtx-5090) |
| 63 | RTX 5090 32GB (AutoDL cloud, CUDA 12.8) | self-built llama.cpp (sm_120) | Unsloth UD-Q4_K_M (23.7G weights + 11.5G engram table, -ot to CPU) | 8K / 250K | 8K three tasks 196.7–202.0; 250K deep context 150.3 (≈75% of 8K); MTP n=2: technical 238.6 (+19%) / prose 229.6 / short casual 188.3 (−7%) | 146–3,951 @8K; 250K cold fill 7,514 (33.5s) | KV ≈20KB/token; VRAM peak 22,894 MiB @8K / 29,950 MiB @250K; MTP negative on short casual text | 22.9 GiB @8K; 29.9 GiB @250K | L1:32GB·NVIDIA / L2:UD-Q·4-bit / L3:llama.cpp·MTP·PLE卸载 | [dev.to engine7 first-hand test (2026-12-11)](https://dev.to/engine7/35b-into-a-32g-card-qwen4-35b-a3b-local-deployment-on-rtx-5090-197-tokenss-3enn) |
| 64 | RTX 5090 32GB (desktop, 575W stock) | basalt engine (sm_120 patch, CUDA 13.0.88) | NVFP4 (basalt sm_120 5-file patch) | 8K / 32K / 131K | 512.9 single; 8-slot aggregate 1,258.5 (⚠ aggregate — do not mix with single stream) | 20,980 @8K / 21,530 @32K / 19,730 @131K | patch vs baseline: c=1 +8.4% / c=8 +17.6%; 4,352/4,352 bit-exact greedy parity | 22.9 GiB peak | L1:32GB·NVIDIA / L2:NVFP4·FP / L3:Basalt·基线 | [llamaperf user report (2026-12-05)](https://llamaperf.com/report/96ee3073-a503-4fd9-8f80-17b9a651ee35) |
| 65 | Apple M3 Ultra 96GB (Mac Studio, 60-core GPU) | Inco Splash | Q6_K GGUF + DFlash2 | short ctx / 262K–943K | 199.0 short ctx; long ctx 185.8 @262K / 150.6 @524K / 159.5 @786K / 117.5 @943K | — | 5/5 retrieval accuracy (held at 262K–943K); Ollama NVFP4 reference 83–95 tok/s | 96GB unified memory | L1:统一内存·Apple / L2:Q6_K·6-bit / L3:Splash·MTP | [llamaperf user report (2026-12-12)](https://llamaperf.com/report/cb50fc7d-0793-4921-8a98-59d7df2a0738) |
| 66 | 2× NVIDIA RTX Pro 4000 Blackwell SFF (24GB, 70W) | Basalt | NVFP4 4-bit (dual) | long ctx / tool use | 185.0 average (single 70W card); single-call peak 387 | — | error rate 0.75–2.0 / 10 answers (15-set comparison); Strata 84 / llama.cpp 71 on same hardware | 2× 24GB (70W/card) | L1:24GB·NVIDIA / L2:NVFP4·FP / L3:Basalt·基线 | [llamaperf user report (2026-12-12)](https://llamaperf.com/report/ad9c1ac8-bbc8-4438-8540-15817789eb0c) |
| 67 | AMD RX 9070 XT 16GB (RDNA4, Ryzen 7 7800X3D + 96GB DDR5) | Radiance 2.9.0 [EXP] | gostar77 IQ5R-DF2 (5-bit + BF16 PLE, 63.3 GiB) | HumanEval+ 164 tasks / AIME / concurrency | 373.7 HumanEval+ avg / 553.6 peak; 16-slot aggregate 944.2 (318.2W, 0 err) | 9,545 @4K | AIME 2025 93.33% (28/30 @268.5 tok/s); rating 5/5 | 16GB VRAM + 96GB system memory | L1:16GB·AMD / L2:其他·5-bit / L3:Radiance·DFlash2·MTP | [llamaperf user report (2026-12-12)](https://llamaperf.com/report/d772e82c-bb71-47a5-a62d-8c8c168fe34e) |
| 68 | RTX 4070 Laptop 8GB + 16GB RAM | Atomic Engine (PolyStrata fork) | AD-IQ2_XS (official bench uses AD-IQ3_S 31GB) | 2K / 32K | 62.8 @2K / 58.5 @32K (IQ2_XS); Q4_K_M-Compact 31.4/27.1 | — | official bench thinking off/temp 0/512 out; 2.6–3.1× vs llama.cpp on 8GB/12GB cards; TTFT 2.54s @2K | 8GB VRAM + 16GB RAM | L1:8GB·NVIDIA / L2:其他·2-bit / L3:Atomic Engine·MTP | [Atomic Chat README official bench](https://github.com/atomicbot-ai/atomic-chat) |
| 69 | RTX 5090 Laptop 24GB + 32GB RAM | Atomic Engine (PolyStrata fork) | AD-IQ2_XS / IQ3_S / Q4_K_M-Compact | 2K / 32K | IQ2_XS 158.6 @2K / 154.6 @32K; Q4_K_M-Compact 142.8/121.5 | — | official bench; ~2× vs llama.cpp on 24GB/32GB cards; TTFT 1.72s @2K (IQ2_XS) | 24GB VRAM + 32GB RAM | L1:24GB·NVIDIA / L2:其他·2-bit / L3:Atomic Engine·MTP | [Atomic Chat README official bench](https://github.com/atomicbot-ai/atomic-chat) |
| 70 | RTX 3070 Ti 8GB + 32GB RAM | Atomic Engine r3 (strata-poly 0.1.66) | Q4_K_M (same UD-Q4_K_M file, engine swap) | 32K, temp 0, 512 gen | Atomic 70.4 (HTTP) / 79.85–82 (direct) vs Strata plain 51.22; 1.4× | ≈1,000 @26.8K long doc | MTP acceptance ~98%; single-request serial; official 74.2 uses lower quant, not comparable | 6.6–7.1GB VRAM | L1:8GB·NVIDIA / L2:UD-Q·4-bit / L3:Atomic Engine·MTP | [dev.to 8gblab test (2026-12-08)](https://dev.to/8gblab/qwen4-35b-a3b-hits-704-toks-on-8gb-vram-swapping-the-engine-not-the-quantization-gave-a-14x-40ce) |
| 81 | RTX 5090 32GB (sm_120a, CUDA 13.4) | qwengine (satellitedown C++20/CUDA) | NVFP4 (experts 16.88 GiB resident + FP8 dense; PLE mmap to RAM) | 256K, coding-turn1 greedy | no-spec 395.8 → MTP 765.8 → DFlash2 1,144.6 (accept 4.57); pp32768+tg256 1,448.7 | — | ⚠ code-task peak, prose drops to ~410; cold start 4.1–4.3s; Blackwell + Linux only | 23.85 GiB (DFlash2 @256K) | L1:32GB·NVIDIA / L2:NVFP4·FP / L3:qwengine·DFlash2·MTP | [qwengine README official bench](https://github.com/satellitedown/qwengine) |
| 82 | RTX 4090 24GB (PCIE x4, 48GB RAM, WSL) | NInfer-all 2026-12-06.2 | UD-IQ4_XS + IQ4_NL Engram + DFlash2 Q8_0 | 128K prod / 256K exp | short 378.3 / 32K 363.6 / 128K 362.7; Strata 309.4 / fixed MTP 322.7 same box | short 6,262; cold 128K TTFT 13.84s (cache hit 268ms) | 35-min sustained load zero crash (1,054 fixtures / 5,898 tool calls / 0 OOM) | 22,934 MiB peak | L1:24GB·NVIDIA / L2:UD-Q·4-bit / L3:NInfer-all·DFlash2·MTP | [ai-pulse-lab first-hand (2026-12-07)](https://ai-pulse-lab.com/articles/2026-12-07/running-qwen435ba3b-udiq4-xs-on-a-single-rtx-4090) |
| 83 | RTX 3090 24GB (sm_86, single) | tqLLM 3.0.0 (YTan2000) | UD-IQ4_XS + MTP1207 d6 (GGUF built-in MTP) | 262144 native ctx | peak 514.1 (DFlash2 Q8) / median 445.9; 2K 173.2 / 16K 202.7 / 261K 165.8–172.5 | 5,589 tok/s @128K | 100% --exact parity; 2.36× vs 2.0.0 (2K wall) / 1.54× (10-turn agent) | 24GB single | L1:24GB·NVIDIA / L2:UD-Q·4-bit / L3:tqLLM·MTP | [tqLLM performance page](https://tqllm.com/performance.html) |
| 84 | Tesla V100 16GB (sm_70, single) | tqLLM 3.0.0 (YTan2000) | TQ_XS (FNT-512, 25.32 GiB) + MTP d5 | 8K / 128K | 157.7 @8K / 127.8 @128K; peak 237.1 | 3,303 tok/s @128K (31.97s) | 2.97× vs 2.0.0 (128K decode 2.10×); 100% --exact parity | 16GB single | L1:16GB·NVIDIA / L2:其他·4-bit / L3:tqLLM·MTP | [tqLLM performance page](https://tqllm.com/performance.html) |
| 85 | RTX 5060 Ti 16GB (sm_120, 31 GiB RAM) | tqLLM 3.0.0 (YTan2000) | TQT (4.125 bpw, 29.21 GiB) + MTP | 2K / 7K / 27K / 80.3K | 79.7–84.9 @2K / 71.3–74.4 @7K / 40.8–43.0 @27K; peak 239.8 | 3,624 tok/s @80K (22.16s) | 1.40× vs 2.0.0 (7K decode); 16GB DFlash2 multi-turn 0 Xid/OOM | 16GB VRAM + 31 GiB RAM | L1:16GB·NVIDIA / L2:其他·4-bit / L3:tqLLM·MTP | [tqLLM performance page](https://tqllm.com/performance.html) |
| 86 | Mac Studio M5 Ultra (96GB unified) | DankAttn (Dankpaws Metal 4) | 4-bit (PLE table streamed from SSD) | edit tasks 32K–927 tok | Burst edit peak 914.1 (YAML) / 908.0 (32K MD) / 879.5 (runbook); 1.90–3.08× vs DFlash2-only | — | ⚠ only speeds up editing existing text (bit-exact); from-scratch ~170–350; M5 Ultra spec decode official 237.8 | PLE 11.9GB SSD stream, 128MB RAM cache | L1:统一内存·Apple / L2:其他·4-bit / L3:DankAttn·DFlash2 | [DankAttn author test (2026-12-07)](https://github.com/Dankpaws/DankAttn) |
| 87 | M5 MacBook Pro 32GB unified (Apple10 GPU) | DankAttn (Dankpaws Metal 4, MTP on) | 4-bit (PLE SSD stream, 128MB cache) | regular chat | 42.7–91.3 tok/s (MTP on); M5 Ultra single 186.8 | — | ⚠ garbled output on M4 (GPU lacks neural accelerator); Apple10 (M5) only | 32GB unified | L1:统一内存·Apple / L2:其他·4-bit / L3:DankAttn·MTP | [@bebuu_ai test (X, 2026-12-04)](https://x.com/bebuu_ai/status/2128789544317460672) |
| 88 | RTX 5090 32GB (qwengine concurrency/long prefill) | qwengine (satellitedown, CUDA Graph) | NVFP4 + DFlash2 (block 8, sliding-window KV ring 2048) | 256K, --kv k8v8 | pp4096+tg256 1,274.4 / pp32768+tg256 1,448.7 (⚠ long-prefill peak, don't mix with single-stream) | — | cold load ~4.0s (direct safetensors); Blackwell + Linux + driver ≥580 only | 21.19–21.45 GiB @8K–33K | L1:32GB·NVIDIA / L2:NVFP4·FP / L3:qwengine·DFlash2 | [qwengine README official bench](https://github.com/satellitedown/qwengine) |
| 89 | RTX 3060 12GB + 16GB DDR4 | invram-run (Gauss8D quant + MTP+SAM) | Gauss8D 2.13-bit experts (10.25GB GPU + embeddings/Engram in RAM) | 1M token (128K VRAM peak 11.55GB) | 86.5 avg (32–136); plain ~73; MTP+SAM: config 121 / math 106 / JSON 90 / prose 77 / code 71 | — | ⚠ 2.13-bit extreme quant: KLD 0.57; HumanEval 86% etc. are 5090 quality refs; author recommends standard quants for 16–24GB cards | 11.55GB VRAM + 12.84GiB RAM | L1:12GB·NVIDIA / L2:其他·2-bit / L3:invram-run·MTP·SSD流式 | [llamaperf user report (2026-12-13)](https://llamaperf.com/report/93da2d0b-0f54-4929-889d-2d3a35fb0ea8) |
| 90 | AMD Strix Halo 128GB (unified) | llama.cpp b13084 (Vulkan, 4 slots) | Q8_0 (~52GB); ref Q4_K_M ~36GB | 131072, 4 parallel slots | Q8_0 42.0; Q4_K_M 46 @8K; same box Flash-Next 25 / Qwen3.8-27B 12 | — | same-box ref: Flash-Next TED 0.943 best but half speed, fills the box; thinking doubles wall time, no accuracy gain | Q8_0 ~52GB / Q4_K_M ~36GB | L1:统一内存·AMD / L2:Q8_K·8-bit / L3:llama.cpp·基线 | [llamaperf user report (2026-12-13)](https://llamaperf.com/report/f49ab031-3b9e-4798-8dc3-8503a82188d4) |
| 91 | RTX 3080 10GB + i7-14700K + 64GB RAM (Windows) | Strata (MTP on) | Heretic v3 UD-Q4_K_XL (⚠ derivative quant); partial weights in system RAM | short 393 / ~3,054 / 16,549 token | 134.4 median; short 103.2–109.3 write / 781.7–852.8 read; 16,549 prompt 3,262 read | 781.7–3,262 | ⚠ derivative quant (Heretic v3); fresh random id per prompt excludes cache; 10GB can't hold it, needs system RAM | 10GB VRAM + 64GB RAM offload | L1:10GB·NVIDIA / L2:UD-Q·4-bit / L3:Strata·MTP·专家卸载 | [llamaperf user report (2026-12-13)](https://llamaperf.com/report/db3beee3-4e1c-4c24-b956-1e4c2101740a) |
| 92 | Mac M5 Max 128GB (High Power Mode) | oMLX 0.8.5 + Splash 1.8.0 | UD-Q8_K_XL (GGUF) | single request / multi-subagent parallel | single ~150; multi-subagent 70–80 per agent / ~300 total (⚠ aggregate, don't mix with single-stream) | — | author: fastest local on bare single requests; with harness only reaches Qwen3.8 Medium, doesn't beat XHigh | 128GB unified | L1:统一内存·Apple / L2:UD-Q·8-bit / L3:oMLX·Splash·基线 | [llamaperf user report (2026-12-13)](https://llamaperf.com/report/8e0be482-aa15-40c6-be89-97c0dc9ae472) |
| 93 | Apple M1 Pro 16GB (14-core GPU, macOS 27.2.1, stock wired cap) | llama.cpp `mac-16gb-v2` (Metal PR `#34806` + `#33695` + `#34202` + `#34165`) | 16GB-EnCode dynamic 2-bit (`Unbound v1.4`, ⚠ derivative quant, 256/256 experts) + custom `EnCode` DFlash2 Q4_0, `q4_0` KV, `-ncmoe 2` | 131,072 slot (tested 1K–32K cold cache) | 35.1 @1K (python 36.7, plain 28.2); 30.1 @4K (python 35.4, plain 27.3); 27.5 @16K; 28.3 @32K; high-think math peak 40.5 | 249.1 @1K / 236.3 @4K / 220.6 @16K / 221.4 @32K | ⚠ derivative uncensored quant; 3/3 quality gate pass; HumanEval 90.9%, Tool-Eval Hard 86.7%, MMLU-300 74.0%, GPQA 72.2%; DFlash2 accept 62–76% | 12.99–13.08 GB system wired (10.26 GiB model + SSD PLE) | ⚠️衍生 · L1:统一内存·Apple / L2:其他·2-bit / L3:llama.cpp·DFlash2·PLE卸载·KV量化·专家卸载 | [Community run (@what-name)](community/m1pro-16gb-llamacpp-encode-dflash2/README.md) |
| 94 | 2× RTX 5060 Ti 16GB (PCIe TP2 + P2P-patched driver, 180W/card) | Basalt (DFlash2 spec 8) | NVFP4 + int8 KV (--ple-io ram) | 262144, --max-running 1 | 315.5 chat / 712.0 structured (93.8% accept, draft 6.83) / 253.7 prose; 262K serving ~300 tok/s | 10,993 @16384 | ⚠ tensor column is a single smoke pass, ABBA medians pending; P2P-patched driver, not stock | 2× 16GB | L1:32GB·NVIDIA / L2:NVFP4·FP / L3:Basalt·DFlash2·张量切分 | [llamaperf user report (2026-12-15)](https://llamaperf.com/report/d60f996c-226c-4d52-9484-1c6bc624e1bf) |
| 95 | AMD Instinct MI50 32GB (single) | Strata 0.1.74 custom V4.0 (MTP on) | Q6_K_XL + INT8 KV | 524288 cfg (582 in / 256 out) | 89.96 tok/s (median of 5, concurrency 1); TTFT 1264.50ms | 460.27 tok/s | old GFX906 card; same-box refs Ornith1.5 108.9 / Qwen3.8-27B Q8 22.8 | 32GB VRAM | L1:32GB·AMD / L2:Q6_K·6-bit / L3:Strata·MTP | [llamaperf user report (2026-12-15)](https://llamaperf.com/report/2aa35fc2-20ab-40d0-b985-a03483faaaf7) |
| 96 | RTX 3060 12GB + 32GB DDR4 | Basalt (MTP 4 draft) | UD-Q4_K_XL (⚠ abliterated uncensored fine-tune) | 512000 | 75.0 tok/s gen | 2,000 tok/s | ⚠ derivative weights; user-recommended config, no detailed method/quality eval | 12GB VRAM + 32GB RAM | ⚠衍生 · L1:12GB·NVIDIA / L2:UD-Q·4-bit / L3:Basalt·MTP | [llamaperf user report (2026-12-16)](https://llamaperf.com/report/4b1396af-d58c-4f9c-a5d4-561527b44e1a) |
| 97 | RTX 5090 32GB (28.3GiB weights + 5.5GiB RAM) | basalt (custom DFlash2) | MXFP8 (⚠ Apex: BF16 MoE post-training fine-tuned derivative) | 262144 max | peak 776.9; coding 650; @2 slots 730 | — | ⚠ derivative fine-tune; vs stock GPQA-D +5.56 / ScreenSpot +18.75 / AIME25 +6.67, but IFEval -0.80 / HumanEval+ -1.22 | 28.3 GiB VRAM + 5.5 GiB RAM | ⚠衍生 · L1:32GB·NVIDIA / L2:MXFP8·FP / L3:Basalt·DFlash2 | [llamaperf user report (2026-12-16)](https://llamaperf.com/report/a1c753c3-ccfb-4a45-b3ad-201f0144b644) |
| 98 | AMD RX 9070 XT 16GB (RDNA4, ROCm 7.2, 7800X3D + 96GB) | Strata v0.2.33 (amd-one) | GSQ-RCO IQ3_XXS (3-bit, 15.5GB) | 4K/16K prefill | 171.3 tok/s (HumanEval+ avg; 295.5 med/325 peak) | 3,603 @4K / 3,946 @16K | HumanEval+ 94.51%/90.85% (149/164, self-claimed 16GB record); AIME25 26/30=86.67% | 16GB VRAM + 96GB RAM | L1:16GB·AMD / L2:其他·3-bit / L3:Strata·基线 | [llamaperf user report (2026-12-17)](https://llamaperf.com/report/77a01365-7fc2-41e4-b0ba-55fcc650c79c) |
| 99 | RTX 4070 SUPER 12GB (Windows 11) | JetBrains Strata fork (adaptive expert cache + backup buffer) | UD-Q3_K_XL (18.6GB, picked from 67 builds) | 500K / 450K | 167 tok/s peak (long-thinking 162); 450K 162; 1.7× vs upstream | 4,410 cold / 2,726 @450K | 57/100 JetBrains private coding (ties full FP8); ⚠ early preview | 10.3 GiB VRAM @500K | L1:12GB·NVIDIA / L2:UD-Q·3-bit / L3:Strata·专家卸载·SSD流式 | [JetBrains official blog (2026-12-17)](https://blog.jetbrains.com/junie/2026/12/qwen4-35b-junie-local) |
| 100 | RTX 5070 Ti 16GB / RTX 3090 24GB / RTX 4090 (500K) | JetBrains Strata fork | UD-Q3_K_XL (12/16GB) / UD-Q4_K_M (24GB+) | 450K / 500K | 5070Ti 324 (450K 134); 3090 321 (1.8× vs upstream); 4090 500K 12GB 114 / 16GB 155 | 5070Ti 6,869 (450K 3,410); 4090 500K 5,210/5,751 | Terminal-Bench 2.1 66/88 (75.0%, vs FP8 55/88); sustained 16GB 297 / 12GB 201; 7.3-8.2× vs llama.cpp | 14.4 GiB VRAM @4090 500K | L1:多卡·NVIDIA / L2:UD-Q·3-bit / L3:Strata·专家卸载·SSD流式 | [JetBrains official blog (2026-12-17)](https://blog.jetbrains.com/junie/2026/12/qwen4-35b-junie-local) |
| 101 | RTX 5080 Laptop 16GB / RTX 4090 24GB (TensorRT-RTX) | Google LiteRT-LM (single-file .litertlm) | Q3 (3.4bit, 14.1GB GPU) / Q2 (2.4bit, 10.0GB GPU); sensitive layers 8bit + MoE 2-4bit + Engram SSD paging | 256K (Mac mini 128K) | 5080 Laptop Q2 125 (256K zero OOM); 4090 Q4 198 | 5080 Q2 4,379; 4090 Q4 10,092 / Q3·Q2 9,300+ | official: single-token regular decode, MTP not enabled; Q3 HumanEval 92.1% (vs Q4 88.4%) saves 16% VRAM, Q2 saves 41%; 1M ctx passes needle test | Q2 only 10.0 GiB GPU weights | L1:16GB·NVIDIA / L2:其他·3-bit / L3:LiteRT-LM·PLE卸载·SSD流式 | [Kuaitech relaying Google official (2026-12-17)](https://www.163.com/dy/article/LEC4GP6G0511CPVM.html) |
| 102 | AMD Radeon PRO W7900D 48GB (500GB RAM) | llama.cpp rdna-boosts (HIP, MTP n-max 2) | UD-IQ4_XS / UD-Q4_K_XL / UD-Q6_K_XL (q8_0 KV, PLE offload CPU) | 262144 (2K/10K/50K prompts) | Q4_K_XL no-MTP 101/100/90 → MTP2 137/135/119; IQ4_XS 80/78/72 → 124/127/105; Q6_K_XL 101/98/89 → 119/138/120 | 1,509–2,437 (MTP2) | MTP n-max 2 best (+~30%); Q4_K_XL sweet spot (~36GB), Q6_K_XL 44% bigger but same speed | 48GB holds 256K + q8_0 KV | L1:48GB+·AMD / L2:UD-Q·4-bit / L3:llama.cpp·MTP·PLE卸载 | [ModelScope bbsdybbsdy first-hand (2026-12-18)](https://www.modelscope.cn/posts/440155) |
| 103 | AMD RX 9070 XT 16GB (ROCm 7.2.4, 7800X3D + 96GB) | Strata v0.2.34 (DFlash2+MTP, PLE locked) | GSQ-RCO IQ3_XXS + DFlash2 (3-bit) | 131072; 4K/16K; 8 concurrent | 174.4 avg (HE+, 295.5 med/326 pk, Strata peak record); standard-v1 171.8@4K/173.2@16K; 8u 168.0 (0.840 t/s/W) | 3,516 @4K / 3,880 @16K | HE+ 92.68%/89.63% (0 err); LCB v6 76.67% (+10pp vs H100 FP8); AIME25 86.67%; 99.1% experts resident | 11.18 GiB VRAM (10,152/10,240 experts) | L1:16GB·AMD / L2:其他·3-bit / L3:Strata·DFlash2·MTP | [llamaperf user report (2026-12-18)](https://llamaperf.com/report/af21f228-8672-4d2c-89ba-9020b9766ec1) |
| 104 | AMD Radeon AI PRO R9700 32GB (64GB RAM, 210W) | Radiance 2.9.0 (DFlash2 adaptive window) | Heretic v3 IQ5R-V4 (⚠ derivative uncensored; 19GiB n-gram from disk) | 524288, single request, low thinking | 180.2 median (167.6–187.1, 5 runs); stock 165.0 same card | 6,839.3 tok/s | ⚠ derivative weights; spec decoding on; most of 256 output tokens are thinking | 32GB VRAM + 64GB RAM | ⚠衍生 · L1:32GB·AMD / L2:其他·5-bit / L3:Radiance·DFlash2·SSD流式 | [llamaperf user report (2026-12-18)](https://llamaperf.com/report/e9d92228-02e4-4709-b913-b9b5aa4dbd79) |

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

**Magnitude (official developer self-test, ⚠️ longitudinal caveat)**
- v0.3.20: NVFP4 44GB (RadixArk ModelOpt) + DFlash2 drafter, model larger than VRAM with experts streamed from SSD, 64K context + speculative decoding + defaults, rounded numbers.
- Decode: 5090 **710** / 3090 277 / DGX Spark 162 / M5 Pro 99 / M4 Pro 96 / 3060 77 / M2 Pro 36 (v0.3.16) tok/s; prefill 14,696 / 4,294 / 3,477 / 2,176 / 922 / 1,788 / 531.
- ⚠️ The "nearly 3x" is v0.3.20 vs its own older version (5090 241→710, 3090 88→276), **not** a comparison against llama.cpp / Basalt; drive speed directly affects decode, no third-party replication, no quality metrics reported. See [official benchmark](community/magnitude-v0320-nvfp4/README.md).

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

**New first-hand local runs (2026-12-08, three-layer matrix N1-N9)**
- [Jeena: RTX 3060 12GB + 32GB RAM, UD-IQ2_XXS tuned to 71 tok/s](https://jeena.net/qwen4-35b-a3b) (author's own)
- [Wanke Notes: RTX 3060 12GB / V100 16GB same-machine ablation + 120K needle](https://blog.757688.xyz/qwen4-35b-a3b-local-test-rtx-3060-12gb-40-tps-guide) (author's own)
- [CyberQ: RTX 5060 Ti 16GB Q4_K_M MTP-depth comparison + 128K needle](https://cyberq.tw/2026/12/04/qwen4-35b-a3b-real-world-test-16gb) (author's own)
- [Tianhaisha: Mac mini M4 16GB unified memory, UD-IQ2_XXS](https://www.cnblogs.com/zhaolongisme/p/23881942) (author's own)
- [Life Cheats Lab: M5 Max + Splash 1.7.6 + DFlash2 (Heretic Q6_K derivative)](https://lifecheatslab.com/qwen4-35b-uncensored-mac-local-test) (author's own)
- [Reddit: V100 32GB 4-bit starting at 3.4GB VRAM, cache curve](https://www.reddit.com/r/LocalLLaMA/comments/1ycnndz/qwen435ba3b_4bit_needs_only_34_gb_of_vram_34_toks/) (community)
- [master-is-six: sensitivity-aware mixed-precision quant (derivative)](https://huggingface.co/master-is-six/Qwen4-35B-A3B-Uncensored-GGUF) · [AMD 395 1M video transcription](https://aipick.news/items/iu5ghbnaizv4ld6mroteqvacj)

- **[Author's own measurements: RTX 5090 Laptop 24GB](https://github.com/lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB)** (raw `results.json`, repro scripts, 8 charts)
- [Unsloth Qwen4 guide](https://unsloth.ai/docs/models/qwen4) and [model repo](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF)
- [ggml-org official GGUF](https://huggingface.co/ggml-org/Qwen4-35B-A3B-GGUF)
- [Strata PR #7774](https://github.com/Niko1221/Strata/pull/7774)
- [Basalt PR #1263](https://github.com/jesdga95/basalt/pull/1263) · [PR #1258](https://github.com/jesdga95/basalt/pull/1258) · [issue #1256](https://github.com/jesdga95/basalt/issues/1256)
- [UnsignedChad/qwen4-freetoken-mtp](https://github.com/UnsignedChad/qwen4-freetoken-mtp)
- [Jfish123 16GB](https://huggingface.co/Jfish123/Qwen4-35B-A3B-Smart-16GB-GGUF) · [256K](https://huggingface.co/Jfish123/Qwen4-35B-A3B-256K-16GB-GGUF)
- [llamaperf RTX 3090 report](https://llamaperf.com/report/61a14a43-e42d-4358-9f70-664768f3463a) · [llamaperf Qwen4 model page](https://llamaperf.com/model/qwen4) (110+ community reports)
- [TokenSpeed PR #4173](https://github.com/lightseekorg/tokenspeed/pull/4173) · [sgl-amd PR #254](https://github.com/sgl-project/sgl-amd-mono/pull/254) · [Dynamo PR #20058](https://github.com/ai-dynamo/dynamo/pull/20058)
- **[Magnitude official benchmark (v0.3.20, developer self-test)](https://magnitude.dev/benchmarks#qwen4)** · [GitHub repo](https://github.com/magnitudedev/magnitude) · [NVFP4 model (HF)](https://huggingface.co/magnitudedev/Qwen4-35B-A3B-GGUF) · [verbatim table in this repo](community/magnitude-v0320-nvfp4/README.md) (⚠️ longitudinal speedup + SSD streaming, not cross-engine)

**Added 2026-12-06 (personal repos / community measurements)**
- [sfumato-ai/seppia](https://github.com/sfumato-ai/seppia) (C++20/CUDA, 1M context on one 24GiB card)
- [tonyd2wild/Qwen4-35B-A3B-RTX3090](https://github.com/tonyd2wild/Qwen4-35B-A3B-RTX3090) · [Tech2wild W4A16-FP8PLE](https://huggingface.co/Tech2wild/Qwen4-35B-A3B-W4A16-FP8PLE)
- [Mykola Aleksandrov: 5090 Strata vs llama.cpp](https://www.mykolaaleksandrov.dev/posts/2026/12/strata-vs-llamacpp-qwen4)
- [Gian Luca Bailo: 2014 Xeon, Strata vs llama.cpp](https://wpnews.pro/news/qwen4-on-a-2014-xeon-reaches-104-tokens-per-second-strata-against-llama-cpp)
- [Strata on RTX 4090D 24G (CN)](https://mp.weixin.qq.com/s?__biz=MzAxNDMyODIzNA==&mid=2453330553&idx=1&sn=0d2a00ebe72030090615618856dbce3b)
- [oMLX community M5 Max / M3 Ultra / M4 Pro](https://getrigbase.com/models/qwen4-35b-a3b/) · [QDNA deployment review](https://qdna.fr/en/blog/qwen4-27b-qwen4-max)
- [AtomicChat Uncensored GGUF quality metrics](https://huggingface.co/datasets/AtomicChat/Qwen4-35B-A3B-Uncensored-GGUF-public-metrics) (edited model; KLD not comparable to stock Unsloth quants)

> Collected 2026-12-04, extended 2026-12-06. Engines and quants change fast; refer to the linked sources. ⚠️ Never mix numbers across sources; short-prompt peaks with block-diffusion drafting are not the same metric as long-context decode.

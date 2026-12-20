# Qwen4-35B-A3B 实测矩阵：量化 × 硬件 × 引擎

![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue?style=flat-square) ![Stars](https://img.shields.io/github/stars/lifeidle/qwen4-35b-a3b-benchmarks?style=flat-square) ![Last commit](https://img.shields.io/github/last-commit/lifeidle/qwen4-35b-a3b-benchmarks?style=flat-square) ![106 data rows](https://img.shields.io/badge/114-data%20rows-blue?style=flat-square) ![27 engines](https://img.shields.io/badge/29-engines-purple?style=flat-square) ![9 charts](https://img.shields.io/badge/9-charts-orange?style=flat-square) ![11 quant families](https://img.shields.io/badge/11-quant%20families-green?style=flat-square)

[English](README.md) · 简体中文

## 三步选型：先选模型 → 再定引擎和量化 → 看实测

### ① 选模型：量化后还能跑多少分（三仓统一首图）

> 横轴 GGUF 体积（对数），纵轴**量化后推测跑分**＝满血分 × 该档保真度。实心圆是量化档、空心圈是满血基准，竖线是 24GB 单卡上限。**先看这张定模型**：谁能装进你的卡、量化后还剩多少分，一眼看清。

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/unified/local-quant/unified-quant-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/unified/local-quant/unified-quant-light.png">
  <img src="assets/unified/local-quant/unified-quant-light.png" alt="量化后推测跑分：GGUF 体积 × 满血分 × 逐档保真度">
</picture>

> 算法一句话：满血分取 AA v5.0.2 六项共同分项归一化后几何平均（最强=100），保真度取 Unsloth 官方逐档 Top-1（vs 各自 lossless/BF16），推测分＝两者相乘÷100。est 是方向性估算、不是实测跑分；逐项来源见 [data.json](assets/unified/local-quant/data.json)。离线两档对决 → [decision.html](assets/decision.html)。

### ② 定引擎和量化档：按你的显存对号入座

> 全部 **114 条实测**按**显存档位 × 引擎族**铺开，每格是条数与代表速度区间，颜色是引擎族，⚠ 特殊口径不进区间。**这张定引擎和量化档**；按档位 / 引擎 / 量化筛选 → [交互式硬件速查](assets/hardware-guide.html)。

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/decision/hardware-map-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/decision/hardware-map.png">
  <img src="assets/decision/hardware-map.png" alt="硬件速查地图：显存档位 × 引擎族 × 速度区间">
</picture>

### ③ 看懂每条实测（三层标签）

> 每条实测打三个标签：**L1 硬件/显存** × **L2 量化版本** × **L3 引擎驱动**。组合筛选 → [离线交互矩阵](assets/matrix3d.html)；逐条配置与来源 → [BENCHMARKS](assets/BENCHMARKS.md)。

**在线四维选型 → [量化选型矩阵 4D](https://models.specul.com/benchmark/matrix4d.html)**（跨口径拼接只判方向）。

**关键词 / Keywords:** Qwen4-35B-A3B benchmark, quantization matrix, speed and quality comparison, GGUF, Unsloth, llama.cpp, Basalt, Strata, vLLM, SGLang, TokenSpeed, FreeToken, RTX 3090, RTX 5090, RTX 5060 Ti, V100, Mac M5, MI355X, B200, MTP, Engram, HIP EP, Emerald, Strix Halo, 千问4 量化 速度 对比.

> 本仓主体是公开实测的「量化档 × 硬件 × 引擎」速查表与明细（见下方及 [BENCHMARKS.md](assets/BENCHMARKS.md)），图表均支持明暗主题。

### 三层分类：看懂每条实测

> 每条实测同时打三个标签：**L1 硬件/显存**（装得下什么、带宽多少）、**L2 量化版本**（质量损失与体积）、**L3 引擎驱动**（llama.cpp / Strata / vLLM + MTP / DFlash2 / MoE 缓存等技术）。共 114 条、社区/作者一手 84 条（社区 78 + 作者自测 6）、官方/机构 30 条；衍生权重（无审查 / 混合精度定制）标 ⚠️ 并单列，不与官方原版权重混排。按任意维度组合筛选 → [离线交互矩阵](assets/matrix3d.html)（无需联网）；静态分类总览图、逐条配置与来源 → [BENCHMARKS](assets/BENCHMARKS.md)。

### 硬件速度速查

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/decision/hardware-map-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/decision/hardware-map.png">
  <img src="assets/decision/hardware-map.png" alt="硬件速查地图：显存档位 × 引擎族 × 速度区间">
</picture>

> 上图把全部 **114 条实测**按 **6 个显存档位 × 6 个引擎族**铺开：每格是条数与代表速度区间，颜色是引擎族，⚠ 特殊口径不进区间。下方表格改用同一套档位重排；要看全部 114 条可按档位 / 引擎 / 量化筛选 → [交互式硬件速查](assets/hardware-guide.html)。

**先看这张：按档位选路线**

| 档位 | 首选路线 | 代表解码速度 | 关键限制 |
| --- | --- | --- | --- |
| **≤12GB** | UD-IQ2_XXS + llama.cpp，Engram 表留 SSD | 24–104 tok/s；8GB+大内存 95；Magnitude 77 ⚠ | 2-bit 质量下降；专家多数落 CPU/RAM |
| **16GB** | UD-Q4_K_XL + llama.cpp / Basalt Ada；seppia 短提示 | 43–120 tok/s；Hybrid MTP 114.3 | Ada 构建非上游；受 KV 与锁页上限影响 |
| **24GB** | UD-IQ4_XS + llama.cpp/MTP；Strata；Basalt NVFP4；FreeToken | 109–344 tok/s；Basalt 344 / Strata 265（5090 Laptop 同机） | 长 prefill 用 llama.cpp；8 并发聚合勿与单流混算 |
| **32GB+** | NVFP4 + MTP（Basalt）；UD-Q4_K_XL + MTP | 224–351 tok/s | 对话/结构化口径不同，别和短提示峰值混算 |
| **统一内存** | Strata Metal / oMLX / Splash / Emerald / HIP EP；Magnitude ⚠ | 36–230 tok/s；Emerald solo 208–213 | SSD 会话与 mmap 依赖主机内存 |
| **服务器 / 多卡** | TokenSpeed MXFP4、SGLang+EAGLE、vLLM FP8 TP2；2×5060 Ti Strata | 153–673 tok/s | 并发与 ISL/OSL 不同，非单流横比 |

**完整明细（按档位分组，档位内按代表速度降序）**

| 档位 | 硬件 | 引擎 | 量化 | 解码 tok/s | 质量 / 条件 | 来源 |
| --- | --- | --- | --- | ---: | --- | --- |
| ≤12GB | RTX 4070 12GB（2014 Xeon） | Strata 0.2.26 | ggml-org Q4_K_M | **104** | llama.cpp 同卡仅 46.5；专家缓存命中 90.9% | [实测](https://wpnews.pro/news/qwen4-on-a-2014-xeon-reaches-104-tokens-per-second-strata-against-llama-cpp) |
| ≤12GB | 8GB + 大内存 | Unsloth Desktop | 4-bit + 专家缓存 | 95 | 128GB 内存 | [Unsloth](https://unsloth.ai/docs/models/qwen4) |
| ≤12GB | RX 7600 8GB + 60GB RAM | llama.cpp HIP | Q4_K_XL + q4_0 KV | 24–31 | 全专家 CPU，64K；prefill 394 | [llamaperf](https://llamaperf.com/report/443fac61-2aa9-4480-8975-6ae88be0daa5) |
| 16GB | RTX 5070 Ti 16GB | Strata fork | UD-IQ3_XXS + MTP | 180.2 中位 | 128K，8h33m agent 长跑 387 万 token | [llamaperf](https://llamaperf.com/report/93582c93-a393-4de3-b35c-5099193a74f0) |
| 16GB | RTX 5080 16GB | llama.cpp | UD-IQ2_XXS | ~120 | 128K 上下文 | [Jfish123](https://huggingface.co/Jfish123/Qwen4-35B-A3B-Smart-16GB-GGUF) |
| 16GB | RTX 4060 Ti 16GB（Ada） | Basalt 0.5.7 社区 Ada 构建 | UD-Q4_K_XL v3 + Hybrid MTP3 | **114.3 JSON**（code depth2 99.6） | 8K int8 KV；单卡单层 | [@zefstones](https://github.com/zefstones) · [issue #2](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/issues/2) · [实测](assets/community/rtx4060ti-16gb-basalt/README.md) |
| 16GB | RTX 5060 Ti 16GB | Basalt | NVFP4 + MTP | 104 对话 | 专家命中 99.5% | [PR #1263](https://github.com/jesdga95/basalt/pull/1263) |
| 16GB ⚠ | RTX 4080 SUPER 16GB | seppia v0.6.3（Windows） | UD-IQ4_XS + Seal2 + DFlash2 | 100.03 端到端 / 127.5 decode | 三轮中位；短提示 32–736 token，需释放主机内存 | [@luckiday](https://github.com/luckiday) · [PR #3](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/pull/3) · [实测](assets/community/rtx4080super-seppia/README.md) · [768-token 流式补测](assets/community/rtx4080super-seppia/streaming/README.md) |
| 16GB | RTX 4060 Ti 16GB（Ada） | Basalt 0.5.7 社区 Ada 构建 | UD-Q4_K_XL v3 | 65.7 @8K；42.9 @512K | 512K SSD 会话恢复 233.89→17.54 s（单次）；峰值 13.9GB + 32GB RAM | [@zefstones](https://github.com/zefstones) · [issue #2](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/issues/2) · [实测](assets/community/rtx4060ti-16gb-basalt/README.md) |
| 16GB | RTX 5060 Ti 16GB（i7-14700KF，64GB DDR5） | Strata 0.2.33（engine 0.1.83） | Strata Ultra 专家包（基线） | prose 76.5 / 代码编辑 153.8 / 思考 140.1 | 预填 2,232–2,431；Hybrid 解码为 1.42–1.74× | [实测](https://github.com/CheneyX2000/qwen4-strata-16gb) |
| 16GB | RTX 5060 Ti 16GB（i7-14700KF，64GB DDR5） | Strata 0.2.33 + RadixArk NVFP4 专家 | Hybrid：NVFP4 专家 + Unsloth Q8 主干 | prose 126.1 / 代码编辑 268.2 / JSON 209.1 | 预填 3,591–3,837（1.58–1.61× Ultra） | [实测](https://github.com/CheneyX2000/qwen4-strata-16gb) |
| 16GB ⚠ | RTX 4060 Ti 16GB + Ryzen 7 9700X + 32GB DDR5 | PolyStrata v0.2.20-poly.16（STRATA_QSA_V3） | dealignai Q4_K_M（去审查）+ Q4 MTP + Q8 engram | 短中代码 99.4–118.8 / 思考 129.2；488K 76.5–97.6 | 512K 15/15 满分；15.45 GiB 峰值；0 内存压力 · ⚠ 衍生 | [实测](https://github.com/Drwho9726/qwen4-16gb-512k-steady) |
| 24GB ⚠ | RTX 4090 24GiB | seppia | UD-IQ4_XS + seal2 + DFlash2 | 峰值 **854.3** | 1M 上下文 23.0 GiB；HumanEval 短提示峰值 | [repo](https://github.com/sfumato-ai/seppia) |
| 24GB ⚠ | RTX 3090 24GiB | seppia | UD-IQ4_XS + seal2 + DFlash2 | 峰值 598.3 | 1M 上下文 22.4 GiB，needle 2/2 | [repo](https://github.com/sfumato-ai/seppia) |
| 24GB ⚠ | RTX 4090 24GB | Strata（qwen4-opt 分支） | ⚠ Kvark-Sparkle-2.0 衍生微调 + IQ4_XS graft | 380.0 单流（thinking off，512 输出） | 衍生微调：median thinking token -47%、AIME 精度略降；int8 KV 128K | [llamaperf](https://llamaperf.com/report/b89df61f-6e41-46b0-98f7-262d41b67132) |
| 24GB | **RTX 5090 Laptop 24GB** | **Basalt 0.7.2（作者自测）** | calibrated NVFP4 + int8 dense + DFlash2 | **344.0** 代码·推理 off / 335.5 high | 16K prefill 15,736；8 并发 spec6 聚合 829.5 ⚠勿与单流混排；1M token 通过（decode 113.9） | [自测仓库](https://github.com/lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB/blob/main/docs/basalt-matrix.md) |
| 24GB ⚠ | RTX 3090 24GB + 64GB RAM | Magnitude v0.3.20 | NVFP4 44GB，SSD 流式 + DFlash2 | 277（prefill 4,294） | ⚠️开发者自测、对旧版纵向 +214%（非引擎横比）；64K + 投机解码，专家走 SSD | [官方](assets/community/magnitude-v0320-nvfp4/README.md) |
| 24GB | RTX 3090 24GB | inference.rs | UD-IQ4_XS | 141 → MTP2 189 → DFlash2 **265** | 128K 上下文 | [llamaperf](https://llamaperf.com/report/94929935-5e8d-4b59-9d07-98228a99f368) |
| 24GB | **RTX 5090 Laptop 24GB** | **Strata 0.2.29（作者自测）** | 同目录 UD-IQ4_XS + MTP sidecar | **265.0** 代码·推理 high / 258.7 off | 16K prefill 5,819；4 并发聚合 190.8；同机四引擎横评见 BENCHMARKS §0.1 | [自测仓库](https://github.com/lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB/blob/main/docs/engine-benchmarks.md) |
| 24GB | RTX 3090 24GB | FreeToken | UD-IQ4_XS + Q8_0 MTP | **198.0** | 96/96 greedy 一致 | [repo](https://github.com/UnsignedChad/qwen4-freetoken-mtp) |
| 24GB | **RTX 5090 Laptop 24GB** | **llama.cpp b12973（作者自测）** | **UD-IQ4_XS + MTP depth 1** | **84–157（代码 133–157）** | 30K 预填充 3,766 tok/s；MTP +22.5% | [自测仓库](https://github.com/lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB) |
| 24GB | RTX 4090 24GB | llama.cpp b12973 | UD-Q4_K_XL + MTP1 | 149.6 | prefill 5,233 @32K | [llamaperf](https://llamaperf.com/report/5e26a1ef-0321-4e6a-b057-3aef937a5cdf) |
| 24GB | RTX 5090 Laptop 24GB | Magnitude 0.3.23（作者自测） | NVFP4（专家 NVFP4 + Q8_0 核心）+ DFlash2 | 137.0 high / 4 并发聚合 90.8 | 官方估 ~192 未复现；本机不推荐 | [自测仓库](https://github.com/lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB/blob/main/docs/engine-benchmarks.md) |
| 24GB | RTX 4090D 24GB | Strata 0.2.27 | Balanced + MTP | 132–143，持续 **167.7** | MTP +27.6–62.3%；显存 25.45/25.76 GB | [实测](https://mp.weixin.qq.com/s?__biz=MzAxNDMyODIzNA==&mid=2453330553&idx=1&sn=0d2a00ebe72030090615618856dbce3b) |
| 24GB | RTX 3090 24GB | llama.cpp | UD-IQ4_XS | 109.6 | b12973 基线，57K | [repo](https://github.com/UnsignedChad/qwen4-freetoken-mtp) |
| 24GB | RTX 3090 24GB | llama.cpp b13023 CUDA 12.8 | ggml-org Q4_K_M + Q8_0 KV，`--n-cpu-moe 4` | 43.6 → 70.1（MTP2） | 128K 输入；96 请求 / 32 组合；MTP depth 2 最优，depth 3 回落到 60.1 | [@2409324124](https://github.com/2409324124) · [PR #1](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/pull/1) · [实测](assets/community/rtx3090-llamacpp-b13023/README.md) |
| 32GB+ ⚠ | RTX 5090 32GB + 64GB RAM | Magnitude v0.3.20 | NVFP4 44GB，SSD 流式 + DFlash2 | **710**（prefill 14,696） | ⚠️开发者自测、**对旧版纵向 +195%**（非引擎横比）；64K + 投机解码，模型大于显存、专家走 SSD | [官方](assets/community/magnitude-v0320-nvfp4/README.md) |
| 32GB+ | RTX 5090 32GB | Basalt | NVFP4 + MTP | **351 对话 / 439 结构化** | KLD 0.0196–0.0230 | [PR #1263](https://github.com/jesdga95/basalt/pull/1263) |
| 32GB+ | RTX 5090 32GB | llama.cpp | UD-Q4_K_XL + MTP | 224.0 code | depth 2 | [Unsloth](https://unsloth.ai/docs/models/qwen4) |
| 32GB+ | Radeon AI PRO R9700 32GB | hrx-loom 0.3.0 | quantized | 191 | AMD 早期测试，Windows / Linux | [AMD](https://www.amd.com/en/blogs/2026/run-qwen4-35b-a3b-on-amd-ryzen-ai-max-agentic-and-pcs-radeon-gpus.html) |
| 32GB+ | RTX 5090 32GB | Strata 0.2.26 Ultra | `.strata` Ultra | 157/133 @44K/176K | 比调优 llama.cpp 快 2.3–2.5×；prefill 反过来慢 1.8× | [实测](https://www.mykolaaleksandrov.dev/posts/2026/12/strata-vs-llamacpp-qwen4) |
| 32GB+ / 多卡 | 2× RTX 5060 Ti 16GB（32GB 总显存） | Strata / vLLM / llama.cpp | llama.cpp 张量切分 + MTP1；对照 NVFP4 | Strata **153** JSON / 107 散文；vLLM 147/103；llama.cpp 135/123 | 233K prompt：Strata 38s；524K 窗口 421K prompt 78s；vLLM day-0 recipe 放不下 | [gshell.dev](https://gshell.dev/blog/qwen4-35b-rtx-5060-ti/) |
| 32GB+ | 树莓派 5 8GB + Radeon Instinct MI50 32GB（gfx906） | RustingStrata（Vulkan） | UD-Q4_K_S + Q8 engram | 48.8 @0 / 43.9 @128K（MTP；无 MTP 32.0） | 524K 上下文；MTP 接受率 71.6%；3 次均值 | [实测](https://github.com/kotowski-app/rpi5-mi50) |
| 统一内存 | Mac M5 Ultra 96GB | Strata Metal | UD-IQ4_XS | ~150，MTP 后 147–230 | 200K 召回正确 | [PR 评论](https://github.com/Niko1221/Strata/pull/7774#issuecomment-7400735313) |
| 统一内存 | RTX Spark N1X 64GB（Windows on Arm） | Emerald v0.4.0 | Emerald 专用构建（CUDA 13 / sm_121） | solo 代码 **208–213** / 散文 98–109；4 并发代码聚合 369–386 | 47–50W / 0.13 J/tok；262K 上下文；多 agent 201 tok/s 零专家驱逐 | [NVIDIA 论坛](https://forums.developer.nvidia.com/t/391223) |
| 统一内存 | ASUS Ascent GX10 · GB10 128GB | Infernix | NVFP4 FastQ-RHT16 + MTP1 | **112.03** | 250K 召回通过；Qwen3.6 基线 106.39 | [HF 讨论](https://huggingface.co/Qwen/Qwen4-35B-A3B/discussions/70) |
| 统一内存 | Ryzen AI Max+ 395（Strix Halo）128GB | HIP EP v0.5.4（ONNX Runtime） | amd INT4 包（19GB n-gram 表留磁盘） | 63.8 plain / 95.9 MTP / **109.5 DFlash2** | AMD 官方 Day-0；GPU 峰值 21–24GB；32K TTFT 14.5s | [AMD 官方](https://www.amd.com/en/developer/resources/technical-articles/2026/day-0-qwen4-35b-a3b-on-amd-ryzen-ai-max.html) |
| 统一内存 | Ryzen AI Max+ PRO 395 128GB | hrx-loom 0.3.0 | quantized | 92 | AMD 官方早期测试，Windows / Linux | [AMD](https://www.amd.com/en/blogs/2026/run-qwen4-35b-a3b-on-amd-ryzen-ai-max-agentic-and-pcs-radeon-gpus.html) |
| 统一内存 | Ryzen AI Max+ PRO 395 128GB | Gufo | UD-Q4_K_XL + 内置 MTP | **82.1** | 2K prompt / 128 out；llama.cpp ROCm 42.5 AR | [GitHub](https://github.com/gufo-org/gufo/blob/616aafff9f1a7f34e5614e7b950dbad840685812/docs/models/qwen4-35b-a3b.md) |
| 统一内存 | Mac M2 Max 64GB | oMLX v0.8.5 | oQ4e + MTP | 73.1 @1K | 4K 53.1 / 8K 67.8；SSD n-gram offload | [oMLX](https://omlx.ai/benchmarks/performance/4lksohfl) |
| 统一内存 | MSI EdgeMesa N AI+ · RTX Spark 128GB | llama.cpp + MTP2 | Unsloth Q4 23.5 GiB | 57.8 → **67.3** | MTP 降耗 0.71→0.49 J/tok；110K token 约 1 分钟 | [Frandroid](https://www.frandroid.com/culture-tech/intelligence-artificielle/3354453_qwen4-face-a-claude-opus-5-5-et-gpt-6-2-jusquou-peut-vraiment-aller-une-ia-gratuite-qui-tourne-sur-votre-ordinateur) |
| 统一内存 | Ryzen AI Max+ PRO 495（Gorgon Halo）192GB | HIP EP v0.5.4 | 同 amd INT4 包 | 62.6 @16K | 补上此前「PRO 495 无公开单流数字」的空缺；TTFT 0.82s @2K | [AMD 官方](https://www.amd.com/en/developer/resources/technical-articles/2026/day-0-qwen4-35b-a3b-on-amd-ryzen-ai-max.html) |
| 统一内存 | Mac M3 Ultra 512GB | Rapid-MLX 1.1.4 | 4-bit + MTP | 66.6 | 5 次中位；无 MTP 约 56 | [changelog](https://rapidmlx.com/changelog/1.1.4) |
| 统一内存 | DGX Spark GB10 128GB | vLLM / SGLang | RadixArk NVFP4 + MTP1 / DFlash2 | 48.06 / **49.10** 单流 | 4 并发 140.9 / 115.6；256K，512-token 输出 | [GitHub](https://github.com/tonyd2wild/Qwen4-35B-A3B-DGX-Spark) |
| 统一内存 | Mac M1 Pro 32GB | oMLX v0.8.5 | oQ3e + MTP | 36.7 @1K | 8K 39.5；SSD n-gram offload | [oMLX](https://omlx.ai/benchmarks/performance/iyvwgal3) |
| 服务器 / 多卡 | MI355X | TokenSpeed | MXFP4 | **673 / user** | GSM8K 94.5% | [PR #4173](https://github.com/lightseekorg/tokenspeed/pull/4173) |
| 服务器 / 多卡 | MI355X | SGLang | BF16 + EAGLE | 494.3（c1） | ISL 8192 / OSL 1024 | [PR #254](https://github.com/sgl-project/sgl-amd-mono/pull/254) |
| 服务器 / 多卡 | 2× RTX 3090 48GB | vLLM FP8 TP2 | FP8 + FP8 KV + MTP3 | **202.8** | prefill 6,903 @262K；DFlash2 代码 329.4 | [llamaperf](https://llamaperf.com/report/ff85ada4-b70f-41a4-8570-09ee351b8923) |
| 服务器 / 多卡 | B200 | llama.cpp | UD-IQ4_XS | 172.3 | 准确率 95.2% | [Unsloth](https://unsloth.ai/docs/models/qwen4) |
| 服务器 / 多卡 | 3× V100 16GB | Strata | UD-Q4_K_M | 104.3 | q4_lite，1M 上下文 | [PR #7774](https://github.com/Niko1221/Strata/pull/7774) |
| 8GB ⚠ | 8GB 显存游戏本（Windows 便携包） | Qwen4-8G-Turbo 自研引擎 | 无审查混合精度（⚠ 衍生）+ 多模态 | 峰值 186.67 tok/s；99.80% Agent 前缀缓存 | 1M 上下文；峰值口径、无第三方复现 | [实测](https://github.com/appergb/Qwen4-8G-Turbo) |
| 16GB ⚠ | RX 9070 XT 16GB（gfx1201，Windows 11） | Strata 0.1.84（HIP） | UD-IQ4_XS abliterated + MTP（--spec 4） | 151.0（随机器状态 68–263） | 14.7K 预填 4,381；262K、视觉开启 | [实测](https://github.com/kaze985/qwen4-35b-strata-tuning) |
| 24GB | RTX 4090 24GB（i9-13900K） | Strata 0.1.83 + DFlash2 / Basalt-RTX40 | GSQ-RCO Q4_K_S / UD-IQ4_XS | 263.0 @128K（vs MTP +20.3%）；242.7 @120K | T1–T6 三引擎审计；Basalt +14.4–19.9% | [实测](https://github.com/adeism/qwen4-35b-a3b-rtx4090-audit) |
| 32GB+ | 2× Tesla P100 16GB（2016） | q4e（自研，4 并发逐位一致） | UD-Q4_K_XL | 156.3 单流；4 并发聚合 220 | 代码编辑 300 / 312；36K 预填 2,239 | [实测](https://github.com/Megla123/Scream-P100) |

> 地图里的区间是代表值，不是同一基准；seppia 短提示峰值与 Magnitude SSD 流式自测均标 ⚠ 且不进区间。PRO 495（192GB）已有 AMD Day-0 实测 62.6 @16K（HIP EP INT4）。各来源提示词 / KV 精度 / 并发 / 上下文不同，严格对比见 [BENCHMARKS](assets/BENCHMARKS.md)。

> 🤝 **社区实测**：来源列带 `@作者 · PR/issue · 实测` 的行由社区贡献——[@2409324124（PR #1）](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/pull/1)、[@zefstones（issue #2）](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/issues/2)、[@luckiday（PR #3）](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/pull/3)。**欢迎提 Issue / Pull 分享你的实测**，署名与原始数据会一起收录进这张表。

## 跨模型质量参考：Mistral 5 Nano

新模型 **Mistral 5 Nano Preview**（NemoChonk-Nano-95B-A7B，95.2B/6.7B MoE）在 Mistral 引用的 AA v5.0.2 同协议表中比 Qwen4-35B-A3B 高约 8 分（5 项共同测试的几何平均：38.9 vs 23.0）。完整基准见 [mistral-5-nano-nemochonk-95b-benchmarks](https://github.com/lifeidle/mistral-5-nano-nemochonk-95b-benchmarks)。

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/decision/cross-model-quality-dark.svg">
  <img src="assets/decision/cross-model-quality.svg" alt="跨模型质量对比：AA v5.0.2 同协议">
</picture>

> ⚠ 仅 5 项测试与 Qwen4 面板同协议（AA-Briefcase / AutomationBench / Terminal-Bench 4.1 / FrontierCode / HLE-Diamond）。不是本地实测，也不进下方 11 项选型对决器 —— 仅判方向。

## TL;DR

- **24GB 选 `UD-IQ4_XS`**：驻留 20.5 GB、准确率 95.2%（BF16 95.3%），开专家缓存 131–138 tok/s。
- **引擎差异可达 2 倍**：同一张 3090 上 llama.cpp 109.6 → FreeToken fused 198.0 tok/s；5090 Laptop 24GB 同机四引擎 llama.cpp 157.3 → Strata 265.0 → **Basalt NVFP4 344.0 tok/s**（权重方案不同，见 [BENCHMARKS §0.1](assets/BENCHMARKS.md)）。
- **同硬件换引擎收益更大**：5090 Laptop 同机 Basalt NVFP4 344.0 vs llama.cpp 157.3（+119%，权重方案不同）；Strata 0.2.26+ 在 4090D 上 167.7 tok/s（llama.cpp 同卡 53–63）；2014 Xeon + RTX 4070 上 104 vs llama.cpp 46.5。**长 prefill / RAG 场景反过来用 llama.cpp**（交叉点约 50K token）。
- **Strata 已正式支持 Qwen4**（0.2.26 起，不再是 PR）：Compact 11.49GB / Balanced 22.64GB / Ultra 28.08GB 三档，PLE 查表独立放内存。
- **1M 上下文已能在单张 24GB 卡跑通**：[seppia](https://github.com/sfumato-ai/seppia) 用 UD-IQ4_XS + seal2 KV，4090 占 23.0 GiB、3090 占 22.4 GiB，needle 2/2。⚠️ 它公布的 854/598 tok/s 是 HumanEval 短提示 + DFlash2 块扩散峰值，不能当常规对话速度。

**常见叫法 / Aliases**（便于搜索）：

| 写法 | 说明 |
| --- | --- |
| `Qwen4-35B-A3B` | 官方 Hugging Face 仓库名 |
| `Qwen 4 35B A3B` | 带空格的常见写法 |
| `千问4 35B A3B` / `通义千问4` | 中文搜索常用 |
| `Qwen4 A3B` | 简称 |
| `qwen4exp` | llama.cpp / Strata / Basalt 内部的架构代号 |

### 关键图表：量化损失一览

各档精度代价见第 2 节完整对照表；跨模型质量对比见上方全景图与 [选型对决器](assets/decision.html)。原始图表来自 [Unsloth 官方 Qwen4 指南](https://unsloth.ai/docs/models/qwen4)，版权归 Unsloth（图片文件仍保留在 `assets/`，交互探索器继续使用）。





> 模型：阿里 Qwen4-35B-A3B（2026-12-03 开源，Apache-2.0）
> 架构：35B 总参 / 3B 激活 MoE + 20B n-gram 嵌入（Engram/PLE）+ 2B MTP，原生 1M 上下文，文本/图像/视频
> 本仓库收集公开来源的实测：量化档位、硬件、引擎三维交叉下的速度与质量。完整数据与来源见 [BENCHMARKS.md](assets/BENCHMARKS.md)。

## 1. 先说 24GB 怎么选

Unsloth 官方建议：**24GB 设备（RTX 4090 / RX 7900 XTX / 24GB 级显卡）从 `UD-IQ4_XS` 开始**。

| 用途 | 推荐量化 | 权重驻留（Engram 放 SSD） | 下载体积 | 精度 |
| --- | --- | ---: | ---: | --- |
| 24GB 默认主力 | **UD-IQ4_XS** | 20.5 GB | 32.0 GB | 95.2%（BF16 95.3%） |
| 想留更多 KV/视觉余量 | UD-IQ3_XXS | 17.2 GB | 28.7 GB | 94.8% |
| 更长上下文/更高精度但对速度敏感 | UD-Q3_K_XL | 19.4 GB | 30.9 GB | 94.0% |
| 32GB 卡才建议 | UD-Q4_K_XL | 24.7 GB | 36.2 GB | 95.0% |

关键点：一张 24GB 卡**看的是「权重驻留」这一列，不是下载体积**。Engram 查表（11.5 GB，IQ4_NL）可以留在 SSD 按需读取，不占显存。UD-Q4_K_XL 的 24.7 GB 已经超过 24GB，会挤压 KV Cache，不适合作为 24GB 首选。

Unsloth 给的整机内存档位（RAM+VRAM 或统一内存）：1-bit 10–11 GB / 2-bit 12–16 GB / 3-bit 17–19 GB / **4-bit 21–25 GB** / 5-bit 26–28 GB / 6-bit 29–31 GB / 8-bit 41 GB。

### 硬件档位速查

| 显存 / 内存 | 可用量化 | 实测参考 | 说明 |
| --- | --- | --- | --- |
| 8GB + 大内存 | Unsloth 4-bit + `--moe-cache-mib` | 95 tok/s（128GB 内存） | 专家缓存把溢出专家留在内存 |
| 16GB | `UD-IQ2_XXS` / `UD-IQ1_M` | RTX 5080 约 120 / 89 tok/s；5060 Ti Basalt 104–139 | Jfish123 已有 128K / 256K 配置 |
| 24GB | **`UD-IQ4_XS`** | 3090 FreeToken 198 tok/s；官方缓存 131–138 | 本仓库主力档位 |
| 32GB+ | `UD-Q4_K_XL` + MTP | 5090 llama.cpp 224 tok/s；Basalt 351–439 | 全专家可驻留 |
| 64GB+ 统一内存 | MLX 4-bit / `UD-Q6_K_XL` | M5 Max MLX 69–75 tok/s | Mac 路线 |
| 服务器卡 | NVFP4 / MXFP4 / BF16 | MI355X 494–673 tok/s；B200 172–195 | 见 BENCHMARKS 矩阵 |

## 2. Unsloth Dynamic v3.1 GGUF 全量对照

精度：GSM8K、MATH-500、CRUXEval-O、MMLU-Pro 共 300 题，thinking on，BF16 = 95.3%。
速度：llama-bench，单张 B200，`-fa on`、Engram 在 CPU，pp4096 = 预填充，tg128 = 解码（tok/s）。
Mean KLD / Top-1 是对 BF16 的统计；越小/越大越好。

| 量化 | Engram 表 | 下载体积 | 权重驻留 | 准确率 | Top-1 | KLD | pp4096 | tg128 |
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

结论：**4-bit 是甜点**。UD-IQ4_XS 只差 BF16 0.1 个百分点；再往上加比特，主指标基本不动，只是 KLD/Top-1 好看一些。RULER 32K/64K/128K 长文检索里，UD-IQ3_XXS、UD-IQ4_XS、UD-Q4_K_XL、UD-Q8_K_XL 都是 1.000。

### 更多量化图表

逐档完整数值见第 2 节对照表；原始图片来自 [Unsloth 官方指南](https://unsloth.ai/docs/models/qwen4)，版权归 Unsloth（已移出首页，文件保留在 `assets/`）。





## 3. 速度：MTP 与 24GB 专家缓存

**24GB 显存下的专家缓存**（Unsloth Desktop，`--moe-cache-mib`，4-bit 解码 tok/s）：

| 显存 | 开缓存 | 不开缓存 |
| --- | ---: | ---: |
| 24 GB | **131–138**（约 2 倍） | 69–72 |
| 16 GB | 127 | 70 |
| 8 GB | 95 | 53 |

**MTP 投机解码**（UD-Q4_K_XL，greedy、thinking off，解码 tok/s；官方只给了 32GB 5090 数据，24GB 卡可按比例参考）：

| 设备 | 无 draft（code / prose） | n-max 1 | n-max 3 |
| --- | --- | ---: | ---: |
| RTX 5090 32GB | 174.9 / 168.6 | 224.0 / 205.3 | 221.2 / 174.9 |
| Mac M5 Max 128GB | 91.2 / 91.2 | 118.5 / 111.1 | 118.8 / 95.9 |

接受率：depth 1 ≈ 0.89，depth 2 ≈ 0.68，depth 3 ≈ 0.48–0.51。**depth 2 是推荐默认值**（`--spec-draft-n-max 2`），3/4 反而变慢。所有 GGUF 都内置 MTP 头，不需要单独 MTP 文件；头精度按量化档为 Q4_K/Q5_K/Q6_K/Q8_0/BF16（0.49–1.72 GB）。

### 按你的硬件找方案（2026-12-06 社区实测）

> 每行是一条**同机同配置**的实测路线：硬件 → 引擎 → 量化/精度 → 关键参数 → 结果。数字不可跨行直接比较，但可以按硬件对号入座后照参数复现；完整条件见 [BENCHMARKS 第 1 节](assets/BENCHMARKS.md#1-矩阵总览)。

| 你的硬件 | 引擎 | 量化 / 精度 | 关键参数与方法 | 实测结果 | 适用 |
| --- | --- | --- | --- | --- | --- |
| 8–12GB + 32–60GB RAM | llama.cpp HIP | Q4_K_XL，q8_0 KV | `--n-cpu-moe 99`，MTP2，micro-batch 2048 | 24–31 tok/s，prefill 394（RX 7600 8GB） | 低端入门 |
| 12GB（笔记本） | Strata / llama.cpp | UD-IQ4_XS | Strata 专家缓存比 llama.cpp 的 `-ncmoe` 快 1.9–2.2× | 104 tok/s（4070 12GB，2014 Xeon） | 老卡复活 |
| 16GB + 32GB RAM | Strata fork | UD-IQ3_XXS，int8 KV | 128K ctx + MTP，suffix drafting | 中位 180.2 tok/s，MTP 接受 66.5% | coding agent |
| 16GB + 64GB RAM | llama.cpp | UD-Q4_K_XL + MTP | 256K ctx，q8 KV；MTP 在 12GB 卡上无收益 | 45 tok/s（Cline，代码库无幻觉） | 长上下文 |
| 24GB（3090/4090） | llama.cpp | **UD-IQ4_XS**，Q8 KV | `--moe-cache-mib`、`--load-mode none`、MTP depth 2 | 131–170 tok/s，专家缓存约 2× | 日常主力 |
| 24GB（4090D） | **Strata 0.2.27 q4_lite** | Balanced 22.64GB + PLE-Q4 | `--kv int8 --mtp on --context 32k`，专家驻留 ~97% | 132–143 对话，167.7 持续解码 | 要速度 |
| 24GB Laptop（5090 Laptop） | **Basalt 0.7.2 / Strata 0.2.29** | calibrated NVFP4 + DFlash2 / UD-IQ4_XS + MTP sidecar | 同机同提示词 32K 单次、四引擎横评 | Basalt **344.0** / Strata 265.0 / llama.cpp 157.3 tok/s；Basalt 8 并发聚合 829.5 ⚠ | 极限解码 |
| 24GB + 大内存 | **seppia** | UD-IQ4_XS + seal2 KV | `--embed-host --quant kv=seal2 --ctx 1048576` + DFlash2 | **1M 上下文 23.0 GiB**，needle 2/2 | 超长上下文 |
| 32GB（5090） | llama.cpp | UD-Q4_K_XL + MTP | depth 2，全专家驻留 | 224 code tok/s | 高质量 |
| 32GB（5090） | Strata 0.2.26 Ultra | `.strata` Ultra + Q8_0 PLE | 一条 `launch` 命令，int8 KV | 157/133 tok/s；比调优 llama.cpp 快 2.3–2.5× | 不想调参 |
| 32GB（5090） | Basalt | NVFP4 pack + MTP | 仅 Blackwell sm_120 | 351 对话 / 439 结构化 | 峰值吞吐 |
| 2× 3090 48GB | vLLM qwen4 镜像 | W4A16 INT4 + FP8 PLE + DFlash2 | TP2 + NVLink，MTP1 / DFlash2 k=7 | 163.8–329.4 tok/s，4 流 499–855 | 多卡高并发 |
| 36–64GB Mac | oMLX v0.8.5 | oQ4e + MTP | SSD n-gram offload，Lightning MTP | 127 @1K，峰值 149.5 @16K（M5 Max 36GB） | Mac 首选 |
| 16GB Mac mini M4 | llama.cpp | UD-IQ2_XXS | `-ot per_layer_token_embd=CPU`，16K ctx | 31 tok/s，prefill 335，20 次零错误 | Mac 下限 |

**调参三条铁律**：① 20B 的 Engram/PLE 表永远放内存或 SSD，别塞显存；② KV 精度按显存余量选，q4_0 有时比 q8_0 快（避免挤掉专家）；③ MTP 深度先用 2，专家一溢出到 CPU 就回落到 1。引擎分工：**prefill 密集型（RAG/长文读取）用 llama.cpp，decode 密集型（聊天/agent）用 Strata 或 DFlash2。**

## 4. Engram 表可换档（mix & match）

最后一个 GGUF 分片就是 Engram 表，`engram/` 目录里有其他精度的同名表，任意量化都能换：

| 表 | 大小 | 相对 BF16 RMSE | KLD（配 UD-Q4_K_XL） |
| --- | ---: | ---: | ---: |
| BF16 | 40.96 GB | 0 | 0.0319 |
| Q8_0 | 21.76 GB | 0.0053 | 0.0325 |
| Q5_1 | 15.36 GB | 0.0377 | 0.0321 |
| IQ4_NL | 11.52 GB | 0.0758 | 0.0334 |

换表能拿「精度换显存/内存」。新版 llama.cpp 用 `--ple` 指定表；旧版可用 `engram/set_split.py` 把表 stamped 成 2/2 分片。注意先移走原表分片。

## 5. 其他格式

- **MLX 4-bit**（`unsloth/Qwen4-35B-A3B-MLX-4bit`）：34.0 GB，纯文本，无视觉、无 MTP。M5 Max 128GB 实测 512 token 提示词：预填充 2711 tok/s、解码 75 tok/s、峰值 35.0 GB；4096 token 提示词：3977 / 69 tok/s、峰值 36.2 GB。KLD 0.0432，比标准 MLX 4-bit（0.3356）好很多。
- **Basalt / Strata**：**Strata 已从 0.2.26 起正式支持 Qwen4**（`qwen4-35b-a3b` family，CLI 0.1.74+，见下方速查），不再需要 PR。Basalt 上游仍只有未合并 PR [#1263](https://github.com/jesdga95/basalt/pull/1263)，16GB RTX 5060 Ti 实测 13.7 GiB 在卡 + 6.0 GiB 专家在内存，约 100–139 tok/s；上游仅 Blackwell（sm_120）。**但社区已出现 Ada sm_89 适配构建**：RTX 4060 Ti 16GB + UD-Q4_K_XL v3 实测 8K 65.7 / 512K 42.9 tok/s，Hybrid MTP JSON 114.3（[issue #2](assets/community/rtx4060ti-16gb-basalt/README.md)，单机单实例）。**24GB 最省事的路线仍是 GGUF + llama.cpp；追求解码速度可换 Strata。**

## 6. 24GB 还能跑的其他量化来源

除上面的 Unsloth 全系 GGUF，2026-12-04 又查到这些能塞进 24GB 的档位，按可靠度排序：

| 来源 | 档位 | 下载 / 驻留 | 24GB 可行性 | 备注 |
| --- | --- | --- | --- | --- |
| [ggml-org 官方 GGUF](https://huggingface.co/ggml-org/Qwen4-35B-A3B-GGUF) | Q4_K_M | 36.0 GB / **驻留 21.9 GB** | 能，但 KV 余量比 UD-IQ4_XS 少 | imatrix 校准；KLD 0.1252、top-token 87.9%，明显差于 UD-IQ4_XS 的 0.0532 / 91.83%；MTP 是单独 sidecar |
| [Jfish123 Smart-16GB](https://huggingface.co/Jfish123/Qwen4-35B-A3B-Smart-16GB-GGUF) | UD-IQ2_XXS + IQ4_NL Engram | 权重 11.9 GB + 表 11.5 GB（表留盘/RAM） | 能，余量很大 | 实测 RTX 5080 16GB、128K 上下文、约 120 tok/s；但 2-bit，质量下降；本质是 Unsloth 权重 + 调好的参数 |
| [Jfish123 256K-16GB](https://huggingface.co/Jfish123/Qwen4-35B-A3B-256K-16GB-GGUF) | UD-IQ1_M + IQ4_NL Engram | 权重 10.8 GB + 表 11.5 GB | 能，余量很大 | 实测 16GB 卡 262K 上下文、约 89 tok/s、预填充约 3900 tok/s；1-bit 档，只适合要超长上下文 |
| 社区单文件 GGUF（[Heretic](https://huggingface.co/synthetic0x/Qwen4-35B-A3B-Heretic-GGUF)、Uncensored 等） | IQ2_M / IQ3_M | 22.4–25.8 GB 单文件 | 22GB 档勉强，25GB 档不行 | 未做 Engram 拆分，KV 余量小；属于衍生权重，来源/质量自担 |
| [Basalt NVFP4 pack](https://huggingface.co/kaushikvira/Qwen4-35B-A3B-nvfp4-basalt) | NVFP4 + 专家在 RAM | pack 42.2 GB，16GB 卡实测 13.7 GiB 驻留 | 5090 Laptop（Blackwell）理论可行，但要未合并 PR | 需 Basalt `qwen4-35b` 分支 + CUDA 13；16GB RTX 5060 Ti 实测 100–139 tok/s，24GB 应更宽松 |

结论：
- 想“能跑且质量最好”：仍是 **UD-IQ4_XS**。
- 想用“官方 GGUF、不要 Unsloth 双文件”：**ggml-org Q4_K_M** 可跑，但质量指标明显差一档，24GB 上 KV 余量也小。
- 想直接抄“超长上下文 / 16GB 配置”：Jfish123 两个仓是实测配置，代价是 1–2 bit。
- 截至今天没找到 ISTA-DASLab 的 Qwen4 量化；Ollama 虽已 Day-0 适配，但没查到公开的体积/速度表。

## 7. 24GB 启动示例（llama.cpp）

Qwen4 支持进入 llama.cpp 主线自 [#33626](https://github.com/ggml-org/llama.cpp/pull/33626) 起，请编译最新 master。

```bash
# 思考模式（写代码 / Agent 推荐）
./llama.cpp/build/bin/llama-server \
  -hf unsloth/Qwen4-35B-A3B-GGUF:UD-IQ4_XS \
  -ngl 999 -fa on --jinja -c 32768 \
  --load-mode mmap --lazy-mode on -ot per_layer_token_embd=CPU \
  --spec-type draft-mtp --spec-draft-n-max 2 \
  --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0.0
```

```bash
# 非思考模式
./llama.cpp/build/bin/llama-server \
  -hf unsloth/Qwen4-35B-A3B-GGUF:UD-IQ4_XS \
  -ngl 999 -fa on --jinja -c 32768 \
  --load-mode mmap --lazy-mode on -ot per_layer_token_embd=CPU \
  --reasoning off \
  --temp 0.7 --top-p 0.8 --top-k 20 --min-p 0.0 --presence-penalty 1.5
```

一键脚本：[`run-24gb.sh`](assets/run-24gb.sh) / [`run-24gb.ps1`](assets/run-24gb.ps1)，参数可用环境变量覆盖。实测请按 [`benchmarks/README.md`](assets/benchmarks-README.md) 的表格追加一行。

坑位提醒：
- 关思考要用顶层 `reasoning_effort` 或启动参数 `--reasoning off`，不要放进 `chat_template_kwargs`，会 500。
- 专家溢出到内存时把 `--spec-draft-n-max` 从 2 改回 1。
- 多轮 Agent 保持默认 high 思考档，low 单轮快但容易返工，总耗时更长。
- 长视频把 `video_preprocessor_config.json` 的 `longest_edge` 调到 469762048（约 224K 视频 token）；不需要识图可加 `--no-mmproj` 省显存。

## 8. 常见问题 / FAQ

**Q：`UD-IQ4_XS` 和 `UD-Q4_K_XL` 在 24GB 上选哪个？**
A：选 `UD-IQ4_XS`。它驻留 20.5 GB，能留约 3 GB 给 KV Cache 和视觉编码器；`UD-Q4_K_XL` 驻留 24.7 GB，已经超了，会挤压上下文。

**Q：传了 `{"chat_template_kwargs":{"reasoning_effort":"off"}}` 后 HTTP 500？**
A：这是嵌套字段冲突。改用顶层 `{"reasoning_effort":"off"}`，或启动参数 `--reasoning off`。

**Q：`verify: needs the profile-filled VRAM expert tier` / `no expert profile for qwen4exp-40x256` 是显存不够吗？**
A：不是。这是缺 expert profile，报错文案有误导性。Basalt 用 `--expert-profile` 指定 profile 文件即可（见 Basalt [issue #1264](https://github.com/jesdga95/basalt/issues/1264)）。

**Q：`fused_gr_read_multi: invalid arguments` 导致引擎退出？**
A：Qwen4 的 2048 宽非 Flash 形状，batch window 超过 8 行会触发。临时用 `--max-running 1`，等 Basalt PR #1262 / #1263 合并。

**Q：专家溢出到内存后 MTP 反而变慢？**
A：把 `--spec-draft-n-max` 从 2 改回 1；depth 3/4 更慢，官方实测 depth 2 是甜点。

**Q：24GB 能跑满 1M 上下文吗？**
A：GGUF 路线要把 Engram 放 SSD 并用 int8 KV，能否跑满取决于 RAM 和 SSD。官方 1M 数据是在 128GB 内存或多卡上测的；16GB 单卡的实测配置见 Jfish123 的 128K / 256K 仓。

**Q：RTX 3090 / 4090 能用 Basalt 吗？**
A：上游官方仍不能（仅 Blackwell sm_120，PR #1263 未合并）。社区已有 Ada sm_89 适配构建并在 RTX 4060 Ti 16GB 上实测（[issue #2](assets/community/rtx4060ti-16gb-basalt/README.md)），但 3090 / 4090 尚未见同构建验证；稳妥路线仍是 llama.cpp 或 Strata。

## 9. 更新记录 / Changelog

- 2026-12-04：初版。收录 Unsloth 21 档全量表、24GB 选档、MTP / Engram 说明、其他 24GB 量化来源、8 张 Unsloth 官方图表；仓库改名并加上中英切换、SEO 描述 / Topics / 别名表 / FAQ、基准记录模板与一键脚本。
- 2026-12-04：改版为「量化 × 硬件 × 引擎」综合实测库；新增 [BENCHMARKS.md](assets/BENCHMARKS.md) / [BENCHMARKS.en.md](assets/BENCHMARKS.en.md)，收录 RTX 3090 / 5090 / 5060 Ti、V100、Mac M5、MI355X、B200 上 llama.cpp / Basalt / Strata / FreeToken / TokenSpeed / SGLang / vLLM 的公开实测；仓库更名为 `qwen4-35b-a3b-benchmarks`。
- 2026-12-04：加入作者自测 RTX 5090 Laptop 24GB（llama.cpp b12973 + UD-IQ4_XS + MTP depth 1）：预填充 3,391–4,033 tok/s、解码最高 157.3 tok/s、MTP +22.5%、显存 20,960/24,463 MiB；含 8 张明暗自适应图表与原始数据链接。
- 2026-12-06：跨源补入 13 条实测（矩阵 18 → 31 行），新增 Strata 正式支持（0.2.26+）、seppia 单卡 1M 上下文、2×3090 三引擎横评、2014 Xeon 老卡对照、oMLX / LM Studio / RX 7600 等个人实测；新增「按你的硬件找方案」速查表，并修正 Strata 已从 PR 转为正式发布的过时结论。
- 2026-12-06：新增跨模型量化质量对比——Qwen4-35B-A3B / Qwen3.8-27B / Inkling-2-Mini / Qwen3.8-Flash-Next 的 Top-1 / KLD / 基准保持率曲线（Artificial Analysis 风格），含 4 张明暗自适应 SVG、离线交互探索器 `quality-explorer.html` 与双语 `QUALITY_COMPARISON.md`；明确跨发布方口径不可直接比较。
- 2026-12-06：新增「同测试绝对分数矩阵」——8 个同协议面板 / 66 个量化版本，横轴测试项、每版本一条连线；含离线交互探索器 `benchmark-matrix.html`、双语 `BENCHMARK_MATRIX.md`、16 张明暗 SVG。数据源含 ISTA GSQ-RCO 官方三项推理基准绝对分、Qwen4 官方四模型基准、KLX / LAMQ 个人仓库配对评测；逐条标注口径与争议。
- 2026-12-06：新增 [选型对决器 decision.html](assets/decision.html)——把"选哪个模型 / 量化档"变成可拍板结论：结论卡片置顶（为什么 24GB 选 Qwen4 Q4 而非 27B / Inkling / Flash-Next）、全景散点图（体积 × 估算可比分，24GB 竖线）、任意两档对决台与不等式判定。方法为 Qwen 官方 12 项同尺子基准 × 各家保真度，跨评测集方向性估算；数据源 `assets/decision/data.json`。
- 2026-12-06：决策器数据扩容 37→51 档 / 7 个真实机构面板（27B 增 ISTA/KLX/superalesha 三家共 18 档，Inkling 增 LAMQ/QUASAR 两家共 8 档），实心圆=主机构、菱形=补充机构，Qwen4 其它量化机构因无同协议逐档实测明确标注为缺口、不编造。新增静态全景图 `assets/decision/panorama.svg`（明暗两版）放在 README 顶部；清理首页 13 张旧对比图显示引用（图片文件仍保留，交互探索器继续用）。
- 2026-12-06：首页全景图（静态 SVG）右下角加**彩色图例**——按模型着色、8 条线（模型 × 量化机构）逐条列出，同色=同模型、实线=主机构/虚线=补充机构、括号标档数；图例从 data.json 的 panels 动态生成、按模型聚合排序。GitHub 首页 `<img>` 不执行 JS、无法悬停弹详情，故用图例代替；交互悬停仍在 `decision.html`。
- 2026-12-06：决策器全景图改为**双口径可切换**。口径 A（任务分保持率，拍板用）补入 27B 的 3 个 UD@ISTA 同协议复测档 → 51→54 档 / 8 面板，**四个模型都有 Unsloth 的线**。口径 B（Unsloth 同源 Top-1）新增切换：同一发布方、同一 Dynamic v3.1，用逐档 Top-1 一致率横比 Qwen4(21)/Flash-Next(10)/Inkling(9) 三条曲线；27B 官方逐档表仅为图片、只有零散锚点，明确标为缺口不编造。口径 B 为 token 级一致率、非能力保留率，不与口径 A 分数相减、不参与对决台。已联网核对 Unsloth 官方四模型页面逐档数据口径。
- 2026-12-06：首页精简——全景图解读压缩为一段（为什么选 Qwen4 + 大致水准），详情引导点 `decision.html`，并点明本仓主体是设备实测数据。全景图图例模型名改为完整可识别名（Flash → 千问3.8 Flash-Next、27B → 千问3.8-27B）。新增 `assets/decision/speed-by-hardware.svg`（中英 × 明暗四版）——从速查表提炼 18 个代表性设备 × 引擎组合的横向解码速度条图，按引擎着色，放在硬件速度表格上方；seppia 的 HumanEval 峰值已注明排除。
- 2026-12-06：新增 RTX Spark（MSI EdgeMesa 57.8→67.3）、DGX Spark（48.06/49.10，4 并发 140.9）、ASUS GX10（112.03）、Apple M1/M2/M3/M5、AMD PRO 395（92 / 82.1）与 R9700（191）等真实 Qwen4 量化数字，**全部并入原「硬件速度速查」表与同一张 `speed-by-hardware.svg`，按 tok/s 降序**，不再单设家用设备图 / 板块；删除代理基准图与 `unified-speed*.svg`。PRO 495 截至当日未找到公开单流数字，明确标注。
- 2026-12-06：顶部图右下角加仓库地址；因 SVG 在微信中不能正常分享，首页图片改用 **2 倍分辨率 PNG**（hero / 全景 / 速度图，中英 × 明暗共 8 张，新增生成器 `.workbuddy/tools/svg_to_png.py` 用 Edge 渲染），README 双语图片引用全部切到 `.png`；SVG 文件保留给交互页使用。全景图底部同时加高，避免图注压住 X 轴刻度。
- 2026-12-06：并入社区 PR #1（@2409324124）单张 RTX 3090 / llama.cpp b13023 实测：Q4_K_M + Q8_0 MTP 在 128K 输入下 MTP depth 2 把解码从 43.627 提到 70.068 tok/s（96 请求 / 32 组合原始 CSV 已存 `assets/community/rtx3090-llamacpp-b13023/`），矩阵 31→35 行。感谢贡献。
- 2026-12-07：决策器新增 **Qwen4-35B-A3B × ISTA-DASLab GSQ-RCO** 面板（4 档：IQ2_S / Q2_K_XL / IQ3_XXS / IQ3_S），Qwen4 首次有第二家独立机构的逐档质量实测。官方 AIME25/GPQA-D/LCB v6 + 任务均分相对 BF16：IQ3_XXS 保真度 99.60%（14.03GB On-GPU）、IQ3_S 99.27%（15.11GB），与 Unsloth 面板口径不同、只比形状不比绝对分。全景图/决策页/PNG 已同步重生成，54→58 档、8→9 面板。
- 2026-12-07：图表改为**双层配色，区分量化机构**：连线/点描边仍按模型着色（保留你原来的"按颜色认模型"），点的**填充色**按机构区分——**Unsloth 橙、GSQ-RCO 紫**、UD@ISTA 浅橙、KLX 蓝、superalesha 绿、LAMQ 青、QUASAR 粉；实心圆/虚线菱形仍表示主/补充机构。静态全景图（明暗 PNG/SVG）与 `decision.html` 的图例同步更新，Qwen4 的 Unsloth 和 GSQ 点不再混淆。
- 2026-12-07：并入社区 [issue #2](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/issues/2)（@zefstones）的单卡 **RTX 4060 Ti 16GB Ada `sm_89` + Basalt 0.5.7 社区适配构建 + UD-Q4_K_XL v3** 实测：8K 65.7 / 32K 58.6 / 128K 52.5 / 256K 46.9 / 512K 42.9 tok/s，Hybrid MTP JSON 114.3（depth3）、code 99.6（depth2）；512K SSD 会话恢复 233.89→17.54 s（单次），1M `q4_0` KV 实验 29.3–30.8 tok/s（需校验提示，非可靠性结论），另有 teacher-forced BF16 保真度。原始表格与限制入 `assets/community/rtx4060ti-16gb-basalt/`，矩阵 35→38 行；修正"Basalt 仅 Blackwell"的过时表述——**上游仍仅 sm_120，社区 Ada 构建已可用但 3090/4090 未验证**。

- 2026-12-07：完善贡献者署名——为 [PR #1](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/pull/1) 的 [@2409324124](https://github.com/2409324124) 与 [issue #2](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/issues/2) 的 [@zefstones](https://github.com/zefstones) 各补带真实文件改动的署名提交，并在各自资料目录加 `## Provenance` 溯源段。感谢两位贡献的单机实测。
- 2026-12-08：新增**三层分类实测矩阵**——每条数据打三个标签：**L1 硬件/显存**（档位×平台）、**L2 量化版本**（量化族×位宽）、**L3 引擎驱动**（引擎×MTP/DFlash2/MoE 缓存等技术），共 48 条。新增离线交互筛选页 `assets/matrix3d.html`（三维勾选联动、排序、只看作者/衍生）、静态总览图（明暗 PNG/SVG）、`assets/matrix3d/data.json` 唯一数据源；BENCHMARKS 双语矩阵每行加「三层标签」列。联网补入 9 条一手本地实测（N1–N9）：Jeena RTX 3060 12GB 37→71 tok/s、玩客笔记 RTX 3060/V100 16GB 消融、CyberQ RTX 5060 Ti MTP 深度对照、Mac mini M4 16GB、Splash+DFlash2 M5 Max、V100 32GB 3.4GB 起跑缓存曲线、混合精度定制量化等；衍生权重标 ⚠️ 单列不混排。
- 2026-12-08：README 顶部与 GitHub About 加入可直接使用的[在线「量化选型矩阵 4D」](https://models.specul.com/benchmark/matrix4d.html)——按基准任务 × 模型 × 显存档位 × 量化族 / 位宽 × 发布方口径逐层筛选，54 档估算分即时联动；跨口径结果只判方向。仓库内离线对应物为 `decision.html` 与 `matrix3d.html`。
- 2026-12-09：并入社区 [PR #3](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/pull/3)（@luckiday）RTX 4080 SUPER 16GB + 原生 Windows seppia v0.6.3 + DFlash2 实测：12 条短提示三轮中位端到端 100.03 / decode 127.50 tok/s，TTFT P50 219.6 ms；⚠️ 需释放主机内存、锁页上限 5,600 MiB，输入仅 32–736 token，非长上下文吞吐结论。矩阵 48→49、速查表与速度图同步，原始 CSV 入 `assets/community/rtx4080super-seppia/`。感谢贡献。
- 2026-12-09：收录 [Magnitude v0.3.20 官方开发者自测](https://magnitude.dev/benchmarks#qwen4)（Tom Greenwald 12-08 X 推文，已对官网一手表逐项核实）：RTX 5090 decode **710** / prefill 14,696 tok/s（3090 277、DGX Spark 162、M5/M4/M2 Pro 99/96/36）。⚠️ NVFP4 44GB 模型大于显存、专家从 SSD 流式读取、64K + 投机解码（DFlash2）+ 默认设置、数字取整；「近 3 倍」是对旧版纵向提速（241→710），**非引擎横比、非第三方、无质量指标，不可与驻留显存行混算**，不代表通用速度。BENCHMARKS 加 40–46 行、三层矩阵 49→56、速查表加两行；特殊口径按规则不进速度图。逐项照录表 + Methodology 见 `assets/community/magnitude-v0320-nvfp4/`。
- 2026-12-09：**硬件速查重做**——旧速度排行榜归档，首页换成 [硬件速查地图](assets/decision/hardware-map.png)：6 档位 × 6 引擎族覆盖矩阵 + 6 组同卡换引擎增益，seppia 峰值 / Magnitude SSD 流式 / 衍生权重标 ⚠ 且不进速度区间。速查表改为「档位路线速查 + 按档位分组的 37 行明细」，并新增 [交互式硬件速查](assets/hardware-guide.html)（点格子看全部 56 条，可按档位 / 引擎 / 量化 / 口径筛选）。
- 2026-12-09：**首页图表精简**——三层分类总览图与硬件速查地图在「硬件 × 引擎」维度重叠，故从首页顶部撤下图片引用，改为一段文字说明 + [离线交互矩阵](assets/matrix3d.html)入口；静态总览图移到 [BENCHMARKS](assets/BENCHMARKS.md) 顶部（文件保留）。首页逻辑链收敛为「选型全景 → 硬件速查地图 → 明细表」。
- 2026-12-09：**社区贡献在首页表格署名**——补入 [@2409324124（PR #1）](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/pull/1) 的 RTX 3090 / llama.cpp b13023 行（此前只在 changelog），并为三笔社区实测的来源列统一署 `@作者 · PR/issue · 实测`：[@zefstones（issue #2）](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/issues/2)、[@luckiday（PR #3）](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/pull/3)。表格下方加欢迎提 Issue/PR 的引导；明细 37→38 行。
- 2026-12-10：矩阵 56→**64 条**（47–54）：5090 Laptop 同机四引擎横评入速查（Strata 0.2.29 **265.0** / Basalt 0.7.2 NVFP4 **344.0** / Magnitude 0.3.23 137.0，作者自测，[BENCHMARKS §0.1](assets/BENCHMARKS.md)）；Basalt 72 组全矩阵 + 1M 上下文（§0.2，8 并发聚合 829.5 ⚠ 单列不混排）；AMD 官方 Day-0 HIP EP v0.5.4（Strix Halo 395 **109.5** DFlash2、Gorgon Halo PRO 495 **62.6**，补上 PRO 495 空缺）；gshell.dev 双 RTX 5060 Ti 三引擎（Strata 153 JSON）；Emerald v0.4.0 RTX Spark N1X（solo 代码 208–213）；llamaperf 4090 Kvark-Sparkle 衍生（380.0 ⚠）。硬件速查地图与交互页重生成 64 条，新引擎 HIP EP / Emerald 归入「其他引擎 / MLX」族，同卡换引擎增益新增 5090 Laptop 157.3→344.0（+119%，权重方案不同）；三层总览图加高容纳新引擎标签。
- 2026-12-12：矩阵 64→**74 条**（55–64）：radeon-arena AMD 三设备全引擎矩阵（R9700 单/双/四卡 Radiance IQ8R **187.4** 单流 / 945 @32 并发、SGLang RDNA4 **64.0**、W7900 Radiance **98.6**、Strix Halo **45.5**，55–59，榜单测法只测速度）；GPUwerk DGX Spark 一手（llama.cpp MTP **64.4** / vLLM FP8 **38.2**，60–61，⚠ 并发为聚合口径）；RTX 5090 桌面调优（HF blog Abdelkareem：stock 204.3 → 调优 **275.1** +34.6%，adaptive spec 809.8 / 1007.9，62）；dev.to 5090 一手（UD-Q4_K_M 8K **197–202**、250K 150.3，63）；llamaperf 5090 basalt（**512.9** 单流，8 并发聚合 1,258.5 ⚠ 不混排，64）。新引擎 Radiance / LexiEngine / Betelgeuse / Polystrata 登记进「其他引擎 / MLX」族；速查地图与交互页重生成 74 条。
- 2026-12-13：矩阵 74→**77 条**（65–67）：llamaperf 12-12 三条一手补入——M3 Ultra 96GB Inco Splash Q6_K+DFlash2（短上下文 **199.0**，262K–943K 长上下文 185.8/150.6/159.5/117.5，5/5 检索）；2× RTX Pro 4000 SFF Blackwell 70W Basalt NVFP4（**185.0** 平均，峰值 387，同硬件 Strata 84 / llama.cpp 71 对照）；RX 9070 XT 16GB Radiance 2.9.0 IQ5R-DF2（HumanEval+ **373.7** 平均 / 553.6 峰值，16 并发聚合 944.2，AIME 2025 93.33%）。图表与交互页重生成 77 条。
- 2026-12-13：矩阵 77→**80 条**（68–70）：新引擎 **Atomic Engine**（Atomic Chat 自研，PolyStrata fork，`AtomicBot-ai/atomic-engine`）入速查——官方基准 4070 Laptop 8GB **62.8** @2K / 5090 Laptop 24GB **158.6** @2K（vs llama.cpp 8GB/12GB 卡快 2.6–3.1×、24GB/32GB 卡快约 2×）；dev.to 3070 Ti 8GB 同文件换引擎 **70.4** vs Strata plain 51.22（1.4×，MTP 接受 ~98%）。另收录 Atomic Llama.cpp TurboQuant 分支（KV 缓存最多缩 4.3×）说明。图表与交互页重生成 80 条。
- 2026-12-13：矩阵 80→**88 条**（81–88）：又挖出 5 个真·独立新引擎入速查——**qwengine**（satellitedown C++20/CUDA，5090 DFlash2 **1,144.6** @coding-turn1，pp32768 峰值 1,448.7 ⚠ 代码峰值口径）、**NInfer-all**（iamwavecut，4090 UD-IQ4_XS+DFlash2 **378.3**，35 分钟持续负载零崩溃）、**tqLLM**（YTan2000，3090 峰值 514.1 / V100 提速 2.97× / 5060 Ti 1.40×，100% --exact parity）、**DankAttn**（Dankpaws Metal 4 从零引擎，M5 Ultra Burst 编辑峰值 **914.1**，⚠ 仅编辑已有文本提速）。引擎 28→32，全部归入「其他引擎 / MLX」族。图表与交互页重生成 88 条。
- 2026-12-14：矩阵 88→**92 条**（89–92）：12-13 Reddit 一手补入——Gauss8D 3060 12GB invram-run 2.13-bit（86.5，⚠ 极限量化）、Strix Halo 128GB Q8_0 llama.cpp Vulkan（42.0，同机对照 Flash-Next/27B）、Heretic v3 3080 10GB Strata（134.4，⚠ 衍生量化）、M5 Max 128GB oMLX+Splash UD-Q8_K_XL（~150）。新 runtime invram-run 入「其他引擎 / MLX」族。图表与交互页重生成 92 条。
- 2026-12-16：矩阵 92→**95 条**：PR #5 合并（93，Apple M1 Pro 16GB 衍生 2-bit Unbound + 自训 EnCode DFlash2，28.23→35.10 tok/s +24.3%，⚠ 衍生）+ 12-15 两条 llamaperf 一手（94 2× 5060 Ti Basalt NVFP4 TP2 315.5 tok/s，⚠ 单次 smoke；95 AMD MI50 32GB Strata Q6_K_XL 89.96，5 次中位数）。图表与交互页重生成 95 条。
- 2026-12-17：矩阵 95→**97 条**：12-16 两条 llamaperf 一手补入，均为 ⚠ 衍生权重——96 RTX 3060 12GB Basalt abliterated UD-Q4_K_XL（75.0，512K）；97 RTX 5090 Basalt Apex MXFP8（峰值 **776.9**，本仓 5090 单流最高，但为 BF16 MoE post-training 微调衍生模型，非官方原版权重；vs stock 多项基准提升但 IFEval/HumanEval+ 回退）。图表与交互页重生成 97 条。
- 2026-12-18：矩阵 97→**102 条**：12-17/18 五条一手入速查——9070 XT GSQ-RCO IQ3_XXS（171.3，自称 16GB 纪录，HumanEval+ 94.51%）；JetBrains 官方 Junie Local Strata fork（4070 SUPER 12GB **167** / 5070 Ti 16GB 324 / 3090 321，500K 上下文，质量 57/100 持平 FP8，⚠ early preview）；Google **LiteRT-LM** 新引擎单文件版（5080 Laptop Q2 125 / 4090 Q4 198，未启用 MTP）；W7900D 48GB MTP 对照（Q4_K_XL 101→137）。引擎 33→34（LiteRT-LM）。图表与交互页重生成 102 条。
- 2026-12-19：矩阵 102→**104 条**：12-18 两条 llamaperf 一手——103 9070 XT 16GB Strata v0.2.34 + DFlash2（**174.4** avg / 326 peak，Strata 峰值纪录；HE+ 92.68%，LCB v6 76.67%）；104 R9700 32GB Radiance Heretic v3（180.2，⚠ 衍生无审查）。图表与交互页重生成 104 条。
- 2026-12-19：矩阵 104→**106 条**：并入作者自测仓 `qwen4-35b-a3b-5090-laptop-24gb` 内容（全量原始档案存 `assets/community/author-5090-laptop/`）——105 Swift NVFP4 生产栈（xhigh 输出 token −41%、墙钟 −12%，⚠ 衍生底座）；106 Basalt 72 组矩阵 + 1M 满长（8 并发聚合 829.5、1M TTFT 117.6s）。★/47/48/49 源链接改指仓内档案。原仓已改名 `mistral-5-nano-nemochonk-95b-benchmarks` 并重建为 Mistral 5 Nano 基准仓。
- 2026-12-20：首页精简——撤下与首图口径重叠的「选型全景」静态图（`assets/decision/panorama.png`，图像文件保留），首图「量化后能跑多少分」成为唯一跨模型对比图；原图旁的「为什么选 Qwen4」论证并入首图下方，`decision.html` 改为文字入口。与 muse-glimmer 仓 12-19 的三步式精简对齐。
- 2026-12-20：首页首图说明精简——通用模板说明/超长算法段/冗长「为什么选」三段压为「读图指南 + 算法一句话 + 一句为什么选」，保留结论与 decision.html 入口，风格对齐 muse 仓。
- 2026-12-20：新增交互式首图 `assets/unified/local-quant/interactive.html`（三仓共用一套、各自内嵌本仓数据）——视图①六模型量化对比，点本仓主模型圆点进视图②逐档逐机构保真度选档，可按机构/位宽/体积/保真度筛选、选档表可排序；不同机构只比相对满血保持率。首页首图区文字再精简，静态图降为离线兜底。


- 2026-12-20：矩阵 106→**110 条**——新增四条社区一手实测：RTX 5060 Ti 16GB Strata Ultra vs Hybrid NVFP4 专家 A/B（prose 76.5→126.1、代码编辑 268.2；107–108）、RTX 4060 Ti 16GB PolyStrata Q4_K_M 512K 稳速（思考 129.2，488K 15/15 满分；109，⚠ 去审查衍生）、树莓派 5 + MI50 32GB RustingStrata（MTP 48.8 @0；110）。引擎 27→28（新增 RustingStrata）；社区档案 `assets/community/github-2026-12-20/`。

- 2026-12-20（五轮）：矩阵 110→**114 条**——新增 4 条社区一手：8GB 游戏本 Qwen4-8G-Turbo 峰值 186.67（114，⚠ 无审查衍生）、RX 9070 XT Strata HIP 151.0 / 预填 4,381（112，⚠ abliterated）、RTX 4090 审计 263.0 @128K / 242.7 @120K（113）、2×Tesla P100 q4e 156.3 / 4 并发 220（111）。引擎 28→29（q4e / Qwen4-8G-Turbo）。

## 10. 数据来源

- 2026-12-20 社区档案（107–110 原始记录与 caveat）：[assets/community/github-2026-12-20/README.md](assets/community/github-2026-12-20/README.md)
- 姊妹基准仓：[mistral-5-nano-nemochonk-95b-benchmarks](https://github.com/lifeidle/mistral-5-nano-nemochonk-95b-benchmarks) · [muse-glimmer-1.5-30b-benchmarks](https://github.com/lifeidle/muse-glimmer-1.5-30b-benchmarks) · [llm-quant-benchmarks](https://github.com/lifeidle/llm-quant-benchmarks) · [qwen4-27b-flash-air-forecast](https://github.com/lifeidle/qwen4-27b-flash-air-forecast)

- 项目文档：[项目总结](assets/PROJECT_SUMMARY.md) · [AI 交接文档](assets/HANDOFF.md)
- [Unsloth: Qwen4-35B-A3B 运行指南](https://unsloth.ai/docs/models/qwen4)（量化表、速度、MTP、Engram 换档、24GB 建议）
- [unsloth/Qwen4-35B-A3B-GGUF](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF)
- [Qwen/Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B)
- [ggml-org/Qwen4-35B-A3B-GGUF](https://huggingface.co/ggml-org/Qwen4-35B-A3B-GGUF)（官方 Q4_K_M / Q6_K / Q8_0 与 KLD 数据）
- [Jfish123 16GB 配置](https://huggingface.co/Jfish123/Qwen4-35B-A3B-Smart-16GB-GGUF) / [256K 配置](https://huggingface.co/Jfish123/Qwen4-35B-A3B-256K-16GB-GGUF)（实测启动参数）
- [sfumato-ai/seppia](https://github.com/sfumato-ai/seppia)（C++ 裸引擎，单张 24GiB 卡 1M 上下文）· [tonyd2wild](https://github.com/tonyd2wild/Qwen4-35B-A3B-RTX3090)（W4A16 + DFlash2）
- [llamaperf Qwen4 模型页](https://llamaperf.com/model/qwen4) · [Mykola Aleksandrov 5090 引擎横评](https://www.mykolaaleksandrov.dev/posts/2026/12/strata-vs-llamacpp-qwen4) · [2014 Xeon Strata vs llama.cpp](https://wpnews.pro/news/qwen4-on-a-2014-xeon-reaches-104-tokens-per-second-strata-against-llama-cpp)
- 质量对比数据源：[AtomicChat 27B](https://huggingface.co/AtomicChat/Qwen3.8-27B-GGUF) · [Bartowski+SINQ 27B](https://huggingface.co/Anbeeld/Qwen3.8-27B-GGUF-Bartowski-SINQ) · [QUASAR-QAT Inkling-2-Mini](https://huggingface.co/QUASAR-QAT/Inkling-2-Mini-GGUF) · [AtomicChat Inkling-2-Mini](https://huggingface.co/AtomicChat/Inkling-2-Mini-GGUF) · [Unsloth Flash-Next D3.1](https://www.unsloth.ai/docs/zh/ji-chu/dynamic-3.0-ggufs) · [ISTA GSQ-RCO](https://huggingface.co/pfeifferj/Qwen3.8-Flash-Next-GSQ-RCO-GGUF)
- [ISTA-DASLab Qwen4 GSQ-RCO](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF)（Qwen4 逐档质量实测：AIME25/GPQA-D/LCB v6，4 档）
- [@zefstones 的 RTX 4060 Ti 16GB Ada 实测](assets/community/rtx4060ti-16gb-basalt/README.md)（Basalt 0.5.7 社区 sm_89 构建 + UD-Q4_K_XL v3；[issue #2](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/issues/2)）
- 同测试分数矩阵数据源：[ISTA 27B GSQ-RCO](https://huggingface.co/ISTA-DASLab/Qwen3.8-27B-GSQ-RCO-GGUF) · [ISTA Flash-Next GSQ-RCO](https://huggingface.co/ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF) · [Unsloth 对 ISTA 的反驳](https://unsloth.ai/docs/models/qwen3.8.md) · [KLX 27B（个人仓库）](https://huggingface.co/KarLexAI/Qwen3.8-27B-GGUF) · [LAMQ Inkling 5.4GB（个人仓库）](https://huggingface.co/shinmegamiboson/Inkling-2-Mini-LookAtMyQuant-5.4GB) · [27B 300 任务 + Agentic 评测](https://vramcalculator.com/qwen-3-8-27b-quantization) · [GSQ-RCO 完整表格转载](https://eogee.com/article/226)
- 骨架/引擎状态：Strata 0.2.26+ 已正式支持；Basalt 仍是 [PR #1263](https://github.com/jesdga95/basalt/pull/1263)

> 数据核对时间：2026-12-04，2026-12-10 / 2026-12-12 增补。引擎和量化档更新很快，引用数字请以链接原文为准。⚠️ 峰值（短提示 + 块扩散草稿）不等于常规解码速度。

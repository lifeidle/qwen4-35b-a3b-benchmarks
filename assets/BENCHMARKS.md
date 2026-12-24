# Qwen4-35B-A3B 实测矩阵：量化 × 硬件 × 引擎

[English](BENCHMARKS.en.md) · 简体中文 · 返回 [中文 README](../README.zh.md) · [English](../README.md)

> 口径：所有数字均来自公开的 GitHub / Hugging Face 仓库、官方模型卡或社区实测，按来源原样记录，**不跨来源混算**。tok/s 越大越好；质量列保留原报告的准确率 / KLD / Top-1 / 一致性口径。
> 不同来源的提示词长度、KV 精度、思考档位、批处理大小都可能不同，比较时请看「条件」列。
> 想按硬件档位 / 引擎 / 量化筛选并点图看全部 106 条 → [交互式硬件速查](hardware-guide.html)；首页静态图见 [硬件速查地图](decision/hardware-map.png)。

> 每条实测同时打三个标签：**L1 硬件/显存 × L2 量化版本 × L3 引擎驱动技术**。静态总览（各标签覆盖条数）如下；按任意维度组合筛选请用 [离线交互矩阵](matrix3d.html)。

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="matrix3d/overview-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="matrix3d/overview.png">
  <img src="matrix3d/overview.png" alt="三层分类总览：硬件/显存 × 量化 × 引擎技术">
</picture>

## 0. 作者自测：RTX 5090 Laptop 24GB

> **本仓库作者实测**，数据来自 [lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB](https://github.com/lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB)。llama.cpp b12973，Windows x64 CUDA 13.5，UD-IQ4_XS，MTP depth 1，Q8 KV，32K 上下文，engram/PLE 表留在主机内存。每个场景一次运行，按原仓库说明误差约 ±5–10%。

| 场景 | Prompt tok | Completion tok | Prefill tok/s | Decode tok/s | 备注 |
| --- | ---: | ---: | ---: | ---: | --- |
| 短问答（冷） | 38 | 99 | 126.6 | 89.8 | draft 40/59 接受 |
| 短问答（热） | 30 | 31 | 50.6 | 84.2 | 输出太短，启动开销占比高 |
| Prompt 2K | 2,127 | 127 | 3,390.8 | 112.9 | 唯一前缀缓存未复用 |
| Prompt 8K | 8,275 | 14 | 4,032.7 | 79.5 | 输出仅 14 token，解码值偏低 |
| Prompt 16K | 16,438 | 128 | 4,008.7 | 90.9 | 3.4–4.0k 预填充稳定 |
| Prompt 29K | 30,059 | 128 | 3,765.7 | 96.3 | 长文档仍可用 |
| 代码 / reasoning off | 46 | 345 | 230.3 | 133.4 | — |
| 代码 / reasoning low | 45 | 398 | 193.0 | 148.6 | MTP 193/204 接受 |
| 代码 / reasoning high | 45 | 611 | 302.1 | **157.3** | 最佳，611 token / 4.05 s |
| 并发 1 / 2 / 4 | — | 158 / 283 / 444 | — | 聚合 122.7 / 146.5 / **156.3** | 单请求分别 139.6 / 95.0 / 55.3 tok/s |
| MTP 关 → 开（代码 low） | 45 | 307 → 398 | 82.5 → 193.0 | 121.3 → **148.6** | **+22.5%**，draft 接受率约 94.6% |
| 显存 | — | — | — | — | **20,960 / 24,463 MiB（85.7%）** |

关键结论：24GB 笔记本 5090 上**不需要把 30GB 全塞进显存**，把 20B 的 engram/PLE 查表留在主机 RAM 即可；UD-IQ4_XS 约 20.5GB 权重 + Q8 KV 占用 20.96GiB，还剩 3.5GiB 余量。预填充 2K–30K 稳定在 3.4–4.0k tok/s；代码/推理解码 133–157 tok/s；MTP 是同任务 +22.5%。

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="author/dark/prefill-by-length.svg">
  <source media="(prefers-color-scheme: light)" srcset="author/prefill-by-length.svg">
  <img src="author/prefill-by-length.svg" alt="Prefill by prompt length">
</picture>
*预填充：2K→30K 稳定 3.4–4.0k tok/s。*

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="author/dark/decode-by-scenario.svg">
  <source media="(prefers-color-scheme: light)" srcset="author/decode-by-scenario.svg">
  <img src="author/decode-by-scenario.svg" alt="Decode by scenario">
</picture>
*解码：代码/推理 133–157 tok/s，短问答因输出太短而偏低。*

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="author/dark/mtp-on-off.svg">
  <source media="(prefers-color-scheme: light)" srcset="author/mtp-on-off.svg">
  <img src="author/mtp-on-off.svg" alt="MTP on vs off">
</picture>
*MTP 开/关：同任务 121.3 → 148.6 tok/s（+22.5%）。*

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="author/dark/concurrency.svg">
  <source media="(prefers-color-scheme: light)" srcset="author/concurrency.svg">
  <img src="author/concurrency.svg" alt="Concurrency scaling">
</picture>
*并发：聚合吞吐 123→156 tok/s，但单请求变慢。*

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="author/dark/vram-budget.svg">
  <source media="(prefers-color-scheme: light)" srcset="author/vram-budget.svg">
  <img src="author/vram-budget.svg" alt="VRAM budget">
</picture>
*显存：20,960 / 24,463 MiB，engram 表留在主机内存。*

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="author/dark/quant-accuracy-vram.svg">
  <source media="(prefers-color-scheme: light)" srcset="author/quant-accuracy-vram.svg">
  <img src="author/quant-accuracy-vram.svg" alt="Quant accuracy vs VRAM">
</picture>
*量化选择依据：UD-IQ4_XS 95.2% 精度、20.5GB 权重。*

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="author/dark/engine-decision.svg">
  <source media="(prefers-color-scheme: light)" srcset="author/engine-decision.svg">
  <img src="author/engine-decision.svg" alt="Engine selection">
</picture>
*引擎选型：Strata 包专家几何不对齐、Basalt Windows 包缺转换工具，最终用官方 llama.cpp nightly。*

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="author/dark/public-benchmark-comparison.svg">
  <source media="(prefers-color-scheme: light)" srcset="author/public-benchmark-comparison.svg">
  <img src="author/public-benchmark-comparison.svg" alt="Public benchmark comparison">
</picture>
*与公开数字对比（硬件和方法不同，仅供参考）。*

**未测**：`--moe-cache-mib` 专家部分卸载、MTP depth 2/3、视觉 `mmproj`、64K+ 上下文、Q4 KV、多卡、正式质量基准（PPL / GSM8K / BFCL）。原始 JSON 与复现脚本见[来源仓库](https://github.com/lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB)。

### 0.1 2026-12-09 四引擎同机横评（同一台 5090 Laptop）

同一台机器、同一套 `run_bench.py` 与提示词，32K 上下文，单次运行。四个组合用的是**不同权重方案**，速度差异是「引擎 + 权重」的组合结果，不是纯引擎 A/B。

| 组合 | 权重 / 量化 | 代码·推理 high | 16K prefill | 4 并发聚合 | 峰值显存 |
| --- | --- | ---: | ---: | ---: | ---: |
| llama.cpp b12973 | Unsloth UD-IQ4_XS + MTP depth 1 | 157.3 | 4,009 | 156.3 | 20,960 MiB |
| **Strata 0.2.29** | 同目录 UD-IQ4_XS + MTP sidecar | 265.0 | 5,819 | 190.8 | 22,024 MiB |
| **Basalt 0.7.2** | calibrated NVFP4 + int8 dense + DFlash2 | **344.0**（off）/ 335.5（high） | **15,736** | **325.7** | 22,214 MiB |
| Magnitude 0.3.23 | NVFP4（专家 NVFP4 + Q8_0 核心）+ DFlash2 | 137.0 | 2,795 | 90.8 | 22,290 MiB |

选型结论：**换权重包选 Basalt（最快）；保留现有 UD-IQ4_XS 选 Strata；要最省事选 llama.cpp；本机不推荐 Magnitude**（官方估 ~192 tok/s 未复现）。质量上 Basalt NVFP4 在 417 段对话上 KLD 0.0711 / Top-1 93.67% / 代码 97.62% / 推理 97.79% / 聊天 91.36%——代码推理强、聊天多语言略弱。

### 0.2 2026-12-10 Basalt NVFP4 全矩阵（72 组 + 长上下文）

8 并发 × 9 档 spec = 72 组、每组 5 轮：

- **8 并发 / DFlash2 spec 6：聚合 829.5 tok/s**（5 轮范围 719.3–844.3）。⚠️ 这是 8 并发聚合吞吐，**不可与上表单流数字混排**。
- 单请求 / DFlash2 spec 8：聚合 374.4 tok/s；引擎内 decode 中位数 438.6。
- MTP 对照：单请求 315.8、8 并发 527.0，均低于 DFlash2。
- 长上下文：32K / 64K / 128K / 256K / 512K 全通过；**1,048,446 token 请求 TTFT 117.6s、prefill 8,912、decode 113.9 tok/s**。
- Basalt MXFP8 更接近 BF16（KLD 0.0390 / Top-1 95.37%）但 61.9GB，24GB 机器不实用。

完整矩阵表、稳定性指标与图表见[来源仓库 basalt-matrix.md](https://github.com/lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB/blob/main/docs/basalt-matrix.md)。

## 1. 矩阵总览

> **三层分类视角**：每条实测同时打三个标签——**L1 硬件/显存**（`硬件` 列 + 显存档位）、**L2 量化版本**（`量化` 列 + 位宽）、**L3 引擎驱动**（`引擎` 列 + MTP/DFlash2/MoE 缓存等技术）。表格末列给出机器可读标签；按任意维度筛选请用离线交互页 [matrix3d.html](matrix3d.html)，静态总览见 [overview.png](matrix3d/overview.png)。
> **2026-12-08 新增 9 条一手本地实测**（N1–N9）：RTX 3060 12GB / V100 16GB / V100 32GB 拆分曲线、RTX 5060 Ti 16GB MTP 深度对照、Mac mini M4 16GB、Splash + DFlash2、混合精度定制量化等；衍生权重已标 ⚠️，**不与官方原版权重混排比较**。
> **2026-12-09 新增 Magnitude v0.3.20 官方开发者自测 7 行**（40–46）：⚠️ 这一组是 **v0.3.20 对自己旧版的纵向提速**（媒体「近 3 倍」即出于此），非引擎横比；量化为 NVFP4 44GB、模型大于显存、专家从 SSD 流式读取、64K 上下文 + 投机解码 + 引擎默认设置，数字取整。**不可与其余「驻留显存 / 常规对话」行混算**，不代表 Qwen4-35B-A3B 在这些卡上的通用速度。原始数据与 Methodology 见 [社区表](community/magnitude-v0320-nvfp4/README.md)。
> **2026-12-10 新增 8 行**（47–54）：5090 Laptop 四引擎同机横评（Strata 0.2.29 / Basalt 0.7.2 NVFP4 / Magnitude 0.3.23，47–49，含 Basalt 72 组全矩阵与 1M 上下文）、AMD 官方 Day-0 HIP EP v0.5.4（Strix Halo 395 + Gorgon Halo PRO 495，50–51）、gshell.dev 双 RTX 5060 Ti 三引擎（52）、Emerald v0.4.0 RTX Spark N1X（53）、llamaperf 4090 Kvark-Sparkle 衍生（54，⚠️衍生）。5090 三行为作者自测同机横比，**829.5 是 8 并发聚合吞吐**，不可与单流混排。
> **2026-12-12 新增 10 行**（55–64）：radeon-arena AMD 三设备全引擎矩阵（R9700 单/双/四卡、W7900、Strix Halo；Radiance / SGLang RDNA4 / Strata / llama.cpp / vLLM，55–59，榜单测法 tg512，只测速度未测质量）、GPUwerk DGX Spark 一手实测（llama.cpp + vLLM，60–61）、RTX 5090 桌面调优（HF blog Abdelkareem，62）、dev.to 5090 一手（63）、llamaperf 5090 basalt 512.9（64，⚠ 8 并发聚合 1,258.5 单列不混排）。**55–59 与 60–61 的并发数字是聚合口径，勿与单流混排。**
> **2026-12-13 新增 3 行**（65–67）：llamaperf 12-12 一手补入——M3 Ultra 96GB Inco Splash（65）、2× RTX Pro 4000 SFF Blackwell Basalt（66）、RX 9070 XT 16GB Radiance（67，⚠ 16 并发聚合 944.2 单列不混排）。
> **2026-12-13 新增 3 行**（68–70）：新引擎 **Atomic Engine**（Atomic Chat 自研，PolyStrata fork）——官方基准 4070 Laptop 8GB / 5090 Laptop 24GB（68–69），dev.to 3070 Ti 8GB 同文件换引擎实测（70）。Atomic Engine 归入「其他引擎 / MLX」族。
> **2026-12-13 新增 8 行**（81–88）：再挖 5 个独立新引擎——qwengine（81/88，5090 NVFP4 DFlash2）、NInfer-all（82，4090）、tqLLM（83–85，3090/V100/5060 Ti）、DankAttn（86–87，M5 Ultra/M5 MBP）。qwengine 88 为长 prefill 峰值口径（⚠ 不混排），DankAttn 86 为编辑任务峰值（⚠ 仅编辑提速）。
> **2026-12-14 新增 4 行**（89–92）：12-13 Reddit 一手——Gauss8D 3060（89，⚠ 极限量化）、Strix Halo Q8_0（90）、Heretic v3 3080（91，⚠ 衍生量化）、M5 Max oMLX+Splash（92，⚠ 聚合口径）。
> **2026-12-16 新增 3 行**（93–95）：PR #5 Apple M1 Pro 16GB 衍生 2-bit（93，⚠ 衍生）；2× 5060 Ti Basalt NVFP4 TP2（94，⚠ 单次 smoke）；AMD MI50 32GB Strata（95）。
> **2026-12-17 新增 2 行**（96–97）：12-16 llamaperf 一手——3060 abliterated（96，⚠ 衍生）、5090 Apex MXFP8（97，⚠ 衍生微调模型，峰值 776.9）。
> **2026-12-18 新增 5 行**（98–102）：9070 XT GSQ-RCO（98）、JetBrains Junie Local Strata fork（99-100）、Google LiteRT-LM 新引擎（101）、W7900D MTP 对照（102）。
> **2026-12-19 新增 2 行**（103–104）：9070 XT + DFlash2 Strata 峰值纪录（103）、R9700 Heretic v3（104，⚠ 衍生）。
> **2026-12-19 新增 2 行**（105–106）：并入作者自测仓——Swift 生产栈（105，⚠ 衍生底座）、Basalt 72 组矩阵 + 1M（106）。原始档案见 `assets/community/author-5090-laptop/`。

| # | 硬件 | 引擎 | 量化 / 精度 | 上下文 | 解码 tok/s | 预填充 tok/s | 质量指标 | 显存 / 内存 | 三层标签 | 来源 |
| ---: | --- | --- | --- | ---: | --- | ---: | --- | --- | --- | --- |
| **★** | **RTX 5090 Laptop 24GB** | **llama.cpp b12973** | **UD-IQ4_XS + MTP depth 1，Q8 KV** | **32K** | **84–157（代码/推理 133–157）** | **3,391–4,033 @2K–16K；30K 3,766** | **MTP +22.5%，draft 接受约 94.6%** | **20,960 / 24,463 MiB（85.7%）** | L1:24GB·NVIDIA / L2:UD-IQ·4-bit / L3:llama.cpp·MTP·KV量化 | **[作者自测](https://github.com/lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB)** |
| 1 | B200 | llama.cpp | Unsloth UD-IQ4_XS | — | 172.3 (tg128) | 6,148 (pp4096) | 准确率 95.2%，KLD 0.0532，Top-1 91.83% | 驻留 20.5 GB | L1:服务器·服务器卡 / L2:UD-IQ·4-bit / L3:llama.cpp·基线 | [Unsloth 指南](https://unsloth.ai/docs/models/qwen4) |
| 2 | B200 | llama.cpp | Unsloth UD-Q4_K_XL | — | 167.3 | 7,533 | 95.0%，KLD 0.0375，Top-1 93.20% | 驻留 24.7 GB | L1:服务器·服务器卡 / L2:UD-Q·4-bit / L3:llama.cpp·基线 | [Unsloth 指南](https://unsloth.ai/docs/models/qwen4) |
| 3 | RTX 5090 32GB | llama.cpp | UD-Q4_K_XL + MTP | — | 224.0 code / 205.3 prose（无 draft 174.9 / 168.6） | — | depth 2 接受率 0.68 | 32 GB | L1:32GB·NVIDIA / L2:UD-Q·4-bit / L3:llama.cpp·MTP | [Unsloth 指南](https://unsloth.ai/docs/models/qwen4) |
| 4 | RTX 5090 32GB | Basalt | NVFP4 pack + MTP | 262K | 351 对话 / 439 结构化 / 298 散文（MTP 关 242） | 16,390 @16.7K | KLD 0.0196–0.0230，Top-1 95.2–95.7% | 全专家驻留 | L1:32GB·NVIDIA / L2:NVFP4·FP / L3:Basalt·MTP | [Basalt PR #1263](https://github.com/jesdga95/basalt/pull/1263) |
| 5 | RTX 5090 32GB | Basalt / llama.cpp | UD-Q4_K_M GGUF | 512 | 206.4 / 204.6；llama.cpp b12973 187.5 / 190.2，加 MTP 219.9 / 207.3 | — | 生成连贯，未跑质量套件 | 加载 21.4 GiB | L1:32GB·NVIDIA / L2:UD-Q·4-bit / L3:llama.cpp·Basalt·基线 | [Basalt PR #1258](https://github.com/jesdga95/basalt/pull/1258) |
| 6 | RTX 5060 Ti 16GB | Basalt | NVFP4 pack + MTP | — | 104 对话 / 139 结构化 / 100 散文 | — | 专家命中率 99.5% | 13.7 GiB 卡上 + 6.0 GiB RAM | L1:16GB·NVIDIA / L2:NVFP4·FP / L3:Basalt·MTP | [Basalt PR #1263](https://github.com/jesdga95/basalt/pull/1263) |
| 7 | RTX 3090 24GB | llama.cpp | UD-Q4_K_XL，F16 KV，draft-MTP，`-cmoe` 卸载 | 35K | 60.0 | — | xhigh 思考，opencode 中生成 | 24 GB | L1:24GB·NVIDIA / L2:UD-Q·4-bit / L3:llama.cpp·MTP·MoE缓存·KV量化 | [llamaperf 用户报告](https://llamaperf.com/report/61a14a43-e42d-4358-9f70-664768f3463a) |
| 8 | RTX 3090 24GB | llama.cpp b12973 | UD-IQ4_XS | 57,344 | 109.6 基线 / 147.6 原生 MTP | 2,371 / 2,179 | 96/96 greedy MTP 一致 | 24 GiB + 32 GiB DDR3 RAM | L1:24GB·NVIDIA / L2:UD-IQ·4-bit / L3:llama.cpp·MTP | [UnsignedChad/qwen4-freetoken-mtp](https://github.com/UnsignedChad/qwen4-freetoken-mtp) |
| 9 | RTX 3090 24GB | FreeToken 0.2.3 | UD-IQ4_XS + 外部 Q8_0 MTP 头 | 8K / 57K | 177.0 offload / **198.0 fused** | 148 / **3,678** | 96/96 greedy 一致，短提示接受 103/168 proposed | 同上 | L1:24GB·NVIDIA / L2:UD-IQ·4-bit / L3:FreeToken·MTP | [同上](https://github.com/UnsignedChad/qwen4-freetoken-mtp) |
| 10 | RTX 5080 16GB | llama.cpp | UD-IQ2_XXS + IQ4_NL Engram | 131K | ~120 | — | 2-bit，质量下降 | 11.9 GB 权重 + 11.5 GB 表在盘/RAM | L1:16GB·NVIDIA / L2:UD-IQ·2-bit / L3:llama.cpp·PLE卸载 | [Jfish123 Smart-16GB](https://huggingface.co/Jfish123/Qwen4-35B-A3B-Smart-16GB-GGUF) |
| 11 | RTX 5080 16GB | llama.cpp | UD-IQ1_M + IQ4_NL Engram | 262K | ~89 | ~3,900 | 1-bit 类，只为超长上下文 | 10.8 GB + 11.5 GB | L1:16GB·NVIDIA / L2:UD-IQ·1-bit / L3:llama.cpp·PLE卸载 | [Jfish123 256K-16GB](https://huggingface.co/Jfish123/Qwen4-35B-A3B-256K-16GB-GGUF) |
| 12 | 3× V100 16GB | Strata q4_lite | UD-Q4_K_M | 32K–1M | 100.6–104.3；1M 时 110–120 | 4K 2,550–2,626 / 16K 4,490–4,756 / 长提示 2,883 | needle 检索正确 | 48 GiB 总显存 | L1:48GB+·多卡 / L2:UD-Q·4-bit / L3:Strata·基线 | [Strata PR #7774](https://github.com/Niko1221/Strata/pull/7774) |
| 13 | 1× V100 16GB | Strata q4_lite | UD-Q4_K_M | 256K | 77.8 | 2,498–2,606 | — | 16 GiB | L1:16GB·NVIDIA / L2:UD-Q·4-bit / L3:Strata·基线 | [Strata PR #7774](https://github.com/Niko1221/Strata/pull/7774) |
| 14 | Mac M5 Ultra 96GB | Strata Metal | UD-IQ4_XS | 200K | ~150 无 draft；MTP 147 / 167 / 215 / 230 | 4,700 @200K | 200K 口令召回正确 | 23–26 GiB wired | L1:统一内存·Apple / L2:UD-IQ·4-bit / L3:Strata·基线 | [Strata PR #7774 评论](https://github.com/Niko1221/Strata/pull/7774#issuecomment-7400735313) |
| 15 | Mac M5 Max 128GB | MLX | Unsloth MLX 4-bit | 512 / 4,096 | 75 / 69 | 2,711 / 3,977 | KLD 0.0432，Top-1 92.80%，PPL +3.94% | 峰值 35.0 / 36.2 GB | L1:统一内存·Apple / L2:其他·4-bit / L3:MLX·基线 | [Unsloth 指南](https://unsloth.ai/docs/models/qwen4) |
| 16 | MI355X (gfx950) | TokenSpeed | AMD Quark MXFP4 + monokernel | 8K/1K | 673 / user（c1），TTFT 0.115 s | — | GSM8K 94.5%，batch16 TPOT 5.0→3.2 ms | 服务器级 | L1:服务器·AMD / L2:MXFP4·FP / L3:TokenSpeed·基线 | [TokenSpeed PR #4173](https://github.com/lightseekorg/tokenspeed/pull/4173) |
| 17 | MI355X | SGLang | BF16 + EAGLE monokernel | ISL 8192 / OSL 1024 | c1 494.3（+41.6%），c4 1,007.8（+11.1%） | — | P90 交互性 +22–28% | 服务器级 | L1:服务器·AMD / L2:BF16·FP / L3:SGLang·基线 | [sgl-amd PR #254](https://github.com/sgl-project/sgl-amd-mono/pull/254) |
| 18 | 2× B200 | vLLM Dynamo | FP8 recipe | 1M | 未公开吞吐 | — | 文本/图像/视频/工具调用均通过 | 2×B200 | L1:服务器·服务器卡 / L2:FP8·FP / L3:vLLM·基线 | [Dynamo PR #20058](https://github.com/ai-dynamo/dynamo/pull/20058) |
| 19 | RTX 4090D 24GB | Strata 0.2.27 q4_lite | Balanced 22.64GB + PLE-Q4 + MTP | 32K / int8 KV | 132–143 对话，**167.7 持续解码** | 1,572 / 1,581 / 1,490 @512/4K/16K | 专家驻留 ~97%；MTP +27.6–62.3%；3/3 needle | 25.45 / 25.76 GB | L1:24GB·NVIDIA / L2:其他·混合 / L3:Strata·MTP·PLE卸载 | [中文社区实测](https://mp.weixin.qq.com/s?__biz=MzAxNDMyODIzNA==&mid=2453330553&idx=1&sn=0d2a00ebe72030090615618856dbce3b) |
| 20 | RTX 5090 32GB | Strata 0.2.26 Ultra vs llama.cpp b12977 | `.strata` Ultra vs UD-Q4_K_XL | 256K | **157/133（Strata）** vs 62.8/57.7（llama） | 3,520/3,488（llama） vs 3,120/1,920（Strata） | 同机同 prompt，引擎体验对比；量化方案不同 | 128 GB RAM | L1:32GB·NVIDIA / L2:UD-Q·4-bit / L3:llama.cpp·Strata·基线 | [Mykola Aleksandrov](https://www.mykolaaleksandrov.dev/posts/2026/12/strata-vs-llamacpp-qwen4) |
| 21 | 2× RTX 3090 48GB | vLLM FP8 TP=2 + MTP3 | FP8 + FP8 KV | 262K | **202.8**（48K），192.7 @262K | **6,903**（48K），6,621 @262K | 无 MTP 掉到 ~113；4 slot | 46 GiB VRAM + 42 GiB RAM | L1:48GB+·多卡 / L2:FP8·FP / L3:vLLM·MTP·张量切分 | [llamaperf](https://llamaperf.com/report/ff85ada4-b70f-41a4-8570-09ee351b8923) |
| 22 | 2× RTX 3090 48GB | exllamav3/TabbyAPI | EXL3 5.13 bpw | 262K | 150.0（48K），138.5 全深度 | **7,333 / 6,975** | 同机对照第 21 行 | — | L1:48GB+·多卡 / L2:EXL3·FP / L3:exllamav3·基线 | [同上](https://llamaperf.com/report/ff85ada4-b70f-41a4-8570-09ee351b8923) |
| 23 | 2× RTX 3090 48GB | vLLM qwen4 + DFlash2 | Tech2wild W4A16 + FP8 PLE | 262K / 491K | 329.4 代码 / 152.2 散文 | — | NLL 0.979 vs FP8 参考 0.987；Top-1 92.7% | 12 GiB/卡 | L1:48GB+·多卡 / L2:W4A16·FP / L3:vLLM·DFlash2·PLE卸载 | [tonyd2wild](https://github.com/tonyd2wild/Qwen4-35B-A3B-RTX3090) |
| 24 | RTX 3090 24GB | inference.rs | UD-IQ4_XS | 128K | **141** → MTP2 189 → DFlash2 **265** | — | KLD 0.0652（R1 recipe 0.0610） | 128 GB DDR4 | L1:24GB·NVIDIA / L2:UD-IQ·4-bit / L3:inference.rs·基线 | [llamaperf](https://llamaperf.com/report/94929935-5e8d-4b59-9d07-98228a99f368) |
| 25 | RTX 4090 24GB | llama.cpp b12973 | UD-Q4_K_XL + MTP1 | 32K | 149.6（无 MTP 127.6） | 5,233 | agent 12/12；MTP 在 12GB 5070 上无收益 | 24 GB + 11.5GB engram RAM | L1:24GB·NVIDIA / L2:UD-Q·4-bit / L3:llama.cpp·MTP·PLE卸载 | [llamaperf](https://llamaperf.com/report/5e26a1ef-0321-4e6a-b057-3aef937a5cdf) |
| 26 | RTX 4090 / 3090 24GiB | seppia v0.5.0 | UD-IQ4_XS + DFlash2 + seal2 KV | 32K / 512K / **1M** | 峰值 **854.3**（4090 HumanEval）/ 598.3（3090）；470.0 实时对话 | 18,891 @4K（4090 fp8）；12,733 @512K（seal2） | 1M 上下文 23.0/22.4 GiB 装下；needle 2/2；854 是短提示峰值，不可与长上下文比 | 23.0 GiB | L1:24GB·NVIDIA / L2:UD-IQ·4-bit / L3:seppia·DFlash2·KV量化 | [sfumato-ai/seppia](https://github.com/sfumato-ai/seppia) |
| 27 | RTX 4070 12GB / 4070+3060 | Strata 0.2.26 vs llama.cpp b12974 | ggml-org Q4_K_M | 64K / 256K | **104**（Strata 单卡）vs 46.5（llama）；双卡 75 vs 21 | 248K prompt：Strata 93 s vs llama 4:49 | 2014 Xeon X99 + 128GB DDR3；Strata 2.9 J/token vs llama 4.5 | 40–52 GB RAM | L1:12GB·NVIDIA / L2:Q4_K·4-bit / L3:llama.cpp·Strata·基线 | [Gian Luca Bailo](https://wpnews.pro/news/qwen4-on-a-2014-xeon-reaches-104-tokens-per-second-strata-against-llama-cpp) |
| 28 | M5 Max 36GB | oMLX v0.8.5 | oQ4e + MTP | 1K / 16K | 127.0 @1K，峰值 149.5 @16K | 3,138 @4K | MTP 关 64.6；oQ3e 58.5 | 21.9–27.3 GB | L1:统一内存·Apple / L2:其他·4-bit / L3:oMLX·MLX·MTP | [RigBase/oMLX](https://getrigbase.com/builds/omlx-m5-max-32c-36gb-qwen4-35b-a3b-oq4e-mtp) |
| 29 | 2× RTX 3060 12GB | llama.cpp master | UD-IQ4_XS + q4_0 KV | 8K / 128K | 89.9 / 58.5 | 1,190 | 张量切分 85.9；4/40 层 offload 从 77 崩到 12 | 24 GB + 64 GB | L1:48GB+·多卡 / L2:UD-IQ·4-bit / L3:llama.cpp·KV量化·专家卸载·张量切分 | [llamaperf](https://llamaperf.com/report/6b8ef608-7fde-4a10-8a79-381994724334) |
| 30 | RTX 4090 24GB + 32GB RAM | LM Studio | UD-IQ4_XS，q8_0 KV，`--n-cpu-moe 6` | 165,888 | 67–84（中位 76） | — | 252K 输入（含图）TTFT 76.8 s；MTP 代码 74→93 | 24 GB | L1:24GB·NVIDIA / L2:UD-IQ·4-bit / L3:LM Studio·MTP·KV量化·专家卸载 | [llamaperf](https://llamaperf.com/report/c556d1bd-8f4a-486a-b8d0-8a9dac0b9224) |
| 31 | RX 7600 8GB + 60GB RAM | llama.cpp HIP | Q4_K_XL，q8_0 KV，`--n-cpu-moe 99` | 64K | 24–31 | 394（batch 2048） | 16K/33K/61K/130K 召回 4/4；TurboQuant KV 反慢 20% | 8 GB | L1:8GB·AMD / L2:Q4_K·4-bit / L3:llama.cpp·KV量化·专家卸载 | [llamaperf](https://llamaperf.com/report/443fac61-2aa9-4480-8975-6ae88be0daa5) |
| 32 | RTX 3090 24 GiB | llama.cpp b13023 CUDA 12.8 | ggml-org Q4_K_M，Q8_0 KV，`--n-cpu-moe 4`，MTP 关闭 | 131,072 | 43.627 | 2081.853 | 256 输出；TTFT 62994.079 ms | 21533 MiB（采样）/ 62 GiB RAM | L1:24GB·NVIDIA / L2:Q4_K·4-bit / L3:llama.cpp·MTP·KV量化·专家卸载 | [社区实测](community/rtx3090-llamacpp-b13023/README.md) |
| 33 | RTX 3090 24 GiB | llama.cpp b13023 CUDA 12.8 | ggml-org Q4_K_M，Q8_0 KV，`--n-cpu-moe 4`，MTP 1 | 131,072 | 66.846 | 1992.121 | 256 输出；TTFT 65830.922 ms；草稿接受率 83.21% | 23767 MiB（采样）/ 62 GiB RAM | L1:24GB·NVIDIA / L2:Q4_K·4-bit / L3:llama.cpp·MTP·KV量化·专家卸载 | [社区实测](community/rtx3090-llamacpp-b13023/README.md) |
| 34 | RTX 3090 24 GiB | llama.cpp b13023 CUDA 12.8 | ggml-org Q4_K_M，Q8_0 KV，`--n-cpu-moe 4`，MTP 2 | 131,072 | 70.068 | 1986.161 | 256 输出；TTFT 66027.581 ms；草稿接受率 65.16% | 23769 MiB（采样）/ 62 GiB RAM | L1:24GB·NVIDIA / L2:Q4_K·4-bit / L3:llama.cpp·MTP·KV量化·专家卸载 | [社区实测](community/rtx3090-llamacpp-b13023/README.md) |
| 35 | RTX 3090 24 GiB | llama.cpp b13023 CUDA 12.8 | ggml-org Q4_K_M，Q8_0 KV，`--n-cpu-moe 4`，MTP 3 | 131,072 | 60.058 | 1975.219 | 256 输出；TTFT 66395.007 ms；草稿接受率 47.77% | 23769 MiB（采样）/ 62 GiB RAM | L1:24GB·NVIDIA / L2:Q4_K·4-bit / L3:llama.cpp·MTP·KV量化·专家卸载 | [社区实测](community/rtx3090-llamacpp-b13023/README.md) |
| 36 | RTX 4060 Ti 16GB（Ada sm_89） | Basalt 0.5.7 社区 Ada 构建 | UD-Q4_K_XL v3（含 MTP drafter） | 8K/32K/128K/256K/512K | 65.7 @8K int8；58.6 @32K k8v4；52.5 @128K；46.9 @256K；42.9 @512K | 3,214 @8K；2,791 @32K；2,870 @128K；2,683 @256K；2,381.5 @512K | Hybrid MTP 8K：code 99.6（depth2）/ json 114.3（depth3）；512K SSD 会话恢复 233.89→17.54 s（单次） | 峰值 13,893 MiB + 32GB DDR5 RAM | L1:16GB·NVIDIA / L2:UD-Q·4-bit / L3:Basalt·MTP·SSD会话 | [社区 issue #2](community/rtx4060ti-16gb-basalt/README.md) |
| 37 | RTX 4060 Ti 16GB（Ada sm_89） | Basalt 0.5.7 社区 Ada 构建 | UD-Q4_K_XL v3，`q4_0` KV | 1,048K（实验） | 29.3–30.8 | 2,043–2,080 | 需短校验提示才 PASS；无提示曾失败；非 1M 可靠性结论 | 同上 | L1:16GB·NVIDIA / L2:UD-Q·4-bit / L3:Basalt·KV量化 | [社区 issue #2](community/rtx4060ti-16gb-basalt/README.md) |
| 38 | RTX 4060 Ti 16GB（Ada sm_89） | Basalt 0.5.7 社区 Ada 构建 | UD-Q4_K_XL v3，teacher-forced BF16 | — | — | — | KLD 0.068–0.082 / top-1 94.75–95.06%（短）；13–21K KLD 0.114–0.167 / top-1 88.54–89.58%；非"保留智能百分比" | — | L1:16GB·NVIDIA / L2:UD-Q·4-bit / L3:Basalt·基线 | [社区 issue #2](community/rtx4060ti-16gb-basalt/README.md) |
| 39 | RTX 4080 SUPER 16GB | Seppia v0.6.3（Windows 原生） | UD-IQ4_XS + Seal2 + DFlash2；锁页上限 5,600 MiB | 配置 8,192；实测输入 32–736 | 127.50 | 949（短提示） | 三轮端到端中位 100.03 tok/s；首 token P50 219.6 ms；需释放主机内存 | 32 GB RAM；显存峰值 — | L1:16GB·NVIDIA / L2:UD-IQ·4-bit / L3:seppia·DFlash2·MoE缓存 | [社区实测](community/rtx4080super-seppia/README.md) |
| 40 | RTX 5090 32GB + 64GB RAM | Magnitude v0.3.20（开发者自测） | NVFP4（RadixArk ModelOpt）44GB，专家 SSD 流式 | 64K + 投机解码 | **710**（旧版 241，纵向 +195%） | 14,696 | ⚠️开发者自测、非第三方；v0.3.20 对旧版纵向提速，**非引擎横比**；PCIe 5.0 SSD 流式，不可与驻留显存行混算 | 32GB 显存 + 64GB RAM + SSD | L1:32GB·NVIDIA / L2:NVFP4·FP / L3:Magnitude·DFlash2·SSD流式·投机解码 | [官方 benchmark](community/magnitude-v0320-nvfp4/README.md) |
| 41 | RTX 3090 24GB + 64GB RAM | Magnitude v0.3.20（开发者自测） | NVFP4（RadixArk ModelOpt）44GB，专家 SSD 流式 | 64K + 投机解码 | 277（旧版 88，纵向 +214%） | 4,294 | ⚠️同上口径；PCIe 4.0 SSD 流式，非第三方、非横比 | 24GB 显存 + 64GB RAM + SSD | L1:24GB·NVIDIA / L2:NVFP4·FP / L3:Magnitude·DFlash2·SSD流式·投机解码 | [官方 benchmark](community/magnitude-v0320-nvfp4/README.md) |
| 42 | DGX Spark 128GB | Magnitude v0.3.20（开发者自测） | NVFP4（RadixArk ModelOpt）44GB，专家 SSD 流式 | 64K + 投机解码 | 162（旧版 73，纵向 +122%） | 3,477 | ⚠️同上口径；统一内存 + 内置 SSD 流式，非第三方、非横比 | 128GB 统一内存 + SSD | L1:统一内存·NVIDIA / L2:NVFP4·FP / L3:Magnitude·DFlash2·SSD流式·投机解码 | [官方 benchmark](community/magnitude-v0320-nvfp4/README.md) |
| 43 | Mac mini M5 Pro 48GB | Magnitude v0.3.20（开发者自测） | NVFP4（RadixArk ModelOpt）44GB，专家 SSD 流式 | 64K + 投机解码 | 99（旧版 75，纵向 +31%） | 2,176 | ⚠️同上口径；统一内存 + 内置 SSD 流式，非第三方、非横比 | 48GB 统一内存 + SSD | L1:统一内存·Apple / L2:NVFP4·FP / L3:Magnitude·DFlash2·SSD流式·投机解码 | [官方 benchmark](community/magnitude-v0320-nvfp4/README.md) |
| 44 | Mac mini M4 Pro 48GB | Magnitude v0.3.20（开发者自测） | NVFP4（RadixArk ModelOpt）44GB，专家 SSD 流式 | 64K + 投机解码 | 96（旧版 62，纵向 +55%） | 922 | ⚠️同上口径；统一内存 + 内置 SSD 流式，非第三方、非横比 | 48GB 统一内存 + SSD | L1:统一内存·Apple / L2:NVFP4·FP / L3:Magnitude·DFlash2·SSD流式·投机解码 | [官方 benchmark](community/magnitude-v0320-nvfp4/README.md) |
| 45 | RTX 3060 12GB + 32GB RAM | Magnitude v0.3.20（开发者自测） | NVFP4（RadixArk ModelOpt）44GB，专家 SSD 流式 | 64K + 投机解码 | 77（旧版 46，纵向 +67%） | 1,788 | ⚠️同上口径；PCIe 3.0 SSD 流式，非第三方、非横比 | 12GB 显存 + 32GB RAM + SSD | L1:12GB·NVIDIA / L2:NVFP4·FP / L3:Magnitude·DFlash2·SSD流式·投机解码 | [官方 benchmark](community/magnitude-v0320-nvfp4/README.md) |
| 46 | Mac mini M2 Pro 32GB | Magnitude v0.3.16（开发者自测，旧版） | NVFP4（RadixArk ModelOpt）44GB，专家 SSD 流式 | 64K + 投机解码 | 36 | 531 | ⚠️唯一 v0.3.16 条目，不与 v0.3.20 混比；统一内存 + 内置 SSD 流式，非第三方 | 32GB 统一内存 + SSD | L1:统一内存·Apple / L2:NVFP4·FP / L3:Magnitude·DFlash2·SSD流式·投机解码 | [官方 benchmark](community/magnitude-v0320-nvfp4/README.md) |
| N1 | RTX 3060 12GB + i5-14600K + 32GB RAM | llama.cpp master | UD-IQ2_XXS（权重 11.9GB，Engram 留 SSD） | 262K 无衰减 / 500K 可用 / 1M 可启动但变慢 | 37 → 60（MoE缓存）→ ~71（KV q8_0/q4_0 + MTP n=1） | — | 个人 54 题测试集表现优于此前所有本地模型；agent 任务可用 | 12GB 显存 + 32GB RAM | L1:12GB·NVIDIA / L2:UD-IQ·2-bit / L3:llama.cpp·MTP·MoE缓存·KV量化 | [Jeena 个人博客（2026-12-05）](https://jeena.net/qwen4-35b-a3b) |
| N2 | RTX 3060 12GB + Ryzen 7 3700X + 96GB DDR4 | llama.cpp b12973 CUDA 12.4 | UD-Q4_K_M + MTP Q8_0（下载 37.19GB，跳过 21.76GB Engram） | 128K（120K 长文 needle 6/6 全中） | 16.04（默认）→ 28.08（Q8 KV）→ 40.49（n-max2 + b1024 + cache5120）；32K 41.70；256K 21.21 | 447.9 @120K 长文；12/16GB 卡显存 34–35（无缓存） | 120K needle 6/6；冷启动读盘 87s；系统内存峰值 25–38GB | 12,066 MiB 峰值 + 25–38GB 系统内存（建议 48GB+） | L1:12GB·NVIDIA / L2:UD-Q·4-bit / L3:llama.cpp·MTP·MoE缓存·KV量化 | [玩客笔记（2026-12-04）](https://blog.757688.xyz/qwen4-35b-a3b-local-test-rtx-3060-12gb-40-tps-guide) |
| N3 | Tesla V100-SXM2-16GB（HBM2 900GB/s）+ Ryzen 7 3700X + 96GB DDR4 | llama.cpp b12973 CUDA 12.4 | UD-Q4_K_M + MTP Q8_0 | 128K / 256K | 128K 69.47（cache 7424MiB）；256K 55.20（cache 4608MiB） | 97.01 短提示（128K）；59.42（256K） | MTP 接受率 52–54%；1024 生成预算全用于思考；满长文检索 not_run | 15,531 / 15,901 MiB 峰值 + 30.3 / 29.9GB 系统内存 | L1:16GB·NVIDIA / L2:UD-Q·4-bit / L3:llama.cpp·MTP·MoE缓存·KV量化 | [玩客笔记（2026-12-04）](https://blog.757688.xyz/qwen4-35b-a3b-local-test-rtx-3060-12gb-40-tps-guide) |
| N4 | RTX 5060 Ti 16GB + 128GB RAM（驱动 621.47） | llama.cpp b12977 CUDA 13.5 | ggml-org Q4_K_M（36GB），f16 KV，--n-cpu-moe 26 | 128K（needle 9/9） | 43 基线 → 48–51（MTP n=1，+26%）；草稿 n=3 掉到 31–34（接受率仅 37%） | 523 @6K；696 @23K；128K 取针总耗时 219–221s（约 582 tok/s） | 工具 JSON 格式 10/10；思考 token 273 vs 前代 2292（-88%）；繁中有简体泄漏 | 15,500 MiB 显存 + 18–26GB 系统内存工作集 | L1:16GB·NVIDIA / L2:Q4_K·4-bit / L3:llama.cpp·MTP·PLE卸载·专家卸载 | [CyberQ（2026-12-04）](https://cyberq.tw/2026/12/04/qwen4-35b-a3b-real-world-test-16gb) |
| N5 | Mac mini M4 16GB 统一内存（macOS 27.0.1, Metal 4） | llama.cpp v1.1.1（编译安装，brew 仅 1.1.0） | UD-IQ2_XXS（23.4GB，Engram 表留 SSD mmap） | 16K（15326 tokens 成功）；超限静默截断 | 29–31（中位 31.0）；长上下文 30.5 | 309–346 @0.7K–6K；297.7 @15K | 20 次请求 0 错误；质量 10 项全过；峰值 swap 6.2GB，内存可用仅 7% | 峰值 wired 12.8GB + swap 6.2GB | L1:统一内存·Apple / L2:UD-IQ·2-bit / L3:llama.cpp·PLE卸载·KV量化 | [天海沙（2026-12-05）](https://www.cnblogs.com/zhaolongisme/p/23881942) |
| N6 | MacBook Pro M5 Max 128GB（Metal，40GB 内存上限） | Splash 1.7.6 + DFlash2 草稿 | Heretic Q6_K（51GB，无审查衍生权重） | 50 万（SSD 会话持久化；128K 另测） | 193–213（Splash bf16 缓存）；llama.cpp + MTP 95–116 | 短题 ~4,500；8.5 万 token ~3,900 | 4 道写码题 3 合格 1 基本可用；llama.cpp 同分但内存从 34.9 涨到 49.1GB；SSD 读回 1.1s vs 重算 21.8s | 锁 40GB（实测 33–36GB） | ⚠️衍生 · L1:统一内存·Apple / L2:其他·6-bit / L3:Splash·DFlash2·PLE卸载·SSD会话 | [人生攻略研究所（2026-12-04）](https://lifecheatslab.com/qwen4-35b-uncensored-mac-local-test) |
| N7 | V100 32GB（Xeon W-2155, DDR4-2666） | llama.cpp | UD-Q4_K_XL（固定占 3.4GB，专家留 RAM，缓存 0/4/8/12/16/24GB） | 12K（8K prompt 读 347–2134 tok/s） | 无缓存 34 → 4GB 41 → 8GB 52 → 16GB 64 → 24GB 65；全放显存 75；+草稿头 98–113 | 8K prompt 等待 24s→4s（347–2134 tok/s） | 显存换速度的完整曲线；系统 RAM 32GB（专家 20.4GB + 查找表 10.7GB） | 3.4GB（无缓存）→ 23.9GB（全放 + 草稿） | L1:32GB·NVIDIA / L2:UD-Q·4-bit / L3:llama.cpp·MTP·MoE缓存·KV量化 | [Reddit r/LocalLLaMA（2026-12-04）](https://www.reddit.com/r/LocalLLaMA/comments/1ycnndz/qwen435ba3b_4bit_needs_only_34_gb_of_vram_34_toks/) |
| N8 | RTX 4090 24GB（单卡） | llama.cpp | DP-20GB-RTX4090-PLE-CPU（敏感感知混合精度，衍生权重） | 16K | Q4_K_M CUDA smoke test 191.0（提示 159.7） | — | WikiText-2 PPL 6.4624 / OOD PPL 2.2102 / KL 0.017159；20.49GiB 显存 + 10.7GiB RAM 查表，优于 28.4GiB IQ4_XS | 20.49 GiB + 10.7 GiB RAM（查表） | ⚠️衍生 · L1:24GB·NVIDIA / L2:混合·混合 / L3:llama.cpp·PLE卸载·专家卸载 | [master-is-six HF（2026-12-04）](https://huggingface.co/master-is-six/Qwen4-35B-A3B-Uncensored-GGUF) |
| N9 | AMD Ryzen AI Max+ 395 128GB 共享内存 | llama.cpp | UD-Q4_K_M | 1M | 42.56 平均 / 峰值 ~49；TTFT 0.2–0.3s | — | 1M 上下文下可读；单条视频转述，未独立复核 | 128GB 共享内存（64+64） | L1:统一内存·AMD / L2:UD-Q·4-bit / L3:llama.cpp·KV量化 | [AIPick 转述视频（2026-12-04）](https://aipick.news/items/iu5ghbnaizv4ld6mroteqvacj) |
| 47 | RTX 5090 Laptop 24GB | Strata 0.2.29 + q4-lite 0.1.77 | 同目录 Unsloth UD-IQ4_XS + MTP sidecar | 32K | 84–265（代码/推理 high 265.0；off 258.7） | 4,960–5,926 @2K–30K | 同机四引擎横评「不换权重的最优选」；短问热启动 214.4（输出仅 23–31 token，噪声大） | 22,024 MiB 峰值；原始 GGUF 目录无转换 | L1:24GB·NVIDIA / L2:UD-IQ·4-bit / L3:Strata·MTP | [作者自测](https://github.com/lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB/blob/main/docs/engine-benchmarks.md) |
| 48 | RTX 5090 Laptop 24GB | Basalt 0.7.2 | calibrated NVFP4 + int8 dense + DFlash2 | 32K / 1M | 163–344（代码/推理 off 344.0；4 并发聚合 325.7；8 并发 spec6 聚合 829.5） | 8,549–15,736 @2K–30K | 417 段对话 KLD 0.0711 / Top-1 93.67% / 代码 97.62% / 推理 97.79% / 聊天 91.36%；1M token 请求通过（TTFT 117.6s / decode 113.9） | 22,214 MiB 峰值；19.1GB GPU + 10.7GB PLE 在 RAM | L1:24GB·NVIDIA / L2:NVFP4·FP / L3:Basalt·DFlash2 | [作者自测](https://github.com/lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB/blob/main/docs/basalt-matrix.md) |
| 49 | RTX 5090 Laptop 24GB | Magnitude 0.3.23 | NVFP4（专家 NVFP4 + Q8_0 核心）+ DFlash2 | 32K | 58–137（代码/推理 high 137.0；4 并发聚合 90.8） | 1,331–3,566 @2K–30K | ⚠️官方估算 ~192 tok/s 未在本机复现；GSM8K 98.5% / AIME 2025 88.33%（RadixArk 上游口径）；本机不推荐 | 22,290 MiB 峰值；22.1GB shard1 + 21.8GB shard2 | L1:24GB·NVIDIA / L2:NVFP4·FP / L3:Magnitude·DFlash2 | [作者自测](https://github.com/lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB/blob/main/docs/engine-benchmarks.md) |
| 50 | AMD Ryzen AI Max+ 395（Strix Halo）128GB 共享内存 | HIP EP v0.5.4（ONNX Runtime / FastFlow） | amd INT4（`amd/Qwen4-35B-A3B-fp16-ve-fp16-int4-rtn-gs32`，19GB n-gram 表留磁盘） | 16K（32K TTFT 另测） | 63.8 plain / 95.9 MTP / **109.5 DFlash2**（thinking off 101.27） | 32K TTFT 14.54s；16K TTFT 7.13s（含图 9.2s） | Day-0 支持；草稿器 RadixArk/Qwen4-35B-A3B-Dflash2；GPU 峰值 21–24GB + CPU ~1.2GB | GPU 21–24GB + CPU ~1.2GB | L1:统一内存·AMD / L2:INT4·4-bit / L3:HIP EP·DFlash2·MTP | [AMD 官方 Day-0 文章（2026-12-09）](https://www.amd.com/en/developer/resources/technical-articles/2026/day-0-qwen4-35b-a3b-on-amd-ryzen-ai-max.html) |
| 51 | AMD Ryzen AI Max+ PRO 495（Gorgon Halo）192GB | HIP EP v0.5.4 | 同 amd INT4 包 | 16K | 62.6 @16K | TTFT 0.82s @2K / 6.29s @16K | 补上此前「PRO 495 无公开单流数字」的空缺；与 395 同包同引擎 | 192GB 共享内存 | L1:统一内存·AMD / L2:INT4·4-bit / L3:HIP EP·基线 | [AMD 官方 Day-0 文章（2026-12-09）](https://www.amd.com/en/developer/resources/technical-articles/2026/day-0-qwen4-35b-a3b-on-amd-ryzen-ai-max.html) |
| 52 | 2× RTX 5060 Ti 16GB（32GB 总显存） | llama.cpp / vLLM / Strata | llama.cpp 张量切分 + MTP1；对照 vLLM NVFP4 / Strata | 233K–524K（Strata） | llama.cpp 123/135；vLLM NVFP4 103/147；Strata 107/153（散文/JSON） | 233K prompt：Strata 38s / vLLM 49s；524K 窗口 421K prompt 78s | vLLM day-0 recipe 在 2×16GB 放不下（KV 固定大小 + prefill 缩到 512）；agent 任务与前代最佳持平 | 2× 16GB | L1:48GB+·多卡 / L2:NVFP4·FP / L3:llama.cpp·vLLM·Strata·MTP·张量切分 | [gshell.dev 作者自测（2026-12-05）](https://gshell.dev/blog/qwen4-35b-rtx-5060-ti/) |
| 53 | RTX Spark N1X（Windows on Arm，64GB） | Emerald v0.4.0 | Emerald 专用构建（CUDA 13 / sm_121） | 262K | solo 代码 208–213 / 散文 98–109；4 并发代码聚合 369–386；混合 185–193 | ~7,100 @70K（9.9s）；~6,500 @193K（29–30s）；缓存后续 0.17s 启动 | 47–50W GPU / 0.13 J/tok；多 agent 压测 201 tok/s 零专家驱逐；Qwen3.8-27B 同引擎 solo 89–90 | 64GB 统一内存，100% Blackwell GPU | L1:统一内存·NVIDIA / L2:其他·混合 / L3:Emerald·2-bit screened verify | [NVIDIA 开发者论坛发布帖（2026-12-05）](https://forums.developer.nvidia.com/t/391223) |
| 54 | RTX 4090 24GB（单卡） | Strata（qwen4-opt 分支） | ⚠️衍生：Kvark-Sparkle-2.0 推理压缩微调 + IQ4_XS graft | 128K | 380.0 单流（thinking off，512 输出）；TTFT ~4.8s @10K | — | ⚠️衍生微调：median thinking token -47%，AIME 精度略降；Reddit 用户报告经 llamaperf 收录 | 24GB；int8 KV | ⚠️衍生 · L1:24GB·NVIDIA / L2:其他·4-bit / L3:Strata·MTP | [llamaperf 用户报告（2026-12-06）](https://llamaperf.com/report/b89df61f-6e41-46b0-98f7-262d41b67132) |
| 55 | AMD Radeon AI PRO R9700 32GB ×2 | Radiance（官方镜像，TP2） | IQ8R（8 位，含 DFlash2 草稿包）+ int8 KV | 512 提示 / 128 生成（榜单） | 187.4 单流 / 945 @32 并发（榜单）；真实任务关投机 184.6 / 开 346.5 | — | 只测速度未测质量；DFlash2 开启组未进榜单（重复提示会高估采纳）；代码/SQL 单请求 449–485 | TP2 双卡 | L1:32GB·AMD / L2:其他·8-bit / L3:Radiance·DFlash2 | [radeon-arena 榜单测法（2026-12-11）](https://radeon-arena.com/zh/blog/model-qwen4-35b-a3b) |
| 56 | AMD Radeon AI PRO R9700 32GB ×1 | llama.cpp（Qwen4 支持后，提交 59b7165） | UD-Q4_K_M（n-gram 表留主机内存，进显存权重 22.0 GiB） | 512 提示 / 128 生成（榜单） | 57.0 单流 / 209 @32 并发（榜单）；MTP 开 94.8（真实任务）但 32 并发降到 246 | — | 只测速度未测质量；llama.cpp 投机解码只帮单用户，并发高反而慢；Q8_0 四卡 50.8 / 176 | 单卡 22.0 GiB + 主机内存查表 | L1:32GB·AMD / L2:UD-Q·4-bit / L3:llama.cpp·MTP·PLE卸载 | [radeon-arena 榜单测法（2026-12-11）](https://radeon-arena.com/zh/blog/model-qwen4-35b-a3b) |
| 57 | AMD Radeon AI PRO R9700 32GB ×2 | SGLang RDNA4 社区版（TP2） | 官方 FP8 权重 | 512 提示 / 128 生成（榜单） | 64.0 单流 / 365 @32 并发 | — | 只测速度未测质量；与 Radiance / llama.cpp 不同机不同权重，只能看大概；MTP 开 91.2 但 32 并发降到 371 | TP2 双卡 | L1:32GB·AMD / L2:FP8·FP / L3:SGLang·MTP | [radeon-arena 榜单测法（2026-12-11）](https://radeon-arena.com/zh/blog/model-qwen4-35b-a3b) |
| 58 | AMD Radeon PRO W7900 48GB ×1 | Radiance 单卡 | IQ4R-V4（4 位，n-gram 表放硬盘） | 512 提示 / 128 生成（榜单） | 98.6 单流 / 520 @32 并发（榜单）；DFlash2 开 192.7（真实任务，草稿 3 个，采纳 55%） | — | 只测速度未测质量；DFlash2 需 KV 改 bf16 且并发上限 32→16；llama.cpp UD-Q4_K_M 53.8 / 211 对照 | 单卡（n-gram 表在 SSD） | L1:48GB+·AMD / L2:其他·4-bit / L3:Radiance·DFlash2·PLE卸载 | [radeon-arena 榜单测法（2026-12-11）](https://radeon-arena.com/zh/blog/model-qwen4-35b-a3b) |
| 59 | AMD Strix Halo（Ryzen AI Max+ 395 同档 iGPU） | Radiance（需 RADIANCE_HC_WRITE_READ=0） | IQ4R-V4（4 位） | 512 提示 / 128 生成（榜单） | 45.5 单流 / 218 @32 并发（榜单）；llama.cpp UD-Q4_K_M 35.2 / 129 对照 | — | 只测速度未测质量；DFlash2 默认设置可加载但采纳仅 33%，16 并发反而变慢 | 128GB 共享内存 | L1:统一内存·AMD / L2:其他·4-bit / L3:Radiance·DFlash2 | [radeon-arena 榜单测法（2026-12-11）](https://radeon-arena.com/zh/blog/model-qwen4-35b-a3b) |
| 60 | NVIDIA DGX Spark（GB10，128GB 统一内存） | llama.cpp v1.1.1（CUDA 121a 编译，16 slots） | Q4_K_M + MTP Q8_0 草稿（ggml-org） | 262144 配置 | 64.4 单流（MTP）/ 54.6（无 MTP）；@16 并发聚合 199.4 / 218.2 | — | 12 prompts × 2 runs，temp 0，512 输出；GPU 中位 2.46GHz / 40W / 76°C；比 Qwen3.6 同机慢（FP8 字节多 + n-gram 查表） | 约 50 GiB（16 slots） | L1:统一内存·NVIDIA / L2:Q4_K·4-bit / L3:llama.cpp·MTP | [GPUwerk 一手实测（2026-12-06）](https://gpuwerk.com/blog/qwen4-35b-a3b-dgx-spark) |
| 61 | NVIDIA DGX Spark（GB10，128GB 统一内存） | vLLM qwen4 镜像（GB10 recipe） | 官方 FP8 权重 + FP8 KV（GB10 不支持 NVFP4 KV，SM121 缺内核） | 32768 配置 | 38.2 单流（MTP）/ 31.0（无 MTP）；@32 并发聚合 261.8 / 207.2 | — | 12 prompts × 2 runs，temp 0，512 输出；MTP 采纳 2.2–2.5 tok/步，单流 +23% / 32 并发 +26%；thinking off 无可测差异 | 约 99 GiB / 122 GiB（含 n-gram 表钉主机内存 32 GiB） | L1:统一内存·NVIDIA / L2:FP8·FP / L3:vLLM·MTP·KV量化 | [GPUwerk 一手实测（2026-12-06）](https://gpuwerk.com/blog/qwen4-35b-a3b-dgx-spark) |
| 62 | RTX 5090 32GB + Ryzen 9 9950X | llama.cpp 调优（CCD pin + L2 GDN 驻留 + QSA indexer bypass #33873） | UD-Q4_K_XL + q8_0 KV | 256K 全上下文 | stock 204.3 → 调优 275.1（+34.6%，64/64 exact）；adaptive spec 809.8（推理）/ 1007.9（代码编辑） | 5,380 → 10,853（pp512，2.02×） | 64/64 greedy parity 硬门槛；256K 无 swap 27.87 GiB；128K TTFT 15.4s → 92.9ms（166×）；DFloat11 kernel-only 超 GDDR7 峰值 | 27.87 GiB（256K，q8_0 KV） | L1:32GB·NVIDIA / L2:UD-Q·4-bit / L3:llama.cpp·MTP·KV量化 | [HF blog Abdelkareem（2026-12-06）](https://huggingface.co/blog/Abdelkareem/qwen4-35b-a3b-at-the-silicon-limit-32-gb-rtx-5090) |
| 63 | RTX 5090 32GB（AutoDL 云，CUDA 12.8） | llama.cpp 自编译（sm_120） | Unsloth UD-Q4_K_M（23.7G 权重 + 11.5G engram 表，-ot 推 CPU） | 8K / 250K | 8K 三任务 196.7–202.0；250K 深上下文 150.3（≈8K 的 75%）；MTP n=2：技术 238.6（+19%）/ 散文 229.6 / 短 casual 188.3（−7%） | 146–3,951 @8K；250K 冷填 7,514（33.5s） | KV ≈20KB/token；显存峰值 22,894 MiB @8K / 29,950 MiB @250K；MTP 对短 casual 文本负收益 | 22.9 GiB @8K；29.9 GiB @250K | L1:32GB·NVIDIA / L2:UD-Q·4-bit / L3:llama.cpp·MTP·PLE卸载 | [dev.to engine7 一手实测（2026-12-11）](https://dev.to/engine7/35b-into-a-32g-card-qwen4-35b-a3b-local-deployment-on-rtx-5090-197-tokenss-3enn) |
| 64 | RTX 5090 32GB（桌面，575W stock） | basalt 引擎（sm_120 补丁，CUDA 13.0.88） | NVFP4（basalt sm_120 5 文件补丁） | 8K / 32K / 131K | 512.9 单流；8 并发聚合 1,258.5（⚠ 聚合口径勿与单流混排） | 20,980 @8K / 21,530 @32K / 19,730 @131K | 补丁 vs baseline：c=1 +8.4% / c=8 +17.6%；4,352/4,352 bit-exact greedy parity | 22.9 GiB 峰值 | L1:32GB·NVIDIA / L2:NVFP4·FP / L3:Basalt·基线 | [llamaperf 用户报告（2026-12-05）](https://llamaperf.com/report/96ee3073-a503-4fd9-8f80-17b9a651ee35) |
| 65 | Apple M3 Ultra 96GB（Mac Studio，60 核 GPU） | Inco Splash | Q6_K GGUF + DFlash2 | 短上下文 / 262K–943K | 199.0 短上下文；长上下文 185.8 @262K / 150.6 @524K / 159.5 @786K / 117.5 @943K | — | 5/5 检索准确率（262K–943K 保持）；Ollama NVFP4 对照 83–95 tok/s | 96GB 统一内存 | L1:统一内存·Apple / L2:Q6_K·6-bit / L3:Splash·MTP | [llamaperf 用户报告（2026-12-12）](https://llamaperf.com/report/cb50fc7d-0793-4921-8a98-59d7df2a0738) |
| 66 | 2× NVIDIA RTX Pro 4000 Blackwell SFF（24GB，70W） | Basalt | NVFP4 4-bit（双卡） | 长上下文 / 工具 | 185.0 平均（单卡 70W）；单调用峰值 387 | — | 错误率 0.75–2.0 / 10 答（15 组对照）；同硬件 Strata 84 / llama.cpp 71 | 2× 24GB（70W/卡） | L1:24GB·NVIDIA / L2:NVFP4·FP / L3:Basalt·基线 | [llamaperf 用户报告（2026-12-12）](https://llamaperf.com/report/ad9c1ac8-bbc8-4438-8540-15817789eb0c) |
| 67 | AMD RX 9070 XT 16GB（RDNA4，Ryzen 7 7800X3D + 96GB DDR5） | Radiance 2.9.0 [EXP] | gostar77 IQ5R-DF2（5-bit + BF16 PLE，63.3 GiB） | HumanEval+ 164 任务 / AIME / 并发 | 373.7 HumanEval+ 平均 / 553.6 峰值；16 并发聚合 944.2（318.2W，0 错误） | 9,545 @4K | AIME 2025 93.33%（28/30 @268.5 tok/s）；评分 5/5 | 16GB 显存 + 96GB 系统内存 | L1:16GB·AMD / L2:其他·5-bit / L3:Radiance·DFlash2·MTP | [llamaperf 用户报告（2026-12-12）](https://llamaperf.com/report/d772e82c-bb71-47a5-a62d-8c8c168fe34e) |
| 68 | RTX 4070 Laptop 8GB + 16GB RAM | Atomic Engine（PolyStrata fork） | AD-IQ2_XS（官方基准用 AD-IQ3_S 31GB） | 2K / 32K | 62.8 @2K / 58.5 @32K（IQ2_XS）；Q4_K_M-Compact 31.4/27.1 | — | 官方基准 thinking off/temp 0/512 输出；vs llama.cpp 8GB/12GB 卡快 2.6–3.1×；TTFT 2.54s @2K | 8GB VRAM + 16GB RAM | L1:8GB·NVIDIA / L2:其他·2-bit / L3:Atomic Engine·MTP | [Atomic Chat README 官方基准](https://github.com/atomicbot-ai/atomic-chat) |
| 69 | RTX 5090 Laptop 24GB + 32GB RAM | Atomic Engine（PolyStrata fork） | AD-IQ2_XS / IQ3_S / Q4_K_M-Compact | 2K / 32K | IQ2_XS 158.6 @2K / 154.6 @32K；Q4_K_M-Compact 142.8/121.5 | — | 官方基准；vs llama.cpp 24GB/32GB 卡快约 2×；TTFT 1.72s @2K（IQ2_XS） | 24GB VRAM + 32GB RAM | L1:24GB·NVIDIA / L2:其他·2-bit / L3:Atomic Engine·MTP | [Atomic Chat README 官方基准](https://github.com/atomicbot-ai/atomic-chat) |
| 70 | RTX 3070 Ti 8GB + 32GB RAM | Atomic Engine r3（strata-poly 0.1.66） | Q4_K_M（同 UD-Q4_K_M 文件换引擎） | 32K，temp 0，512 生成 | Atomic 70.4（HTTP）/ 79.85–82（直接）vs Strata plain 51.22；1.4× | ≈1,000 @26.8K 长文档 | MTP 接受率 ~98%；单请求串行；官方 74.2 用更低量化不可直接比 | 6.6–7.1GB VRAM | L1:8GB·NVIDIA / L2:UD-Q·4-bit / L3:Atomic Engine·MTP | [dev.to 8gblab 实测（2026-12-08）](https://dev.to/8gblab/qwen4-35b-a3b-hits-704-toks-on-8gb-vram-swapping-the-engine-not-the-quantization-gave-a-14x-40ce) |
| 81 | RTX 5090 32GB（sm_120a，CUDA 13.4） | qwengine（satellitedown C++20/CUDA） | NVFP4（专家 16.88 GiB 常驻 + FP8 稠密；PLE mmap 进内存） | 256K，coding-turn1 贪心 | 无投机 395.8 → MTP 765.8 → DFlash2 1,144.6（接受 4.57）；pp32768+tg256 1,448.7 | — | ⚠ 代码任务峰值，prose 掉到 ~410；冷启动 4.1–4.3s；仅 Blackwell + Linux | 23.85 GiB（DFlash2 @256K） | L1:32GB·NVIDIA / L2:NVFP4·FP / L3:qwengine·DFlash2·MTP | [qwengine README 官方基准](https://github.com/satellitedown/qwengine) |
| 82 | RTX 4090 24GB（PCIE x4，48GB RAM，WSL） | NInfer-all 2026-12-06.2 | UD-IQ4_XS + IQ4_NL Engram + DFlash2 Q8_0 | 128K 生产 / 256K 实验 | 短 prompt 378.3 / 32K 363.6 / 128K 362.7；同硬件 Strata 309.4、固定 MTP 322.7 | 短 prompt 6,262；冷启 128K TTFT 13.84s（缓存命中 268ms） | 35 分钟持续负载零崩溃（1,054 fixture / 5,898 工具调用 / 0 OOM） | 22,934 MiB 峰值 | L1:24GB·NVIDIA / L2:UD-Q·4-bit / L3:NInfer-all·DFlash2·MTP | [ai-pulse-lab 一手实测（2026-12-07）](https://ai-pulse-lab.com/articles/2026-12-07/running-qwen435ba3b-udiq4-xs-on-a-single-rtx-4090) |
| 83 | RTX 3090 24GB（sm_86，单卡） | tqLLM 3.0.0（YTan2000） | UD-IQ4_XS + MTP1207 d6（GGUF 内置 MTP） | 262144 原生上下文 | 峰值 514.1（DFlash2 Q8）/ 中位 445.9；2K 173.2 / 16K 202.7 / 261K 165.8–172.5 | 5,589 tok/s @128K | 100% --exact parity；vs 2.0.0 提速 2.36×（2K wall）/ 1.54×（10 轮 agent） | 24GB 单卡 | L1:24GB·NVIDIA / L2:UD-Q·4-bit / L3:tqLLM·MTP | [tqLLM performance 页](https://tqllm.com/performance.html) |
| 84 | Tesla V100 16GB（sm_70，单卡） | tqLLM 3.0.0（YTan2000） | TQ_XS（FNT-512，25.32 GiB）+ MTP d5 | 8K / 128K | 157.7 @8K / 127.8 @128K；峰值 237.1 | 3,303 tok/s @128K（31.97s） | vs 2.0.0 提速 2.97×（128K decode 2.10×）；100% --exact parity | 16GB 单卡 | L1:16GB·NVIDIA / L2:其他·4-bit / L3:tqLLM·MTP | [tqLLM performance 页](https://tqllm.com/performance.html) |
| 85 | RTX 5060 Ti 16GB（sm_120，31 GiB RAM） | tqLLM 3.0.0（YTan2000） | TQT（4.125 bpw，29.21 GiB）+ MTP | 2K / 7K / 27K / 80.3K | 79.7–84.9 @2K / 71.3–74.4 @7K / 40.8–43.0 @27K；峰值 239.8 | 3,624 tok/s @80K（22.16s） | vs 2.0.0 提速 1.40×（7K decode）；16GB DFlash2 多轮 0 Xid/OOM | 16GB 显存 + 31 GiB 内存 | L1:16GB·NVIDIA / L2:其他·4-bit / L3:tqLLM·MTP | [tqLLM performance 页](https://tqllm.com/performance.html) |
| 86 | Mac Studio M5 Ultra（96GB 统一内存） | DankAttn（Dankpaws Metal 4） | 4-bit（PLE 表 SSD 流式读取） | 编辑任务 32K–927 tok | Burst 编辑峰值 914.1（YAML）/ 908.0（32K MD）/ 879.5（runbook）；vs DFlash2-only 1.90–3.08× | — | ⚠ 仅编辑已有文本提速（逐位一致），从零写作 ~170–350；M5 Ultra 投机解码官方宣称 237.8 | PLE 11.9GB SSD 流式，内存留 128MB | L1:统一内存·Apple / L2:其他·4-bit / L3:DankAttn·DFlash2 | [DankAttn 作者实测（2026-12-07）](https://github.com/Dankpaws/DankAttn) |
| 87 | M5 MacBook Pro 32GB 统一内存（Apple10 GPU） | DankAttn（Dankpaws Metal 4，开 MTP） | 4-bit（PLE SSD 流式，128MB 缓存） | 常规对话 | 42.7–91.3 tok/s（开 MTP）；M5 Ultra 单请求 186.8 | — | ⚠ M4 上输出乱码（GPU 无神经加速器）；仅 Apple10（M5）可用 | 32GB 统一内存 | L1:统一内存·Apple / L2:其他·4-bit / L3:DankAttn·MTP | [@bebuu_ai 实测（X，2026-12-04）](https://x.com/bebuu_ai/status/2128789544317460672) |
| 88 | RTX 5090 32GB（qwengine 并发/长 prefill） | qwengine（satellitedown，CUDA Graph） | NVFP4 + DFlash2（block 8，滑动窗口 KV 环 2048） | 256K，--kv k8v8 | pp4096+tg256 1,274.4 / pp32768+tg256 1,448.7（⚠ 长 prefill 峰值口径，勿与单流混排） | — | 冷加载 ~4.0s（直接读 safetensors）；仅 Blackwell + Linux + 驱动 ≥580 | 21.19–21.45 GiB @8K–33K | L1:32GB·NVIDIA / L2:NVFP4·FP / L3:qwengine·DFlash2 | [qwengine README 官方基准](https://github.com/satellitedown/qwengine) |
| 89 | RTX 3060 12GB + 16GB DDR4 | invram-run（Gauss8D 量化 + MTP+SAM） | Gauss8D 2.13-bit experts（10.25GB GPU + embeddings/Engram 在内存） | 1M token（128K VRAM 峰值 11.55GB） | 86.5 平均（32–136）；plain ~73；MTP+SAM：config 121 / math 106 / JSON 90 / prose 77 / code 71 | — | ⚠ 2.13-bit 极限量化：KLD 0.57；HumanEval 86% 等为 5090 质量参考；作者建议 16–24GB 卡用常规量化 | 11.55GB VRAM + 12.84GiB RAM | L1:12GB·NVIDIA / L2:其他·2-bit / L3:invram-run·MTP·SSD流式 | [llamaperf 用户报告（2026-12-13）](https://llamaperf.com/report/93da2d0b-0f54-4929-889d-2d3a35fb0ea8) |
| 90 | AMD Strix Halo 128GB（统一内存） | llama.cpp b13084（Vulkan，4 slots） | Q8_0（~52GB）；对照 Q4_K_M ~36GB | 131072，4 并行 slots | Q8_0 42.0；Q4_K_M 46 @8K；同机 Flash-Next 25 / Qwen3.8-27B 12 | — | 同机对照：Flash-Next TED 0.943 最佳但慢一半占满整机；thinking 翻倍耗时不涨准确率 | Q8_0 ~52GB / Q4_K_M ~36GB | L1:统一内存·AMD / L2:Q8_K·8-bit / L3:llama.cpp·基线 | [llamaperf 用户报告（2026-12-13）](https://llamaperf.com/report/f49ab031-3b9e-4798-8dc3-8503a82188d4) |
| 91 | RTX 3080 10GB + i7-14700K + 64GB RAM（Windows） | Strata（MTP 开） | Heretic v3 UD-Q4_K_XL（⚠ 衍生量化）；部分权重在系统内存 | 短 393 / ~3,054 / 16,549 token | 134.4 中位；短提示 103.2–109.3 write / 781.7–852.8 read；16,549 提示 3,262 read | 781.7–3,262 | ⚠ 衍生量化（Heretic v3）；全新随机 id 排除缓存；10GB 装不下需系统内存 | 10GB VRAM + 64GB RAM 卸载 | L1:10GB·NVIDIA / L2:UD-Q·4-bit / L3:Strata·MTP·专家卸载 | [llamaperf 用户报告（2026-12-13）](https://llamaperf.com/report/db3beee3-4e1c-4c24-b956-1e4c2101740a) |
| 92 | Mac M5 Max 128GB（High Power Mode） | oMLX 0.8.5 + Splash 1.8.0 | UD-Q8_K_XL（GGUF） | 单请求 / 多 subagent 并行 | 单请求 ~150；多 subagent 70–80 per agent / ~300 total（⚠ 聚合口径勿混排） | — | 作者评：单请求本地最快，挂 harness 后只到 Qwen3.8 Medium、未超 XHigh | 128GB 统一内存 | L1:统一内存·Apple / L2:UD-Q·8-bit / L3:oMLX·Splash·基线 | [llamaperf 用户报告（2026-12-13）](https://llamaperf.com/report/8e0be482-aa15-40c6-be89-97c0dc9ae472) |
| 93 | Apple M1 Pro 16GB（14 核 GPU，macOS 27.2.1，默认锁页上限） | llama.cpp `mac-16gb-v2`（Metal PR `#34806` + `#33695` + `#34202` + `#34165`） | 16GB-EnCode 动态 2-bit（`Unbound v1.4`，⚠ 衍生无审查量化，256/256 全专家）+ 定制 `EnCode` DFlash2 Q4_0，`q4_0` KV，`-ncmoe 2` | 131,072 槽位（冷缓存实测 1K–32K） | 1K 35.1（代码 36.7，关草稿 28.2）；4K 30.1（代码 35.4，关草稿 27.3）；16K 27.5；32K 28.3；高思考数学峰值 40.5 | 1K 249.1 / 4K 236.3 / 16K 220.6 / 32K 221.4 | ⚠ 衍生无审查量化；3/3 质量门全过；HumanEval 90.9%、Tool-Eval Hard 86.7%、MMLU-300 74.0%、GPQA 72.2%；DFlash2 接受率 62–76% | 整机 wired 12.99–13.08 GB（主权重 10.26 GiB + PLE 留 SSD） | ⚠️衍生 · L1:统一内存·Apple / L2:其他·2-bit / L3:llama.cpp·DFlash2·PLE卸载·KV量化·专家卸载 | [社区实测（@what-name）](community/m1pro-16gb-llamacpp-encode-dflash2/README.md) |
| 94 | 2× RTX 5060 Ti 16GB（PCIe TP2 + P2P 补丁驱动，180W/卡） | Basalt（DFlash2 spec 8） | NVFP4 + int8 KV（--ple-io ram） | 262144，--max-running 1 | 315.5 对话 / 712.0 结构化（93.8% accept，draft 6.83）/ 253.7 prose；262K 服务 ~300 tok/s | 10,993 @16384 | ⚠ tensor 列单次 smoke pass，ABBA 中位数待测；P2P 补丁驱动非 stock | 2× 16GB | L1:32GB·NVIDIA / L2:NVFP4·FP / L3:Basalt·DFlash2·张量切分 | [llamaperf 用户报告（2026-12-15）](https://llamaperf.com/report/d60f996c-226c-4d52-9484-1c6bc624e1bf) |
| 95 | AMD Instinct MI50 32GB（单卡） | Strata 0.1.74 custom V4.0（MTP on） | Q6_K_XL + INT8 KV | 524288 配置（582 输入/256 输出） | 89.96 tok/s（5 次中位数，并发 1）；TTFT 1264.50ms | 460.27 tok/s | 老卡 GFX906；同卡对照 Ornith1.5 108.9 / Qwen3.8-27B Q8 22.8 | 32GB 显存 | L1:32GB·AMD / L2:Q6_K·6-bit / L3:Strata·MTP | [llamaperf 用户报告（2026-12-15）](https://llamaperf.com/report/2aa35fc2-20ab-40d0-b985-a03483faaaf7) |
| 96 | RTX 3060 12GB + 32GB DDR4 | Basalt（MTP 4 draft） | UD-Q4_K_XL（⚠ abliterated 无审查微调权重） | 512000 | 75.0 tok/s gen | 2,000 tok/s | ⚠ 衍生权重；用户推荐配置，无详细方法/质量评测 | 12GB VRAM + 32GB RAM | ⚠衍生 · L1:12GB·NVIDIA / L2:UD-Q·4-bit / L3:Basalt·MTP | [llamaperf 用户报告（2026-12-16）](https://llamaperf.com/report/4b1396af-d58c-4f9c-a5d4-561527b44e1a) |
| 97 | RTX 5090 32GB（28.3GiB 权重 + 5.5GiB RAM） | basalt（custom DFlash2） | MXFP8（⚠ Apex：BF16 MoE post-training 微调衍生模型） | 262144 max | 峰值 776.9；coding 650；@2 slots 730 | — | ⚠ 衍生微调模型；vs stock GPQA-D +5.56 / ScreenSpot +18.75 / AIME25 +6.67，但 IFEval -0.80 / HumanEval+ -1.22 | 28.3 GiB VRAM + 5.5 GiB RAM | ⚠衍生 · L1:32GB·NVIDIA / L2:MXFP8·FP / L3:Basalt·DFlash2 | [llamaperf 用户报告（2026-12-16）](https://llamaperf.com/report/a1c753c3-ccfb-4a45-b3ad-201f0144b644) |
| 98 | AMD RX 9070 XT 16GB（RDNA4，ROCm 7.2，7800X3D + 96GB） | Strata v0.2.33（amd-one） | GSQ-RCO IQ3_XXS（3-bit，15.5GB） | 4K/16K prefill | 171.3 tok/s（HumanEval+ avg；295.5 med/325 peak） | 3,603 @4K / 3,946 @16K | HumanEval+ 94.51%/90.85%（149/164，自称 16GB 纪录）；AIME25 26/30=86.67% | 16GB VRAM + 96GB RAM | L1:16GB·AMD / L2:其他·3-bit / L3:Strata·基线 | [llamaperf 用户报告（2026-12-17）](https://llamaperf.com/report/77a01365-7fc2-41e4-b0ba-55fcc650c79c) |
| 99 | RTX 4070 SUPER 12GB（Windows 11） | JetBrains Strata fork（自适应专家缓存+备份缓冲） | UD-Q3_K_XL（18.6GB，67 builds 选出） | 500K / 450K | 167 tok/s 峰值（长思考 162）；450K 162；vs upstream 1.7× | 4,410 冷 / 2,726 @450K | 57/100 JetBrains 私有编码（持平 full FP8）；⚠ early preview | 10.3 GiB VRAM @500K | L1:12GB·NVIDIA / L2:UD-Q·3-bit / L3:Strata·专家卸载·SSD流式 | [JetBrains 官方博客（2026-12-17）](https://blog.jetbrains.com/junie/2026/12/qwen4-35b-junie-local) |
| 100 | RTX 5070 Ti 16GB / 3090 24GB / 4090（500K） | JetBrains Strata fork | UD-Q3_K_XL（12/16GB）/ UD-Q4_K_M（24GB+） | 450K / 500K | 5070Ti 324（450K 134）；3090 321（1.8× vs upstream）；4090 500K 12GB档 114 / 16GB档 155 | 5070Ti 6,869（450K 3,410）；4090 500K 5,210/5,751 | Terminal-Bench 2.1 66/88（75.0%，vs FP8 55/88）；sustained 16GB 297 / 12GB 201；比 llama.cpp 快 7.3-8.2× | 14.4 GiB VRAM @4090 500K | L1:多卡·NVIDIA / L2:UD-Q·3-bit / L3:Strata·专家卸载·SSD流式 | [JetBrains 官方博客（2026-12-17）](https://blog.jetbrains.com/junie/2026/12/qwen4-35b-junie-local) |
| 101 | RTX 5080 Laptop 16GB / RTX 4090 24GB（TensorRT-RTX） | Google LiteRT-LM（单文件 .litertlm） | Q3（3.4bit，14.1GB GPU）/ Q2（2.4bit，10.0GB GPU）；敏感层8bit+MoE2-4bit+Engram SSD分页 | 256K（Mac mini 128K） | 5080 Laptop Q2 125（256K 零OOM）；4090 Q4 198 | 5080 Q2 4,379；4090 Q4 10,092 / Q3·Q2 9,300+ | 官方称单 token 常规解码未启用 MTP；Q3 HumanEval 92.1%（vs Q4 88.4%）省显存16%，Q2 省41%；1M 上下文通过密码检索 | Q2 仅 10.0 GiB GPU 权重 | L1:16GB·NVIDIA / L2:其他·3-bit / L3:LiteRT-LM·PLE卸载·SSD流式 | [快科技转述 Google 官方（2026-12-17）](https://www.163.com/dy/article/LEC4GP6G0511CPVM.html) |
| 102 | AMD Radeon PRO W7900D 48GB（500GB RAM） | llama.cpp rdna-boosts（HIP，MTP n-max 2） | UD-IQ4_XS / UD-Q4_K_XL / UD-Q6_K_XL（q8_0 KV，PLE 卸载 CPU） | 262144（2K/10K/50K 提示） | Q4_K_XL 无MTP 101/100/90 → MTP2 137/135/119；IQ4_XS 80/78/72 → 124/127/105；Q6_K_XL 101/98/89 → 119/138/120 | 1,509–2,437（MTP2） | MTP n-max 2 最佳（+~30%）；Q4_K_XL 甜点（~36GB），Q6_K_XL 大44%速度打平不值 | 48GB 装下 256K + q8_0 KV | L1:48GB+·AMD / L2:UD-Q·4-bit / L3:llama.cpp·MTP·PLE卸载 | [魔搭 bbsdybbsdy 一手（2026-12-18）](https://www.modelscope.cn/posts/440155) |
| 103 | AMD RX 9070 XT 16GB（ROCm 7.2.4，7800X3D + 96GB） | Strata v0.2.34（DFlash2+MTP，PLE 锁内存） | GSQ-RCO IQ3_XXS + DFlash2（3-bit） | 131072；4K/16K；8 并发 | 174.4 avg（HE+，295.5 med/326 pk，Strata 峰值纪录）；standard-v1 171.8@4K/173.2@16K；8 并发 168.0（0.840 t/s/W） | 3,516 @4K / 3,880 @16K | HE+ 92.68%/89.63%（0 err）；LCB v6 76.67%（+10pp vs H100 FP8）；AIME25 86.67%；99.1% 专家驻留 | 11.18 GiB VRAM（10,152/10,240 专家） | L1:16GB·AMD / L2:其他·3-bit / L3:Strata·DFlash2·MTP | [llamaperf 用户报告（2026-12-18）](https://llamaperf.com/report/af21f228-8672-4d2c-89ba-9020b9766ec1) |
| 104 | AMD Radeon AI PRO R9700 32GB（64GB RAM，210W） | Radiance 2.9.0（DFlash2 自适应窗口） | Heretic v3 IQ5R-V4（⚠ 衍生无审查；19GiB n-gram 磁盘读） | 524288，单请求，low thinking | 180.2 中位（167.6–187.1，5 次）；同卡原版 165.0 | 6,839.3 tok/s | ⚠ 衍生权重；投机解码开；256 输出多数为 thinking | 32GB VRAM + 64GB RAM | ⚠衍生 · L1:32GB·AMD / L2:其他·5-bit / L3:Radiance·DFlash2·SSD流式 | [llamaperf 用户报告（2026-12-18）](https://llamaperf.com/report/e9d92228-02e4-4709-b913-b9b5aa4dbd79) |
| 105 | RTX 5090 Laptop 24GB（63GB RAM，双机网关） | Basalt 0.7.3（spec6/DFlash2/xhigh） | ⚠ Swift-Qwen4-35B-A3B-NVFP4.basalt（34.4GB，Swift 后训练衍生底座） | 300K，4 并发，xhigh | 输出 token 1295→763（−41%），墙钟 131.0→115.4s（−12%）；解码 60.2→61.3 持平 | 200K 思考关闭 12.1–12.2K（差 1–3% 抖动内） | ⚠ 衍生底座；KLD 0.06564 vs 自身 Swift BF16（不可与原版 0.0711 横比）；Top-1 93.71% | 23,260 MiB | ⚠衍生 · L1:24GB·NVIDIA / L2:NVFP4·FP / L3:Basalt·DFlash2 | [作者自测·生产栈选型](community/author-5090-laptop/production-stack-2026-12-14.md) |
| 106 | RTX 5090 Laptop 24GB（单卡） | Basalt 0.7.2（72 组矩阵，每组 5 轮） | 官方 NVFP4 + DFlash2 spec6（UD-IQ4_XS Strata 对照） | 1M 满长 / 并发 1–8 × spec 0–8 | 8 并发 spec6 聚合 829.5（719.3–844.3）；单请求 374.4（spec8）/ 440.9（spec7）；1M 上下文 113.9 | 1M TTFT 117.6s | 72 组矩阵原始数据；最稳 6 并发 spec7 733.5（CV 1.37%）；MTP 落后 DFlash2 | 22,332 MiB 峰值 | L1:24GB·NVIDIA / L2:NVFP4·FP / L3:Basalt·DFlash2 | [作者自测·Basalt 矩阵](community/author-5090-laptop/basalt-matrix.md) |
| 107 | NVIDIA RTX 5060 Ti 16GB + 64GB DDR5-5200（i7-14700KF） | Strata 0.2.33（engine 0.1.83，CUDA 13） | Strata Ultra 专家包（基线） | 10K / 41K / 121K | prose 76.5 / new code 109.8 / code edit 153.8 / JSON 125.6 / thinking 140.1（6-run median） | 2,232 @10K / 2,431 @41K / 2,294 @121K | 同机对照 Hybrid 的基线（Hybrid 解码 1.42–1.74×）；专家槽 2,483 | 16GB VRAM + 64GB RAM 卸载 | L1:16GB·NVIDIA / L2:其他·4-bit / L3:Strata·基线 | [test](https://github.com/CheneyX2000/qwen4-strata-16gb) |
| 108 | NVIDIA RTX 5060 Ti 16GB + 64GB DDR5-5200（i7-14700KF） | Strata 0.2.33（engine 0.1.83，CUDA 13，专属 NVFP4 专家替换） | Hybrid：RadixArk NVFP4 路由专家 + Unsloth Q8 dense 主干 | 10K / 41K / 121K | prose 126.1 / new code 174.2 / code edit 268.2 / JSON 209.1 / thinking 199.5；vs Ultra 1.42–1.74× | 3,591 @10K / 3,837 @41K / 3,630 @121K（1.58–1.61×） | 同一台 5060 Ti 16GB 的专家 A/B；agents 1/2/4/6 = 24/26/43/66 s；专家槽 4,306 | 16GB VRAM + 64GB RAM（专家槽 4,306） | L1:16GB·NVIDIA / L2:NVFP4·混合 / L3:Strata·专家卸载 | [test](https://github.com/CheneyX2000/qwen4-strata-16gb) |
| 109 | NVIDIA RTX 4060 Ti 16GB + Ryzen 7 9700X + 32GB DDR5 + NVMe（Windows 11） | PolyStrata v0.2.20-poly.16-rc.3（STRATA_QSA_V3，--kv nvfp4） | dealignai Q4_K_M（去审查）+ Q4 MTP + Q8 engram | 512K（524,288） | 短中代码 99.4–118.8（峰值 120.3）；中文深度思考 129.2；488K 满载首答 97.6 / 追问 85.5 | 2,017 @128K / 1,994 @256K / 1,759 @488K | 488K 15/15 满分；全程 0 内存压力；⚠ 去审查 Q4_K_M + 定制引擎分支 | 峰值 15.45 GiB（488K） | ⚠️ 衍生 · L1:16GB·NVIDIA / L2:Q4_K·4-bit / L3:Polystrata·MTP·NVFP4 KV | [test](https://github.com/Drwho9726/qwen4-16gb-512k-steady) |
| 110 | Raspberry Pi 5 8GB + AMD Radeon Instinct MI50 32GB（gfx906，PCIe eGPU） | RustingStrata（RPi5 定制，Vulkan） | UD-Q4_K_S + Q8 engram（ctx 524288，kv q8） | 524,288 | MTP 48.8 @0 / 48.0 @32K / 46.8 @64K / 43.9 @128K；无 MTP 32.0→31.3 | 346 @0 / 354 @32K / 277 @64K / 150 @128K（MTP；无 MTP 同量级） | MTP 接受率 71.6%；3-run 均值；树莓派 5 + MI50 新平台 | 32GB VRAM（MI50）+ 8GB Pi RAM | L1:32GB·AMD / L2:UD-Q·4-bit / L3:RustingStrata·MTP | [test](https://github.com/kotowski-app/rpi5-mi50) |
| 111 | 2× NVIDIA Tesla P100 16GB（2016，sm_60） | q4e（自研，1 或 4 并发） | UD-Q4_K_XL | 768K | 156.3 单流；4 并发聚合 220（非单流）；代码编辑 300 / 312 | 2,239 @36K | 同机约 3.7× llama.cpp 写入；四并发逐位一致；strata-split-2 对照 151.5 / 272–281 / 1,718 | 2×16GB VRAM | L1:32GB·NVIDIA / L2:UD-Q·4-bit / L3:q4e·MTP | [test](https://github.com/Megla123/Scream-P100) |
| 112 | AMD Radeon RX 9070 XT 16GB（gfx1201，Windows 11） | Strata 0.1.84（HIP，Windows） | Unsloth UD-IQ4_XS（abliterated）+ MTP（--spec 4） | 262K | 151.0（engine；150.4 / 151.6）；波动 68–263 随机器状态 | 4,381 / 4,269 @14.7K | 视觉开启；⚠ abliterated 去审查衍生权重；同机 UD-Q4_K_XL 不稳定 | 15.9GiB VRAM | ⚠️ 衍生 · L1:16GB·AMD / L2:UD-IQ·4-bit / L3:Strata·MTP | [test](https://github.com/kaze985/qwen4-35b-strata-tuning) |
| 113 | NVIDIA RTX 4090 24GB（i9-13900K） | Strata 0.1.83 + DFlash2；T1–T6 多引擎审计 | Strata 0.2.33 + DFlash-2（UD-IQ4_XS 等）/ GSQ-RCO Q4_K_S / Basalt-RTX40 v0.3.12 | 128K | 263.0 @128K（vs MTP +20.3%）；GSQ-RCO Q4_K_S 242.7 @120K；Basalt-RTX40 v0.3.12 解码 +14.4% / +19.9% | — | 三引擎 T1–T6 审计（完整报告在仓内）；llama.cpp b13400 对照 | — | L1:24GB·NVIDIA / L2:UD-IQ·4-bit / L3:Strata·DFlash2 | [test](https://github.com/adeism/qwen4-35b-a3b-rtx4090-audit) |
| 114 | 8GB 显存游戏本（Windows 便携包） | Qwen4-8G-Turbo 自研引擎（Win64 便携包） | 无审查混合精度（⚠ 衍生）+ 多模态 | 1,048,576 | 峰值 186.67 tok/s（标题口径，未列条件）；99.80% Agent 前缀缓存 | — | ⚠ 无审查衍生版；峰值口径、无第三方复现；HF 便携包 TRIPqing/Qwen4-8G-Turbo-Win64 | 8GB VRAM + 系统内存 | ⚠️ 衍生 · L1:8GB·NVIDIA / L2:其他·混合 / L3:Qwen4-8G-Turbo | [test](https://github.com/appergb/Qwen4-8G-Turbo) |
| 115 | NVIDIA RTX 5090 32GB（jade 引擎） | jade（自研 C++/CUDA，RTX 5090） | Unsloth UD-Q4_K_XL + DFlash2（Q8_0 drafter） | 256K（至 2M） | reasoning 664 / chat 540 / edits 1,209（无投机 386） | 24.9K @1K / 35.0K @4K / 37.2K @16K / 34.5K @64K；512K 20.4 s / 1M 49.2 s | 1M 深度生成 490–614 tok/s；32GB RAM 主机；无质量评测 | 36 GiB 权重（24.7 + 11.5 GB）+ 11 GB 引擎 | L1:32GB·NVIDIA / L2:UD-Q·4-bit / L3:jade·DFlash2·前缀缓存 | [github.com](https://github.com/c4pt0r/jade) |
| 116 | NVIDIA RTX 4090 24GB（NInfer-all） | NInfer-all（RTX 4090 原生 CUDA） | ⚠ Heretic V2 GSQ-RCO IQ3_S（NInfer-v3）+ Engram Q8_0 + DFlash2 | 200K+ | 均值 606.0（10K 501 / 50K 632 / 100K 676 / 200K 618）；对照 stock UD-IQ4_XS 478.6 | 均值 9,172（10K–200K） | ⚠ 去审查衍生权重；配对 DFlash2 对照；均为单流 | 17.52 GB 模型 + 21.76 GB Engram | ⚠️衍生 · L1:24GB·NVIDIA / L2:其他·3-bit / L3:NInfer-all·DFlash2·Engram-CPU | [github.com](https://github.com/spk-c/ninfer-all-rtx4090) |
| 117 | AMD Radeon RX 7900 XTX 24GB（RDNA3，Linux） | Crimson（Rust + Vulkan 自研引擎） | Unsloth UD-IQ4_XS（专家全驻 VRAM） | 128K 起（1M 实验） | code guide 323.5 @128K / 319.0 @256K；reasoning 301.4 / 306.7；500K 中位 186.3；1M 中位 164.5 | 5,143 @19.5K / 6,463 @19.5K(256K)；1M 3,630 | 五编码任务中位；1M 深度仍 164.5；24GB 卡全专家驻留 | 24 GB VRAM | L1:24GB·AMD / L2:UD-IQ·4-bit / L3:Crimson·KV量化 | [github.com](https://github.com/Maggus407/Crimson) |
| 118 | NVIDIA A100-SXM4-80GB（2020，2.0 TB/s） | llama.cpp 61 补丁 hyperopt | ⚠ Qwen4-35B-A3B-Cyber-Q4_K_M（零再量化）+ DFlash2 n_max=7 | 1M 原生 / 33.5M 实测 | 0K 峰值 427.31 / 稳态 322.59；4K 378.29 峰值；8.36M 唯一代码 283.84 峰值；33.5M 208.32 共享 / 110.29 无损 | 5,469 @8.36M 预填；0K 3,657.9 | 5/5 needle；bit-exact 校验；同仓 M3 Pro 36GB 峰值 82.59 | ~88–92% HBM2e（100% HBM） | ⚠️衍生 · L1:服务器·服务器卡 / L2:Q4_K·4-bit / L3:llama.cpp·DFlash2·KV量化 | [github.com](https://github.com/GBMilady/qwen4-hyperopt) |
| 119 | NVIDIA RTX 3090 24GB（单卡，BAR1 P2P） | seppia main d1d7b4f（cu135） | Unsloth UD-IQ4_XS + DFlash2（KV int8 262K） | 1M（seal2）；262K int8 | short code 691.2 / 680.0（seal2）；长代码 541.2；essay 297.2；132K 246 / 484K 231 / 1M 136；TP3 915.9（953.2 峰） | 7,688 @100K（int8）；9,622（v0.8.2） | HumanEval 153/164 stock（SC117 155/164）；1M 2/2 needle；前缀缓存命中 TTFT 0.00 s | 22.8 GiB（1M） | L1:24GB·NVIDIA / L2:UD-IQ·4-bit / L3:seppia·DFlash2·KV量化 | [github.com](https://github.com/sayomiyori/qwen4-35b-a3b-lab) |
| 120 | NVIDIA DGX Spark GB10 128GB（BARE 引擎） | BARE v0.9.1（自研，单 Spark） | RadixArk NVFP4 + DFlash2（W4A4 + FP8 dense） | 128K+ | copy/edit 224.5 / JSON schema 141.4 / Rust code 138.1 / reasoning 103.8 / prose 78.0 / plain 53.1 | 3,115 @2K / 2,987 @8K / 2,837 @32K / 2,540 @128K | DFlash2 接受率 99.1%（copy/edit）；plain target 基线 53.1 | 39.05 GiB（FP8 dense）/ 41.21 GiB（BF16） | L1:统一内存·NVIDIA / L2:NVFP4·4-bit / L3:bare·DFlash2 | [github.com](https://github.com/thefullctx/qwen4-35b-a3b-bare-dgx-spark) |
| 121 | Snapdragon X2 Elite Extreme（18 核 CPU + Hexagon v81 NPU，48GB） | llama.cpp b13056（ARM64 CPU，KleidiAI） | Unsloth UD-IQ4_XS（llama.cpp b13056 ARM64 + ngram-mod K=8） | 8K / 32K | chat 34.86（UD-IQ4_XS K=8）；重复编辑 60.42（UD-Q4_K_XL K=8）；首次编辑 31.81 | 7K 文档首答 40.99 / 41.24 s（Hexagon NPU 预填 + CPU 生成） | 四文件代码修复 9/9（K=8 与 DFlash2 各一轮重试内）；聊天最低可用 RAM 6.24 GiB | 48 GB 统一内存 | L1:统一内存·ARM / L2:UD-IQ·4-bit / L3:llama.cpp·前缀缓存 | [github.com](https://github.com/JLuethe/S16-Qwen4-35B-A3B) |
| 122 | IBM AC922（POWER9 + 3× Tesla V100 32GB NVLink2，TP3+DCP3） | 1CatRT（AC922 TP3 + DCP=3，512K） | RadixArk Qwen4-35B-A3B-NVFP4 + MTP-5（int8 KV） | 512K | 单流 521（512k 档，MTP k=5）；聚合 4 流 1,078 | 10,813 @48,210 tok | greedy 4/6（与参考集一致）；双实例 518/520 单流；KV 557,040 token | 40/40 层 MoE 常驻 VRAM（embed/vision 在 host） | L1:48GB+·多卡 / L2:NVFP4·4-bit / L3:1CatRT·MTP·KV量化·张量切分 | [github.com](https://github.com/wplyu/1catRT4IBMAC922) |
| 123 | 2× Ascend 310P（TP=2，8 slots，openEuler aarch64） | aerinfer-ascend（自研 C++20，device executor） | GGUF 直读 UD-Q4_K_XL（Q4_K，设备预打包权重 ~13.2 GB/rank） | 128 tokens / 8 slots | 32.6（C1 聚合，vllm-ascend310p 对照 28.57）；C2 44.48 / C4 92.0 / C8 97.38 | TTFT 194.4 ms（C1）；对照 545.6 ms | 8 逻辑 slot，kMaxBatch=32；HCCL AllReduce；bit-exact 算子校验 | ~13.2 GB/rank HBM | L1:多卡·NPU / L2:UD-Q·4-bit / L3:aerinfer·TP2·KV量化 | [github.com](https://github.com/wdhash119/aerinfer-ascend) |
| 124 | NVIDIA RTX 3090 24GB（Ampere sm_86，llamAmpere） | llamAmpere（llama.cpp v1.0 Ampere 定制内核） | ATX 4.6 bpw GGUF + DFlash2/MTP | 500,224（1u）/ 428,672（4u） | 100K 解码 370.0（1 用户）/ 413.6（4 用户）；双卡 4 用户 893.0 | 6,864 @100K（每卡） | KLD 0.017 / Top-1 95.6% vs BF16；四档 8–24GB 实体卡验证；MTP 与 KV 实验 | 24 GB 显存；1M 档 3.7 bpw | L1:24GB·NVIDIA / L2:其他·4-bit / L3:llamAmpere·DFlash2·MTP | [github.com](https://github.com/JakeATX/llamAmpere) |
| 125 | NVIDIA RTX 5090 32GB（sm_120a，TensorFold carbon-v6） | TensorFold carbon-v6-rtx（单卡 CUDA Graph） | RadixArk NVFP4 + DFlash2 / MTP（FP8 KV） | 128K / 256K（FP8 KV） | c=1 峰值 632.3（BF16 DFlash2 Math）；128K PAR=8 时 575.2 Math / 519.1 Code；无草稿 193.0 | 20,408 @64K 冷预填（plain-bf16）；17,496 @32K（DFlash2） | c=12 聚合 1,343.3（每流 121.5，+11.5%）；1M? 未验证；WSL2 实测 | KV 池 5.17–7.56 GiB（371K–596K tok） | L1:32GB·NVIDIA / L2:NVFP4·4-bit / L3:TensorFold·DFlash2·MTP·KV量化 | [github.com](https://github.com/ursuciprian/qwen4-35b-a3b-rtx-5090) |
| 126 | NVIDIA RTX 3090 Ti 24GB / RX 7900 XTX 24GB（nefon） | nefon（自研 C++20/CUDA + HIP，PHOTON 预填） | EXL3 4 bpw + DFlash2 / MTP k=3 + KVarN KV | 256K+（512K 实测） | 单流投机 291.1（CUDA）/ 265.8（HIP，含 LoRA）；8 流 555.2；4 agent 146.6 | PHOTON 19,845 @142.6K（6/6 needle）；无损 6,895.5 @255K | 0.31 ms 250K 上下文切换；rank-32 LoRA 15.62 MiB、0 开销；30/30 needle | 24 GB 单卡 | L1:24GB·NVIDIA / L2:EXL3·4-bit / L3:nefon·DFlash2·MTP·前缀缓存 | [github.com](https://github.com/catonooka/nefon) |
| 127 | AMD Instinct MI50 32GB（gfx906，150W） | Ruby 2.1.3（R DNA gfx906 自研引擎） | UD-Q4_K_XL（36.2 GB）+ MTP 1（Ruby 2.1.3） | 最高 1M | chat 159 / code 219 / edit 304（MTP 1）；UD-Q4_K_XL plain 127.2、MTP 160.9；8 槽聚合 340 | 1,813 @512（MTP）；UD-Q4_K_XL 1,807 | 7 档量化横评（UD-IQ2_M → UD-Q5_K_XL）；KLD 0.0164；llama.cpp chat 67.4 对照 | 32 GB HBM2；36.2 GB GGUF | L1:32GB·AMD / L2:UD-Q·4-bit / L3:ruby·MTP | [github.com](https://github.com/G0ldd1/ruby-gfx906) |
| 128 | AMD RX 9070 XT 16GB（gfx1201，RDNA4 Wave32 HIP） | LookAtMyQuant RDNA4 fork（WMMA + OCP FP8） | LookAtMyQuant 11.8 GB（约 3-bit）+ 原生 3-bit MTP | 100K–202K | greedy MTP 123–137；采样 MTP 104–113；plain 81–84；100K–202K 78–85 | 4,974 @100K（20.1 s）/ 3,790 @202K（53.3 s） | 较 stock ROCm 预填 9.3×；AIME 95.3% / GPQA 95.3%（18.6GB 档） | 16 GB 显存；11.8 GB 模型 | L1:16GB·AMD / L2:其他·3-bit / L3:LookAtMyQuant·MTP | [github.com](https://github.com/mxft/lookatmyquant-rdna4) |
| 129 | CIX P1（Zhouyi NPU + Armv9.2 Cortex-A720 CPU） | Zhouyi Engine（自研 C，NPU 预填 + CPU 解码） | GGUF Q8_0 dense（NPU ASID0 常驻）+ MTP1 + Ranked N-Gram | 1,292 tok 实测 | n-gram+MTP1 解码 13.30–14.03（71.3–75.2 ms/tok）；target-only 10.07–10.18 | 34.81 @366 tok（NPU 常驻）；34.08 @1,292 tok（+51.5%） | 与 llama.cpp 4 fixture greedy 完全一致；NPU 预填 +22–25%、host CPU -16–18% | ASID0 常驻权重复用；零运行时权重搬运 | L1:统一内存·NPU / L2:Q8_0·8-bit / L3:Zhouyi·MTP·前缀缓存 | [github.com](https://github.com/rcarmo/qwen4-zhouyi-engine) |
| 130 | PlayStation 5（PS5 Linux，RDNA2 Vulkan，128K） | PS5 Linux Vulkan（Citron port + n-gram） | Swift-Qwen4-35B-A3B GGUF / UD-IQ2_XXS + n-gram speculation | 128K（GPU arena 12.1–12.4 GiB） | 写作 ~97–100；文件编辑 n-gram 150–200；预填 430–550 | 2.8K–69K token 预填 430–550 | 同机 PS5LM ~30、llama.cpp PS5 Linux 53–68；Glimmer 1.5 同机 ~19 | 128K GPU arena 12.1–12.4 GiB | L1:16GB·AMD / L2:UD-IQ·2-bit / L3:llama.cpp·前缀缓存 | [github.com](https://github.com/ilukinov/ps5-linux-llm) |
| 131 | NVIDIA DGX Spark GB10 128GB（sojufx 配方） | TensorFold + lean v3（262K，前缀缓存） | RadixArk NVFP4 + DFlash2（前缀缓存） | 262K | C1 259.1 code / 119.6 prose（fastest）；C4 聚合 684.7 code / 246.8 prose；无损 C1 184.9 | — | 488 提示评分 315（lean v3）；平均思考 token 294→150；约 3× vLLM+MTP | 128 GB 统一内存 | L1:统一内存·NVIDIA / L2:NVFP4·4-bit / L3:TensorFold·DFlash2·前缀缓存 | [github.com](https://github.com/sojufx/Qwen4-35B-A3B-NVFP4-DGX-Spark-Recipe) |
| 132 | NVIDIA RTX 5090 32GB（PickleEngine / wez-engine） | PickleEngine（qwengine 研究分支，C++20/CUDA） | ⚠ NVFP4 Abliterated（Hessian 校准）+ DFlash2 / MTP + Lookup | 32K+ | coding-turn1 1,144.6（DFlash2 auto）/ 765.8（MTP）；coding-turn2 694.7；pp4096+tg256 1,274.4；无投机 395.8 | 11,781–13,650（pp1024–pp4096） | 100% GPU 常驻 NVFP4 MoE（16.88 GiB）；DFlash2 接受 4.57–5.43 tok/round；⚠ 去审查权重 | 16.88 GiB MoE 专家常驻 | ⚠️衍生 · L1:32GB·NVIDIA / L2:NVFP4·4-bit / L3:PickleEngine·DFlash2·MTP | [github.com](https://github.com/wezter96/wez-engine) |
| 133 | 4× NVIDIA Tesla V100 32GB（SGLang SXM2） | SGLang SXM2（V100 定制，1M 上下文） | 官方 NVFP4 + DFlash2 / MTP（或 BF16） | 1M | Qwen4 4×V100 解码 ~177（MTP 接受 ~2.9 tok/step）；190K 后续工具回合 0.64–0.82 s 首 token | 32K 冷首轮 16 s / 128K 67 s / 190K 110 s | Agentic coding 四卡 1M；同仓另有 GLM-5.3-Flash / DeepSeek-V4.1-Flash 配方 | 4×32 GB HBM2 | L1:48GB+·多卡 / L2:NVFP4·4-bit / L3:SGLang·MTP·前缀缓存 | [github.com](https://github.com/dg1kjd/sglang-sxm2) |
| 134 | AMD Radeon RX 7900 XTX 24GB（Tokenkessel，Windows） | Tokenkessel（Windows 原生 HIP，rdna3-qwen4-opt 衍生） | GGUF（40 层 MoE 全驻 VRAM）+ HIP 7 | 128K | ~150–195 输出；124K 深度仍 ~157 | — | 21,416 MiB VRAM @128K（3.1 GB 余量）；~12 GB RAM 嵌入表；约为 llama.cpp 2× | 21.4 GB VRAM + ~12 GB RAM | L1:24GB·AMD / L2:其他·4-bit / L3:Tokenkessel·前缀缓存 | [github.com](https://github.com/fischerf/tokenkessel) |
| 135 | Ryzen AI（XDNA2 NPU）+ RTX 40xx 8GB + CPU（Polymerase） | Polymerase（FastFlowLM CUDA 模块 + 补丁） | Q4 + 21.7 GB mmap Engram 表（NPU + GPU + CPU 协同） | 1K / 2K 实测 | 1K 解码 35.4（stock 13.2，2.7×） | 827 @2K（stock 291，2.8×） | top-1 一致 92–98%；NLL 变化 ±0.011 nats/token；Linux 实测 | 8 GB 独显 + 21.7 GB mmap 表 | L1:8GB·NPU / L2:Q4_K·4-bit / L3:Polymerase·专家卸载 | [github.com](https://github.com/tcsenpai/polymerase) |
| 136 | Qualcomm Snapdragon 8 Elite（Honor Magic7 Pro，Hexagon v79 HVX NPU） | hexagon-qwen4（裸机 C + Hexagon v79 HVX） | Qwen4 GGUF + Adaptive Loop MTP（零 SDK 裸机 Hexagon） | 128K（64K KV 420.6 MiB / 128K 841.3 MiB） | Chat decode 11.60（cool）/ 10.06（节流）；CPU-only 4.16–6.21；2K 预填 58.56 | 58.56 @2K / 54.56 @4K needle / 37.25 @16K needle | 4K/16K needle 100% 召回；697 KB APK；256×448 视觉编码 1.07 s | 841 MiB KV @128K | L1:统一内存·NPU / L2:其他·混合 / L3:hexagon-qwen4·MTP·KV量化 | [github.com](https://github.com/afsozer/hexagon-qwen4) |
| 137 | Apple M5 iPad Pro 13 英寸 / iPhone 17 Pro Max（iOS/iPadOS） | TensorFold Metal 4 NAX（iOS/iPadOS 离线） | FITQ 2.0 3bpw / EXL3 2.5–2bpw + Vision + Tools | — | iPad M5 文本 21.3 decode / 72.1 prefill（照片 18.7 / 76.0）；iPhone 17 Pro Max 文本 13.3 / 44.6（照片 12.0 / 52.2） | 44.6–76.0（照片/文本） | 较标量版 9.7–12.4× 预填、3.9–4.8× 解码；M5 Ultra 10/10 逻辑 | iPhone 2.59–2.61 GiB Metal（上限 3.29 GiB） | L1:统一内存·Apple / L2:EXL3·3-bit / L3:TensorFold·MTP·前缀缓存 | [github.com](https://github.com/cantkow/tensorfold-qwen4-ios) |
| 138 | NVIDIA CMP 170HX / A100 80GB（sm_80，amperegen v0.4.1） | amperegen v0.4.1（裸机 C++20/CUDA 单二进制） | RadixArk NVFP4 + DFlash2（50L Vision） | 512K | 349 tok/s 均值解码（519 峰值） | 12,000 | 64–80 GB HBM2e；内置 /dashboard；64GB 卡需 --ple-offload cpu | 64–80 GB HBM2e | L1:48GB+·NVIDIA / L2:NVFP4·4-bit / L3:amperegen·DFlash2 | [github.com](https://github.com/sunjeewa/Qwen4-35B-NVFP4-CMP-170HX-amperegen) |
| 139 | NVIDIA RTX 4090 / RTX 3090 24GB（amperegen v0.4.1） | amperegen v0.4.1（裸机 C++20/CUDA 单二进制） | RadixArk NVFP4 + DFlash2 | — | 470 tok/s 均值解码（757 峰值） | 14,200 | 24 GB 单卡全量装入；内置 /dashboard | 24 GB GDDR6X | L1:24GB·NVIDIA / L2:NVFP4·4-bit / L3:amperegen·DFlash2 | [github.com](https://github.com/sunjeewa/Qwen4-35B-NVFP4-RTX-4090-amperegen) |
| 140 | NVIDIA RTX 5090 32GB（sm_120，amperegen v0.4.1） | amperegen v0.4.1（裸机 C++20/CUDA 单二进制） | RadixArk NVFP4 + DFlash2（50L Vision） | 262K | 577 tok/s 均值解码（910 峰值） | 21,500 | 内置 /dashboard；262K 上下文 + vision | 32 GB GDDR7 | L1:32GB·NVIDIA / L2:NVFP4·4-bit / L3:amperegen·DFlash2 | [github.com](https://github.com/sunjeewa/Qwen4-35B-NVFP4-RTX-5090-amperegen) |
| 141 | AMD Radeon AI PRO R9700 32GB（gfx1201，FitQ 2.0） | ExLlamaV3 fork（gfx1201 Int8 WMMA 内核，FITQ2_STRICT_INT8） | FitQ 2.0 4bpw（Int8 WMMA）+ DFlash2（ECC-off Stage F） | — | copy_edit 396.4 / code_nothink 261.7 / code_think 211.6 / reasoning 162.2；ECC-on 353.2 | 7,830 @2048（ECC-off） | 19.48 GiB VRAM；0 A16 fallback（10,326,200 次 dispatch）；bsz=16 1,104.2 聚合 | 19.48 GiB | L1:32GB·AMD / L2:其他·4-bit / L3:ExLlamaV3·DFlash2 | [github.com](https://github.com/jraw95/r9700-fitq2) |
| 142 | AMD Ryzen AI 9 HX 370 / Radeon 890M 32GB（35W，Vulkan） | shifter-gfx11（纯 Vulkan，无 ROCm/HIP/CUDA） | 校准 EXL3 hybrid（12 层 2.5bpw + 28 层 3.0bpw）+ LUT3-G64 | 256K（14.03 GiB 常驻） | 单槽解码 63.8（多槽聚合 88.7 不入单流图） | 1,059（冷预填） | 35W 功耗；MMLU 78.0% / GSM8K 96.0%；稀疏分页 Q4 KV | 32 GB 统一内存（14.03 GiB 常驻） | L1:统一内存·AMD / L2:其他·3-bit / L3:shifter-gfx11·MTP·KV量化 | [github.com](https://github.com/noguerol/shifter-gfx11) |
| 143 | 2× AMD Radeon RX 6900 XT 16GB（RDNA2 gfx1030，Strata 0.2.38） | Strata prod/v0238-tp（双卡张量并行 + 补丁 0019） | Q4_K_S / UD-Q4_K_XL GGUF + Strata TP2 | 128K | 135–164 解码（双卡 TP2 单请求） | 6,194 @128K | Ryzen 5 5600X + 128 GB RAM；PCIe 4.0 x8 双卡；12 轮工具循环 | 2×16 GB GDDR6 | L1:多卡·AMD / L2:Q4_K·4-bit / L3:Strata·TP2·MTP | [github.com](https://github.com/Vop3p/dual-6900xt-flash-next-tuning) |
| 144 | NVIDIA RTX 5060 Ti 16GB（cuTile 纯核） | qwen4-cutile（全部 GPU 算子为 cuTile 核，无 torch） | 稠密 int8 + 专家 int4（缓存 17.1 GB，首次启动量化） | — | 单流 ~115（开 MTP）/ ~73（无 MTP） | — | 仅 16GB 单卡；其余专家驻主机内存 | 16 GB GDDR7 + 17.1 GB 缓存 | L1:16GB·NVIDIA / L2:INT4·4-bit / L3:qwen4-cutile·专家卸载 | [github.com](https://github.com/sjjeong94/qwen4-cutile) |
| 145 | NVIDIA DGX Spark GB10（qwen4-engine，CUDA 13） | qwen4-engine（纯 CUDA + C++ 单会话低延迟引擎） | NVFP4（tile 布局转换，约 20 GB） | 32K | greedy 114（约 95–135 随内容变动；vLLM 对照 43.5，2.6×） | — | 约 23 GiB 内存占用；启动约 9 s；无 Python/PyTorch/cuBLAS 依赖 | 约 23 GiB 统一内存 | L1:统一内存·NVIDIA / L2:NVFP4·4-bit / L3:qwen4-engine | [github.com](https://github.com/wcAmon/qwen4-engine) |
| 146 | NVIDIA RTX PRO 6000 Blackwell 96GB（Tessera k6） | Tessera / tesserax 0.8.20+（k6 固定配方） | Tessera k6 + FP8 KV（4,980,736 KV tokens） | 1M | 单会话编码 430.9（BF16/MXFP8 426.3）；8 会话 955.0 聚合不入图 | 12,760 @32K（BF16 18,669） | 权重与 KV 规格按卡固定可复现；同仓 1×DGX Spark 120.6、2×Spark 226.4、Mac Studio 265.5 | 4,980,736 fp8 KV tokens | L1:48GB+·NVIDIA / L2:FP8·8-bit / L3:Tessera·KV量化 | [github.com](https://github.com/bertholomus/qwen4-35b-exlr8-tessera) |
| 147 | NVIDIA RTX 4060 Laptop 8GB（Ada Rust/CUDA） | Ada（Rust 运行时 + 定制 CUDA 核） | Unsloth UD-IQ4_XS GGUF（直读原分片） | 64K | 长编码 53.5 中位（64K，5 次） | 1,456.2 @64K | Lenovo LOQ 15IRX9 + i7-13650HX + 24 GB RAM + NVMe；41.239 s | 8 GB VRAM + 24 GB RAM | L1:8GB·NVIDIA / L2:UD-Q·4-bit / L3:Ada·专家卸载 | [github.com](https://github.com/jrush-vj/ada-rust-8g) |
| 148 | NVIDIA RTX 5070 Laptop 8GB（Mantissa 2.1.0） | Mantissa 2.1.0（8GB 笔记本专家驻留 + RAM 交换） | GSQ-RCO IQ3_XXS（原 GGUF 未剪枝/重量化） | 64K | code 113（256 greedy token 中位） | — | +32 GB RAM；Thinking Off；同文件实测 4× llama.cpp | 8 GB VRAM + 32 GB RAM | L1:8GB·NVIDIA / L2:其他·3-bit / L3:Mantissa·专家卸载 | [github.com](https://github.com/Rccrd12/mantissa) |
| 149 | NVIDIA Jetson Orin Nano Super 8GB（sm_87，JetPack R36.5） | qwen4-jetson（移植 MTP 头 + 专家缓存 + NVMe 流式） | ⚠ 2-bit 专家 + F256 / C128c 剪枝 + NVMe 流式 | — | Deployed F256 chat 13–22 / Pruned C128c ~21–30 / 流式 3–4；MTP 3 草稿 26.1（T=0.7） | — | 7.4 GiB 可用统一内存；NVMe swapfile（禁用 zram 与 prompt cache）；30B 级剪枝部署 | 8 GB 统一内存 + NVMe | ⚠️衍生 · L1:8GB·NVIDIA / L2:其他·2-bit / L3:qwen4-jetson·MTP·专家卸载 | [github.com](https://github.com/rohit01021998/qwen4-30B-A3B-jetson) |
| 150 | NVIDIA Tesla V100-SXM2 16GB（sm_70，Windows） | Strata（V100 调优分支） | 3-bit GGUF + DFlash-2 | 1M | 295 tok/s（153 无草稿） | 2,000–2,670（320 并发） | Xeon E5-2660 v4 + 64 GB RAM + CUDA 12.9；同仓 Glimmer 88 | 16 GB HBM2 | L1:16GB·NVIDIA / L2:其他·3-bit / L3:Strata·DFlash2 | [github.com](https://github.com/Abdelhayali/strata-v100) |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="dark/qwen4-rtx3090-freetoken.png">
  <source media="(prefers-color-scheme: light)" srcset="qwen4-rtx3090-freetoken.png">
  <img src="qwen4-rtx3090-freetoken.png" alt="RTX 3090 多引擎实测对比">
</picture>
*图：UnsignedChad 仓库的 RTX 3090 短提示解码 / 长提示耗时对比，来源见上表第 8–9 行。*

## 2. 量化质量基线（Unsloth 全 21 档）

B200 上的 llama-bench 同一口径，完整表格见 [README 第 2 节](../README.md#2-unsloth-dynamic-v31-gguf-全量对照)。关键拐点：

| 量化 | 准确率 | KLD | Top-1 | pp4096 | tg128 | 驻留权重 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| UD-IQ3_XXS | 94.8% | 0.0760 | 89.96% | 6,881 | 163.1 | 17.2 GB |
| UD-IQ4_XS | 95.2% | 0.0532 | 91.83% | 6,148 | 172.3 | 20.5 GB |
| UD-Q4_K_XL | 95.0% | 0.0375 | 93.20% | 7,533 | 167.3 | 24.7 GB |
| UD-Q6_K_XL | 94.9% | 0.0247 | 94.52% | 7,119 | 167.9 | 30.5 GB |
| UD-Q8_K_XL | 94.8% | 0.0171 | 95.49% | 7,727 | 152.5 | 40.5 GB |

BF16 参考准确率 95.3%。4-bit 已在 1 个百分点噪声内。

> **跨模型质量对比**：相关内容已移出本仓，独立为 llm-kill-zone 项目。⚠️ 跨发布方协议不同，只比曲线形状不比绝对高度。
>
> **同测试绝对分数矩阵**：相关内容已移出本仓，独立为 llm-kill-zone 项目。⚠️ 面板内可严格横比，面板间只比形状。

## 3. 按引擎细分

**llama.cpp**
- 24GB 消费卡开 `--moe-cache-mib`：131–138 tok/s；不开 69–72；16GB 127，8GB 95。
- MTP 深度 2 最快（`--spec-draft-n-max 2`），深度 3/4 变慢；专家溢出到 CPU 时改回 1。
- 3090 上 UD-IQ4_XS：基线 109.6 → 原生 MTP 147.6 → FreeToken fused 198.0 tok/s。
- 3090 上 UD-Q4_K_XL + `-cmoe` + draft-MTP：60 tok/s @35K 上下文（社区单例）。
- **`--load-mode none` 几乎翻倍 prefill**（对比默认 mmap 加载）；源码编译需 PR #33626 之后，首个构建 B12969。
- KV 精度不是越高越好：2080 Ti 上 q4_0 KV 72.6 tok/s，q8_0 只有 54.5（后者挤掉专家权重）。
- 14GB expert cache + 不用 mmap：3090 256K + Q8 KV 从 32.7 → **109.7 tok/s**；22.1 GB 显存 / 38 GB RAM / 零 swap。
- Windows 8–12GB 卡避免溢出到 Shared GPU Memory，留 ~1.5 GB 余量，否则掉到 7–15 tok/s。

**Basalt**
- NVFP4 pack：5090 32GB 对话 351 tok/s；16GB 5060 Ti 104 tok/s，专家命中率 99.5%。
- 能直接跑 Unsloth GGUF（UD-Q4_K_M），但 PR #1258 未合并；缺 profile 会误报显存不足，见 FAQ。
- 上游正式分支仍仅支持 Blackwell（sm_120，PR #1263 未合并）；**社区已有 Ada `sm_89` 适配的 CUDA 13 构建**：RTX 4060 Ti 16GB + UD-Q4_K_XL v3 实测 8K 65.7 / 512K 42.9 tok/s，MTP 后 JSON 114.3（[issue #2](community/rtx4060ti-16gb-basalt/README.md)）。这不等于 3090/4090 已验证，仍属单实例。
- Windows + CUDA 13.1 编译需 VS2022 工具集（VS2026 会崩），默认设置会吃满 32GB 内存。

**Strata（已正式发布，0.2.26 起内置 Qwen4 family；CLI 0.1.74+）**
- q4_lite 几何 + UD-Q4_K_M：1–3× V100 16GB 实测 77.8–104.3 tok/s；Mac Metal UD-IQ4_XS ~150 tok/s，MTP 後 147–230。
- 1M 上下文 needle 召回正确，KV 固定 3.09 GiB；MTP 作为 0.38 GB sidecar 随包提供。
- 三种包：`Compact 11.49GB/89.3%`、`Balanced 22.64GB/96.788%`、`Ultra 28.08GB/97.6%`（next-token 一致率，官方 36 提示口径）；PLE 查表独立 GGUF（Q4 11.52GB / Q8_0 21.76GB）。
- **引擎特性：decode 2.3–2.5× llama.cpp，但长 prefill 慢 1.8×**，交叉点约 50K token；优势来自显存专家缓存（95–99%）+ 8-bit KV 流式驻留，suffix drafting 只值 3–6%。
- 坑：Qwen4 family 仅 0.2.26+；旧独立 CLI 看不到模型；`.strata` 包走 `strata-q4-lite.exe`，GGUF 走 `strata.exe`；128GB RAM 机器自动选 Q8_0 PLE（下载从 ~40GB 涨到 ~50GB）；`drafts_offered` 指标不可靠，看引擎日志。

**seppia / tqllm（C++ 裸引擎）**
- seppia v0.5.0：UD-IQ4_XS + seal2 KV + DFlash2，单张 24GiB 卡 1M 上下文，needle 2/2；3090 同 UD-IQ4_XS 下 code 598.3 tok/s 对比 tqllm 278.0、llama.cpp 冷 prefill 4,085。
- 12/16 GiB 低显存 via per-expert GPU LRU：16 GiB plain 149 → DFlash2 470.9；12 GiB plain 125.3 → DFlash2 280.9 tok/s，top-1 18/18 一致、KL=0。
- ⚠️ 854/598 tok/s 是 HumanEval 短提示 + 块扩散草稿峰值，不与常规 decode 直接比较。

**Magnitude（官方开发者自测，⚠️ 纵向口径）**
- v0.3.20：NVFP4 44GB（RadixArk ModelOpt）+ DFlash2 drafter，模型大于显存、专家从 SSD 流式读取，64K 上下文 + 投机解码 + 默认设置，数字取整。
- 解码：5090 **710** / 3090 277 / DGX Spark 162 / M5 Pro 99 / M4 Pro 96 / 3060 77 / M2 Pro 36（v0.3.16）tok/s；prefill 14,696 / 4,294 / 3,477 / 2,176 / 922 / 1,788 / 531。
- ⚠️ 「近 3 倍」是 v0.3.20 对旧版（5090 241→710、3090 88→276）的纵向提速，**不是**对 llama.cpp / Basalt 的横向比较；盘速直接影响 decode，非第三方复现，质量指标未报告。详见 [官方 benchmark](community/magnitude-v0320-nvfp4/README.md)。

**服务端引擎（非消费卡）**
- TokenSpeed MI355X MXFP4：673 tok/s/user，GSM8K 94.5%。
- SGLang MI355X BF16 EAGLE monokernel：c1 吞吐 +41.6%，c4 +11.1%；5090 NVFP4 官方 248.7 tok/s。
- 2×3090 vLLM FP8：202.8 tok/s、6,903 prefill；DFlash2 比 MTP 快 76%（代码）。
- vLLM Dynamo 2×B200 FP8：功能验证通过，未公开吞吐。

## 4. 如何贡献一行数据

请按 [`benchmarks/README.md`](benchmarks-README.md) 的模板填写：GPU / 显存 / 内存 / 驱动 / 引擎版本 / 量化 / 上下文 / KV 精度 / MTP 深度 / 峰值显存 / pp / tg / 命令 / 来源链接。要求：
- 一行一个配置，不要混算不同提示词或不同批次；
- 保留原始数值，不四舍五入成“约”；
- 有公开仓库或 issue 链接的，优先引用链接而不是转述。

## 5. 来源清单

**2026-12-08 新增一手本地实测（三层矩阵 N1–N9）**
- [Jeena：RTX 3060 12GB + 32GB RAM 的 UD-IQ2_XXS 调优到 71 tok/s](https://jeena.net/qwen4-35b-a3b)（作者自测）
- [玩客笔记：RTX 3060 12GB / V100 16GB 同机消融与 120K needle](https://blog.757688.xyz/qwen4-35b-a3b-local-test-rtx-3060-12gb-40-tps-guide)（作者自测）
- [CyberQ：RTX 5060 Ti 16GB Q4_K_M 的 MTP 深度对照与 128K needle](https://cyberq.tw/2026/12/04/qwen4-35b-a3b-real-world-test-16gb)（作者自测）
- [天海沙：Mac mini M4 16GB 统一内存 UD-IQ2_XXS](https://www.cnblogs.com/zhaolongisme/p/23881942)（作者自测）
- [人生攻略研究所：M5 Max + Splash 1.7.6 + DFlash2（Heretic Q6_K 衍生）](https://lifecheatslab.com/qwen4-35b-uncensored-mac-local-test)（作者自测）
- [Reddit：V100 32GB 上 4-bit 仅 3.4GB 显存起跑的缓存曲线](https://www.reddit.com/r/LocalLLaMA/comments/1ycnndz/qwen435ba3b_4bit_needs_only_34_gb_of_vram_34_toks/)（社区实测）
- [master-is-six：敏感感知混合精度量化（衍生权重）](https://huggingface.co/master-is-six/Qwen4-35B-A3B-Uncensored-GGUF) · [AMD 395 1M 视频转述](https://aipick.news/items/iu5ghbnaizv4ld6mroteqvacj)

- **[作者自测仓库：RTX 5090 Laptop 24GB](https://github.com/lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB)**（原始 `results.json`、复现脚本、8 张图表）
- [Unsloth 官方 Qwen4 指南](https://unsloth.ai/docs/models/qwen4) 与 [模型仓库](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF)
- [ggml-org 官方 GGUF](https://huggingface.co/ggml-org/Qwen4-35B-A3B-GGUF)
- [Strata PR #7774](https://github.com/Niko1221/Strata/pull/7774)
- [Basalt PR #1263](https://github.com/jesdga95/basalt/pull/1263) · [PR #1258](https://github.com/jesdga95/basalt/pull/1258) · [issue #1256](https://github.com/jesdga95/basalt/issues/1256)
- [UnsignedChad/qwen4-freetoken-mtp](https://github.com/UnsignedChad/qwen4-freetoken-mtp)
- [Jfish123 16GB](https://huggingface.co/Jfish123/Qwen4-35B-A3B-Smart-16GB-GGUF) · [256K](https://huggingface.co/Jfish123/Qwen4-35B-A3B-256K-16GB-GGUF)
- [llamaperf RTX 3090 报告](https://llamaperf.com/report/61a14a43-e42d-4358-9f70-664768f3463a) · [llamaperf Qwen4 模型页](https://llamaperf.com/model/qwen4)（110+ 社区报告）
- [TokenSpeed PR #4173](https://github.com/lightseekorg/tokenspeed/pull/4173) · [sgl-amd PR #254](https://github.com/sgl-project/sgl-amd-mono/pull/254) · [Dynamo PR #20058](https://github.com/ai-dynamo/dynamo/pull/20058)
- **[Magnitude 官方 benchmark（v0.3.20，开发者自测）](https://magnitude.dev/benchmarks#qwen4)** · [GitHub 仓库](https://github.com/magnitudedev/magnitude) · [NVFP4 模型（HF）](https://huggingface.co/magnitudedev/Qwen4-35B-A3B-GGUF) · [本仓逐项照录表](community/magnitude-v0320-nvfp4/README.md)（⚠️ 纵向提速 + SSD 流式口径，非引擎横比）

**2026-12-06 新增来源（个人仓库 / 社区实测）**
- [sfumato-ai/seppia](https://github.com/sfumato-ai/seppia)（C++20/CUDA，24GiB 单卡 1M 上下文）
- [tonyd2wild/Qwen4-35B-A3B-RTX3090](https://github.com/tonyd2wild/Qwen4-35B-A3B-RTX3090) · [Tech2wild W4A16-FP8PLE](https://huggingface.co/Tech2wild/Qwen4-35B-A3B-W4A16-FP8PLE)
- [Mykola Aleksandrov：5090 Strata vs llama.cpp](https://www.mykolaaleksandrov.dev/posts/2026/12/strata-vs-llamacpp-qwen4)
- [Gian Luca Bailo：2014 Xeon + Strata vs llama.cpp](https://wpnews.pro/news/qwen4-on-a-2014-xeon-reaches-104-tokens-per-second-strata-against-llama-cpp)
- [Strata 4090D 24G 中文实测](https://mp.weixin.qq.com/s?__biz=MzAxNDMyODIzNA==&mid=2453330553&idx=1&sn=0d2a00ebe72030090615618856dbce3b)
- [oMLX 社区 M5 Max / M3 Ultra / M4 Pro](https://getrigbase.com/models/qwen4-35b-a3b/) · [QDNA 部署综述](https://qdna.fr/en/blog/qwen4-27b-qwen4-max)
- [AtomicChat Uncensored GGUF 质量数据](https://huggingface.co/datasets/AtomicChat/Qwen4-35B-A3B-Uncensored-GGUF-public-metrics)（编辑版，KLD 不与 Unsloth 原版混算）

> 采集日期：2026-12-04，2026-12-06 增补。引擎和量化更新很快，引用数字请以链接原文为准。⚠️ 跨来源数字不可混算；峰值（短提示+块扩散草稿）与常规长上下文 decode 不是同一口径。

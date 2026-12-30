# Qwen4-35B-A3B 实测矩阵：量化 × 硬件 × 引擎

![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue?style=flat-square) ![Stars](https://img.shields.io/github/stars/lifeidle/qwen4-35b-a3b-benchmarks?style=flat-square) ![Last commit](https://img.shields.io/github/last-commit/lifeidle/qwen4-35b-a3b-benchmarks?style=flat-square) ![238 data rows](https://img.shields.io/badge/238-data%20rows-blue?style=flat-square) ![116 engines](https://img.shields.io/badge/116-engines-purple?style=flat-square) ![9 charts](https://img.shields.io/badge/9-charts-orange?style=flat-square) ![15 quant families](https://img.shields.io/badge/15-quant%20families-green?style=flat-square)

[English](README.md) · 简体中文

## 三图速览：选模型 → 定引擎和量化 → 看实测速度

### ① 选模型：量化后还能跑多少分（三仓统一首图）

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/unified/local-quant/unified-quant-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/unified/local-quant/unified-quant-light.png">
  <img src="assets/unified/local-quant/unified-quant-light.png" alt="量化后推测跑分：GGUF 体积 × 满血分 × 逐档保真度">
</picture>

### ② 定引擎和量化档：按你的显存对号入座

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/decision/hardware-map-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/decision/hardware-map.png">
  <img src="assets/decision/hardware-map.png" alt="硬件速查地图：显存档位 × 引擎族 × 速度区间">
</picture>

### ③ 看实测速度：设备 × 量化模型 × 引擎

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/decision/speed-by-hardware-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/decision/speed-by-hardware.png">
  <img src="assets/decision/speed-by-hardware.png" alt="全量实测解码速度：设备 × 量化模型 × 引擎（233 条单流）">
</picture>
### ④ 同体积量化质量对比：保真度实测（KLD ↓ / Top-1 ↑）

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/unified/quality/quality-compare-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/unified/quality/quality-compare.png">
  <img src="assets/unified/quality/quality-compare.png" alt="同体积量化质量对比：Mean KLD、Top-1 与 PPL 漂移">
</picture>

> 同协议分组内可直接横比，⚠ 跨协议组仅作方向参考；逐条数值与来源见 [quality/data.json](assets/unified/quality/data.json)。



> 238 条实测（社区/一手 208、官方/机构 30），每条带三层标签 L1 硬件/显存 × L2 量化 × L3 引擎；⚠ = 衍生权重 / 短提示峰值 / SSD 流式等特殊口径，聚合吞吐不进单流；图① 为方向性估算，口径见 [data.json](assets/unified/local-quant/data.json)。交互：[量化选型](assets/unified/local-quant/interactive.html) · [硬件速查](assets/hardware-guide.html) · [离线矩阵](assets/matrix3d.html) · [在线 4D 矩阵](https://models.specul.com/benchmark/matrix4d.html) · 逐条数据：[BENCHMARKS](assets/BENCHMARKS.md)

**关键词 / Keywords:** Qwen4-35B-A3B benchmark, quantization matrix, speed and quality comparison, GGUF, Unsloth, llama.cpp, Basalt, Strata, vLLM, SGLang, TokenSpeed, FreeToken, RTX 3090, RTX 5090, RTX 5060 Ti, V100, Mac M5, MI355X, B200, MTP, Engram, HIP EP, Emerald, Strix Halo, 千问4 量化 速度 对比.

> 本仓主体是公开实测的「量化档 × 硬件 × 引擎」速查表与明细（见下方及 [BENCHMARKS.md](assets/BENCHMARKS.md)），图表均支持明暗主题。

**先看这张：按档位选路线**

| 档位 | 首选路线 | 代表解码速度 | 关键限制 |
| --- | --- | --- | --- |
| **≤12GB** | UD-IQ2_XXS + llama.cpp，Engram 表留 SSD | 24–104 tok/s；8GB+大内存 95；Magnitude 77 ⚠ | 2-bit 质量下降；专家多数落 CPU/RAM |
| **16GB** | UD-Q4_K_XL + llama.cpp / Basalt Ada；seppia 短提示 | 43–120 tok/s；Hybrid MTP 114.3 | Ada 构建非上游；受 KV 与锁页上限影响 |
| **24GB** | UD-IQ4_XS + llama.cpp/MTP；Strata；Basalt NVFP4；FreeToken | 109–344 tok/s；Basalt 344 / Strata 265（5090 Laptop 同机） | 长 prefill 用 llama.cpp；8 并发聚合勿与单流混算 |
| **32GB+** | NVFP4 + MTP（Basalt）；UD-Q4_K_XL + MTP | 224–351 tok/s | 对话/结构化口径不同，别和短提示峰值混算 |
| **统一内存** | Strata Metal / oMLX / Splash / Emerald / HIP EP；Magnitude ⚠ | 36–230 tok/s；Emerald solo 208–213 | SSD 会话与 mmap 依赖主机内存 |
| **服务器 / 多卡** | TokenSpeed MXFP4、SGLang+EAGLE、vLLM FP8 TP2；2×5060 Ti Strata | 153–673 tok/s | 并发与 ISL/OSL 不同，非单流横比 |

**完整明细（全部 238 条 · 一张表按档位归类 · 档内按代表速度降序）**

> 档位顺序：8GB → 10GB → 12GB → 16GB → 24GB → 32GB → 48GB+ → 统一内存 → 服务器 → 多卡；⚠ = 衍生权重 / 短提示峰值 / SSD 流式等特殊口径，聚合吞吐已注明、不进单流；来源列 #编号 对应 [BENCHMARKS](assets/BENCHMARKS.md) 的完整配置（含上下文 / Prefill / 显存）。

| <sub>档位</sub> | <sub>硬件</sub> | <sub>引擎</sub> | <sub>量化</sub> | <sub>解码 tok/s</sub> | <sub>质量 / 条件</sub> | <sub>来源</sub> |
|---|---|---|---|---|---|---|
| <sub>8GB</sub> | <sub>NVIDIA RTX 5060 Laptop 8GB（​Halcyon）</sub> | <sub>Halcyon（​PolyStrata fork +​ Basalt…</sub> | <sub>GSQ-​RCO IQ3_​XXS +​ Q8_​0 PLE 表</sub> | <sub>110–​130 @72K（​MTP 接受 ~54%）​；​长任务加权 113.7（​86 请求 /​ 65 分钟 /​ 370K）</sub> | <sub>13.1 GiB 内存 +​ 3.3 GiB swap（​8 GiB zram）​…</sub> | <sub><a href="https://github.com/Skyrayss/halcyon">#170 halcyon</a></sub> |
| <sub>8GB</sub> | <sub>NVIDIA RTX 5070 Laptop 8GB…</sub> | <sub>Mantissa 2.1.0（​8GB 笔记本专家驻留 +​ RAM…</sub> | <sub>GSQ-​RCO IQ3_​XXS…</sub> | <sub>code 113（​256 greedy token 中位）</sub> | <sub>+​32 GB RAM；​Thinking Off；​同文件实测 4× llama.cpp</sub> | <sub><a href="https://github.com/Rccrd12/mantissa">#148 mantissa</a></sub> |
| <sub>8GB</sub> | <sub>NVIDIA Jetson Orin Nano Super 8GB…</sub> | <sub>qwen4-​jetson（​移植 MTP 头 +​ 专家缓存 +​ N…</sub> | <sub>⚠ 2-​bit 专家 +​ F256…</sub> | <sub>Deployed F256 chat 13–​22 /​ Pruned C128c ~21–​30 /​ 流式 3–​4…</sub> | <sub>⚠ 7.4 GiB 可用统一内存；​NVMe swapfile（​禁用 zram 与 prompt cache）​…</sub> | <sub><a href="https://github.com/rohit01021998/qwen4-30B-A3B-jetson">#149 qwen4-​30B-​A3B-​jetson</a></sub> |
| <sub>8GB</sub> | <sub>NVIDIA RTX 3070 Ti 8GB（​Strata P07）</sub> | <sub>Strata P07（​12 题确定性对照冠军）</sub> | <sub>AD-​IQ2 +​ DFlash-​2 exact</sub> | <sub>平均 150.38（​峰值 194.19，​编码 138.3–​194.2）</sub> | <sub>12/​12 PASS（​temperature=​0, seed=​42）​；​i7-​12700K +​ 16 GB DDR4…</sub> | <sub><a href="https://github.com/shento256/qwen4-35b-8gb-strata-p07">#165 qwen4-​35b-​8gb-​strata-​p07</a></sub> |
| <sub>8GB</sub> | <sub>8GB 显存游戏本（​Windows 便携包）</sub> | <sub>Qwen4-​8G-​Turbo 自研引擎（​Win64 便携包）</sub> | <sub>无审查混合精度（​⚠ 衍生）​+​ 多模态</sub> | <sub>峰值 186.67 tok/​s（​标题口径，​未列条件）​；​99.80% Agent 前缀缓存</sub> | <sub>⚠ ⚠ 无审查衍生版；​峰值口径、​无第三方复现；​HF 便携包 TRIPqing/​Qwen4-​8G-​Turbo-​Win64</sub> | <sub><a href="https://github.com/appergb/Qwen4-8G-Turbo">#114 Qwen4-​8G-​Turbo</a></sub> |
| <sub>8GB</sub> | <sub>NVIDIA RTX 2070 8GB（​sm_​75…</sub> | <sub>qwen4-​cuda（​C+​+​17/​CUDA 分层专家缓存）</sub> | <sub>UD-​IQ2_​XS +​ DFlash2…</sub> | <sub>115.49（​M=​1 无投机 64.98）​；​UD-​IQ4_​XS 66.94</sub> | <sub>96/​96 greedy 精确；​WSL2 同卡 81.83…</sub> | <sub><a href="https://github.com/suzuenhasa/qwen4-cuda">#153 qwen4-​cuda</a></sub> |
| <sub>8GB</sub> | <sub>RTX 3070 Ti 8GB +​ 32GB RAM</sub> | <sub>Atomic Engine r3…</sub> | <sub>Q4_​K_​M（​同 UD-​Q4_​K_​M 文件换引擎）</sub> | <sub>Atomic 70.4（​HTTP）​/​ 79.85–​82（​直接）​vs Strata plain 51.22；​1.4×</sub> | <sub>MTP 接受率 ~98%（​代码任务 251/​257）​；​单请求串行…</sub> | <sub><a href="https://dev.to/8gblab/qwen4-35b-a3b-hits-704-toks-on-8gb-vram-swapping-the-engine-not-the-quantization-gave-a-14x-40ce">#70 dev.to</a></sub> |
| <sub>8GB</sub> | <sub>AMD RX 7600 XT 8GB +​ Ryzen 7 7840H Radeo…</sub> | <sub>Strata 0.2.41（​dGPU 主引擎 +​ iGPU 常驻…</sub> | <sub>GSQ-​RCO IQ3_​XXS +​ Strata q4-​li…</sub> | <sub>64.1 @7.4K /​ 55.8 @24.6K</sub> | <sub>RX 7600 XT OCuLink 外接；​780M 做图片识别器 0 占独显；​全网首试组合</sub> | <sub><a href="https://github.com/timbiliker/amd-yes-with-strata">#163 amd-​yes-​with-​strata</a></sub> |
| <sub>8GB</sub> | <sub>NVIDIA RTX 4060 Laptop 8GB…</sub> | <sub>Ada（​Rust 运行时 +​ 定制 CUDA 核）</sub> | <sub>Unsloth UD-​IQ4_​XS GGUF（​直读原分片）</sub> | <sub>长编码 53.5 中位（​64K，​5 次）</sub> | <sub>Lenovo LOQ 15IRX9 +​ i7-​13650HX +​ 24 GB RAM +​ NVMe；​41.239 s</sub> | <sub><a href="https://github.com/jrush-vj/ada-rust-8g">#147 ada-​rust-​8g</a></sub> |
| <sub>8GB</sub> | <sub>NVIDIA RTX 2050 Laptop 4GB…</sub> | <sub>Polystrata（​4GB 全驻留路线）</sub> | <sub>AD-​IQ2_​XS（​nvfp4 +​ q4_​0…</sub> | <sub>35.9–​39.5（​xsacc 64k medium）</sub> | <sub>4.0 s 启动；​1,064 VRAM experts；​12K 无 RAM 压力…</sub> | <sub><a href="https://github.com/FaiqSr/qwen4-polystrata">#196 qwen4-​polystrata</a></sub> |
| <sub>8GB</sub> | <sub>RTX 4070 Laptop 8GB +​ 16GB RAM</sub> | <sub>Atomic Engine（​PolyStrata fork…</sub> | <sub>AD-​IQ2_​XS（​AtomicChat 量化…</sub> | <sub>62.8 @2K /​ 58.5 @32K（​IQ2_​XS）​；​IQ3_​S 39.7/​37.6…</sub> | <sub>官方基准：​thinking off，​temp 0，​512 输出…</sub> | <sub><a href="https://github.com/atomicbot-ai/atomic-chat">#68 atomic-​chat</a></sub> |
| <sub>8GB</sub> | <sub>NVIDIA RTX 4050 Laptop 6GB（​Tachyon）</sub> | <sub>Tachyon（​C+​+​20/​CUDA/​AVX2/​Direct-​W…</sub> | <sub>UD-​Q3_​K_​XL（​2.54 GiB VRAM +​ 15.…</sub> | <sub>chat 48.25–​55.07 /​ C+​+​ 编码 41.36–​43.15（​llama.cpp 13 /​ 18）</sub> | <sub>Windows 11；​Ryzen 7 7435HS +​ 24 GB DDR5…</sub> | <sub><a href="https://github.com/SrijanSachan/Tachyon-Qwen4">#160 Tachyon-​Qwen4</a></sub> |
| <sub>8GB</sub> | <sub>Ryzen AI（​XDNA2 NPU）​+​ RTX 40xx 8GB +​ CPU…</sub> | <sub>Polymerase（​FastFlowLM CUDA 模块 +​…</sub> | <sub>Q4 +​ 21.7 GB mmap Engram 表…</sub> | <sub>1K 解码 35.4（​stock 13.2，​2.7×）</sub> | <sub>top-​1 一致 92–​98%；​NLL 变化 ±0.011 nats/​token；​Linux 实测</sub> | <sub><a href="https://github.com/tcsenpai/polymerase">#135 polymerase</a></sub> |
| <sub>8GB</sub> | <sub>RX 7600 8GB +​ 60GB RAM</sub> | <sub>llama.cpp HIP</sub> | <sub>Q4_​K_​XL，​q8_​0 KV，​-​-​n-​cpu-​moe 99</sub> | <sub>24–​31</sub> | <sub>16K/​33K/​61K/​130K 召回 4/​4；​TurboQuant KV 反慢 20%</sub> | <sub><a href="https://llamaperf.com/report/443fac61-2aa9-4480-8975-6ae88be0daa5">#31 llamaperf</a></sub> |
| <sub>8GB</sub> | <sub>NVIDIA GTX 1660 6GB（​Turing sm_​75）</sub> | <sub>llama.cpp（​GTX 1660 6GB 调优）</sub> | <sub>UD-​IQ2_​XXS（​23.4 GB 两分片）</sub> | <sub>decode 20.4</sub> | <sub>PCIe 3.0 x16，​130W；​31 GB 系统 RAM 承载其余权重</sub> | <sub><a href="https://github.com/MarcelGFranca/qwen4-1660-super">#161 qwen4-​1660-​super</a></sub> |
| <sub>10GB</sub> | <sub>RTX 3080 10GB +​ i7-​14700K +​ 64GB RAM…</sub> | <sub>Strata（​MTP 投机解码开）</sub> | <sub>Heretic v3 UD-​Q4_​K_​XL…</sub> | <sub>134.4 中位；​短提示 103.2–​109.3 write /​ 781.7–​852.8 read…</sub> | <sub>⚠ ⚠ 衍生量化（​Heretic v3）​；​每提示用全新随机 id 排除缓存；​10GB 卡装不下需系统内存</sub> | <sub><a href="https://llamaperf.com/report/db3beee3-4e1c-4c24-b956-1e4c2101740a">#91 llamaperf</a></sub> |
| <sub>12GB</sub> | <sub>RTX 3060 12GB +​ Ryzen 7 3700X +​ 96GB DDR…</sub> | <sub>llama.cpp b12973 CUDA 12.4</sub> | <sub>UD-​Q4_​K_​M +​ MTP Q8_​0…</sub> | <sub>16.04（​默认）​→ 28.08（​Q8 KV）​→ 40.49（​n-​max2 +​ b1024 +​ cache5120）​…</sub> | <sub>120K needle 6/​6；​冷启动读盘 87s；​系统内存峰值 25–​38GB</sub> | <sub><a href="https://blog.757688.xyz/qwen4-35b-a3b-local-test-rtx-3060-12gb-40-tps-guide">#N2 玩客笔记</a></sub> |
| <sub>12GB</sub> | <sub>RTX 3060 12GB +​ 32GB DDR4</sub> | <sub>Basalt（​MTP 投机，​4 draft tokens）</sub> | <sub>UD-​Q4_​K_​XL（​⚠ abliterated 无审查微调…</sub> | <sub>75.0 tok/​s gen；​prefill 2000</sub> | <sub>⚠ ⚠ 衍生权重（​abliterated 微调）​；​单一用户报告推荐配置，​无详细方法/​质量评测…</sub> | <sub><a href="https://llamaperf.com/report/4b1396af-d58c-4f9c-a5d4-561527b44e1a">#96 llamaperf</a></sub> |
| <sub>12GB</sub> | <sub>AMD Radeon RX 6700 XT 12GB…</sub> | <sub>ocak（​内建 Web UI，​Vulkan 后端）</sub> | <sub>UD-​IQ4_​XS（​29.8 GiB）​+​ 原生 MTP</sub> | <sub>101（​512-​token bench，​默认 MTP +​ prompt lookup）​；​~78–​84 长上下文</sub> | <sub>RX 7600 XT 16GB 同引擎 880–​960 prefill；​空闲释放 GPU 回 ~29 W</sub> | <sub><a href="https://github.com/Mechres/ocak">#193 ocak</a></sub> |
| <sub>12GB</sub> | <sub>NVIDIA RTX 3060 12GB…</sub> | <sub>strata-​relic（​Strata v0.2.37 fork…</sub> | <sub>GSQ-​RCO IQ3_​XXS（​14.03 GB）</sub> | <sub>160.83 pooled（​134.55 排除 copy /​ 388.44 copy 56.26 ms/​step）</sub> | <sub>⚠ ⚠ 本地跑 SC117 abliterated 变体；​7,168 scored tok…</sub> | <sub><a href="https://github.com/KyokoTanaami/strata-relic">#195 strata-​relic</a></sub> |
| <sub>12GB</sub> | <sub>NVIDIA RTX 5070 Ti Laptop 11.94 GiB…</sub> | <sub>Basalt 0.11.0（​.basalt 单文件）</sub> | <sub>Unbound v2.0 NVFP4 .basalt…</sub> | <sub>250K ctx 317（​decode）​；​短答 146–​204（​0.8.0 历史）</sub> | <sub>⚠ ⚠ Unbound v2.0 无审查衍生；​250K 召回 PASS；​0.9.0 修复长上下文 greedy 差异</sub> | <sub><a href="https://github.com/yyhhqq1234/qwen4-256k-basalt-deploy">#194 qwen4-​256k-​basalt-​deploy</a></sub> |
| <sub>12GB</sub> | <sub>NVIDIA RTX 3060 12GB +​ 32GB DDR4 +​ NVMe…</sub> | <sub>strata-​lab（​Strata +​ DFlash2）</sub> | <sub>UD-​IQ4_​XS /​ UD-​Q3_​K_​XL +​ DFlas…</sub> | <sub>温 5 负载均值 UD-​Q3_​K_​XL 116.60（​峰 177）​/​ UD-​IQ4_​XS 112.02…</sub> | <sub>llama.cpp 基线 75.7–​77.5；​UD-​IQ4_​XS 20.49G RAM…</sub> | <sub><a href="https://github.com/luisfelrib/strata-lab">#184 strata-​lab</a></sub> |
| <sub>12GB</sub> | <sub>RTX 4070 SUPER 12GB（​Windows 11）</sub> | <sub>JetBrains Strata fork…</sub> | <sub>Unsloth UD-​Q3_​K_​XL…</sub> | <sub>167 tok/​s 峰值（​长思考代码 162）​；​450K 时 162…</sub> | <sub>57/​100 JetBrains 私有编码基准（​持平 full server FP8）​…</sub> | <sub><a href="https://blog.jetbrains.com/junie/2026/12/qwen4-35b-junie-local">#99 JetBrains</a></sub> |
| <sub>12GB</sub> | <sub>RTX 3060 12GB +​ 16GB DDR4</sub> | <sub>invram-​run runtime…</sub> | <sub>Gauss8D 2.13-​bit experts…</sub> | <sub>86.5 平均（​32 floor–​136 peak）​；​plain ~73…</sub> | <sub>⚠ 2.13-​bit 极限量化：​WikiText-​2 KLD 0.57（​大量化 0.05–​0.26）​…</sub> | <sub><a href="https://llamaperf.com/report/93da2d0b-0f54-4929-889d-2d3a35fb0ea8">#89 llamaperf</a></sub> |
| <sub>12GB</sub> | <sub>Intel Arc B580 12GB（​Strata 定制版）</sub> | <sub>survivor-​os Strata Arc B580 定制…</sub> | <sub>Qwen4-​35B-​A3B（​Strata 定制）</sub> | <sub>126 tok/​s 短提示（​92 @4K；​91 @32K；​优化前 103/​82/​79）</sub> | <sub>34.0→30.0 ms/​step（​+​22%）​；​同卡 12 GB 不溢出</sub> | <sub><a href="https://github.com/survivor-os/qwen4-strata-arc-b580-faster">#231 qwen4-​strata-​arc-​b580-​faster</a></sub> |
| <sub>12GB</sub> | <sub>RTX 4070 12GB /​ 4070+​3060</sub> | <sub>Strata 0.2.26 vs llama.cpp b1297…</sub> | <sub>ggml-​org Q4_​K_​M</sub> | <sub>104（​Strata 单卡）​vs 46.5（​llama）​；​双卡 75 vs 21</sub> | <sub>2014 Xeon X99 +​ 128GB DDR3；​Strata 2.9 J/​token vs llama 4.5</sub> | <sub><a href="https://wpnews.pro/news/qwen4-on-a-2014-xeon-reaches-104-tokens-per-second-strata-against-llama-cpp">#27 Gian Luca…</a></sub> |
| <sub>12GB</sub> | <sub>RTX 3060 12GB +​ 32GB RAM</sub> | <sub>Magnitude v0.3.20（​开发者自测）</sub> | <sub>NVFP4（​RadixArk ModelOpt）​44GB…</sub> | <sub>77（​旧版 46，​纵向 +​67%）</sub> | <sub>⚠️同上口径；​PCIe 3.0 SSD 流式，​非第三方、​非横比</sub> | <sub><a href="community/magnitude-v0320-nvfp4/README.md">#45 Magnitude</a></sub> |
| <sub>12GB</sub> | <sub>RTX 3060 12GB +​ i5-​14600K +​ 32GB RAM</sub> | <sub>llama.cpp master</sub> | <sub>UD-​IQ2_​XXS（​权重 11.9GB…</sub> | <sub>37 → 60（​MoE缓存）​→ ~71（​KV q8_​0/​q4_​0 +​ MTP n=​1）</sub> | <sub>个人 54 题测试集表现优于此前所有本地模型；​agent 任务可用</sub> | <sub><a href="https://jeena.net/qwen4-35b-a3b">#N1 Jeena 个人博客</a></sub> |
| <sub>12GB</sub> | <sub>AMD Radeon RX 6700 XT 12GB…</sub> | <sub>llama.cpp Vulkan RADV（​-​ot 专家路由）</sub> | <sub>UD-​IQ1_​M（​10.08 GiB）​all-​vram +​…</sub> | <sub>48.3（​UD-​IQ1_​M）​；​UD-​IQ1_​S 46.1；​UD-​IQ2_​XXS 21.7（​10.6GiB 悬崖）</sub> | <sub>10.08 GiB 全驻留 71 W；​10.6 GiB 可用 VRAM 悬崖：​prefill 1,067→131、​d…</sub> | <sub><a href="https://github.com/DeaSTL/6700xt-llm-benchmarks">#180 6700xt-​llm-​benchmarks</a></sub> |
| <sub>16GB</sub> | <sub>Tesla V100-​SXM2-​16GB…</sub> | <sub>llama.cpp b12973 CUDA 12.4</sub> | <sub>UD-​Q4_​K_​M +​ MTP Q8_​0</sub> | <sub>128K 69.47（​cache 7424MiB）​；​256K 55.20（​cache 4608MiB）</sub> | <sub>MTP 接受率 52–​54%；​1024 生成预算全用于思考；​满长文检索 not_​run</sub> | <sub><a href="https://blog.757688.xyz/qwen4-35b-a3b-local-test-rtx-3060-12gb-40-tps-guide">#N3 玩客笔记</a></sub> |
| <sub>16GB</sub> | <sub>AMD Radeon RX 9070 XT 16GB…</sub> | <sub>SolemnLlama（​tuned llama-​server V…</sub> | <sub>TQ2_​0 重打包 +​ 嫁接 MTP 头 +​ q2/​q3/​q…</sub> | <sub>chat 76–​78 /​ coding 87–​97（​旧 39）​；​103K 提示预填 866–​1,835</sub> | <sub>Ryzen 7 5800X；​PPL 1.5523→1.5542（​±0.0146）</sub> | <sub><a href="https://github.com/SeldomSolemn/SolemnLlama">#162 SolemnLlama</a></sub> |
| <sub>16GB</sub> | <sub>NVIDIA RTX 5080 16GB…</sub> | <sub>Basalt 0.11.0+​（​spec 32，​mr8…</sub> | <sub>Heretic-​Calib NVFP4 Basalt…</sub> | <sub>会话 406 /​ structured 1,622（​1,628 warm…</sub> | <sub>⚠ GPTQ 校准 NVFP4 KLD 0.0467 /​ Top-​1 93% /​ PPL 比率 0.999…</sub> | <sub><a href="https://github.com/ouroborosofficial/qwen4-35b-16gb-recipe">#185 qwen4-​35b-​16gb-​recipe</a></sub> |
| <sub>16GB</sub> | <sub>AMD RX 9070 XT 16GB（​RDNA4 gfx1201…</sub> | <sub>Radiance 2.9.0 [EXP]…</sub> | <sub>gostar77 IQ5R-​DF2…</sub> | <sub>373.7 HumanEval+​ 平均 /​ 553.6 峰值；​16 并发聚合 944.2（​318.2W，​0 错误）</sub> | <sub>AIME 2025 93.33%（​28/​30 @268.5 tok/​s）​；​评分 5/​5…</sub> | <sub><a href="https://llamaperf.com/report/d772e82c-bb71-47a5-a62d-8c8c168fe34e">#67 llamaperf</a></sub> |
| <sub>16GB</sub> | <sub>NVIDIA RTX 5080 16GB…</sub> | <sub>Basalt 0.11.0（​gmake daily，​256K）</sub> | <sub>STQ 2.5 v3 pack（​26.5 GB，​全专家驻卡）</sub> | <sub>679 write /​ 601 total（​关推理）​；​499 /​ 463（​开推理）</sub> | <sub>12/​12 程序完成；​STQ 2.5 v3 KLD 0.166 vs NVFP4 0.072（​同协议）</sub> | <sub><a href="https://github.com/JacobHaig/locallm">#173 locallm</a></sub> |
| <sub>16GB</sub> | <sub>PlayStation 5（​PS5 Linux，​RDNA2 Vulkan…</sub> | <sub>PS5 Linux Vulkan…</sub> | <sub>Swift-​Qwen4-​35B-​A3B GGUF…</sub> | <sub>写作 ~97–​100；​文件编辑 n-​gram 150–​200；​预填 430–​550</sub> | <sub>同机 PS5LM ~30、​llama.cpp PS5 Linux 53–​68；​Glimmer 1.5 同机 ~19</sub> | <sub><a href="https://github.com/ilukinov/ps5-linux-llm">#130 ps5-​linux-​llm</a></sub> |
| <sub>16GB</sub> | <sub>RTX 4060 Ti 16GB（​Ada sm_​89）</sub> | <sub>Basalt 0.5.7 社区 Ada 构建</sub> | <sub>UD-​Q4_​K_​XL v3（​含 MTP drafter）</sub> | <sub>65.7 @8K int8；​58.6 @32K k8v4；​52.5 @128K；​46.9 @256K…</sub> | <sub>Hybrid MTP 8K：​code 99.6（​depth2）​/​ json 114.3（​depth3）​…</sub> | <sub><a href="community/rtx4060ti-16gb-basalt/README.md">#36 社区 #2</a></sub> |
| <sub>16GB</sub> | <sub>AMD Radeon RX 9070 XT 16GB…</sub> | <sub>Strata 0.2.28（​strata-​q4-​lite 0.1…</sub> | <sub>Unsloth UD-​IQ3_​XXS +​ MTP…</sub> | <sub>512K 短 112.5 /​ 404K 82.3；​256K 短 130.1–​133.7…</sub> | <sub>32GB 单通道 DDR5-​6000；​512K 缓存后续轮 88.4 /​ TTFT 0.241 s</sub> | <sub><a href="https://github.com/Slocean/qwen4-35b-rx9070xt-512k">#166 qwen4-​35b-​rx9070xt-​512k</a></sub> |
| <sub>16GB</sub> | <sub>AMD Radeon RX 9070 XT 16GB…</sub> | <sub>Qwen4-​HIP（​C+​+​20/​HIP ROCm 10.2…</sub> | <sub>EXL3 v3 16GB（​Trellis Engram 10…</sub> | <sub>320K 实时 sampled 351.3 /​ greedy 346.6；​512K 346.4</sub> | <sub>Core Ultra 5 230F +​ 22 GiB RAM；​4 流并发 322.5 /​ TTFT 72.9 ms…</sub> | <sub><a href="https://github.com/hibobmaster/9070XT-Qwen4-35B-A3B-EXL3">#167 9070XT-​Qwen4-​35B-​A3B-​EXL3</a></sub> |
| <sub>16GB</sub> | <sub>NVIDIA RTX 5060 Ti 16GB +​ 64GB RAM…</sub> | <sub>Strata 0.2.37 +​ dflash2…</sub> | <sub>CUSTOM-​NVFP4 +​ PLE IQ4_​NL…</sub> | <sub>139 /​ 173 /​ 170（​512-​token 3 次；​峰值 173；​streaming 132–​165）</sub> | <sub>64GB RAM 下比 32GB 提升 13%（​峰值 153→173）​…</sub> | <sub><a href="https://github.com/KGuile/strata-qwen4-nvfp4-5060ti">#182 strata-​qwen4-​nvfp4-​5060ti</a></sub> |
| <sub>16GB</sub> | <sub>NVIDIA RTX 4060 Ti 16GB +​ Ryzen 7 9700X…</sub> | <sub>PolyStrata v0.2.20-​poly.16-​rc.3…</sub> | <sub>dealignai Q4_​K_​M…</sub> | <sub>短中代码 99.4–​118.8（​峰值 120.3）​；​中文深度思考 129.2…</sub> | <sub>⚠ 488K 15/​15 满分；​全程 0 内存压力；​⚠ 去审查 Q4_​K_​M +​ 定制引擎分支</sub> | <sub><a href="https://github.com/Drwho9726/qwen4-16gb-512k-steady">#109 qwen4-​16gb-​512k-​steady</a></sub> |
| <sub>16GB</sub> | <sub>NVIDIA Tesla V100-​SXM2 16GB…</sub> | <sub>Strata（​V100 调优分支）</sub> | <sub>3-​bit GGUF +​ DFlash-​2</sub> | <sub>295 tok/​s（​153 无草稿）</sub> | <sub>Xeon E5-​2660 v4 +​ 64 GB RAM +​ CUDA 12.9；​同仓 Glimmer 88</sub> | <sub><a href="https://github.com/Abdelhayali/strata-v100">#150 strata-​v100</a></sub> |
| <sub>16GB</sub> | <sub>NVIDIA RTX 5060 Ti 16GB +​ 64GB DDR5-​5200…</sub> | <sub>Strata 0.2.33（​engine 0.1.83…</sub> | <sub>Hybrid：​RadixArk NVFP4 路由专家 +​ U…</sub> | <sub>prose 126.1 /​ new code 174.2 /​ code edit 268.2…</sub> | <sub>同一台 5060 Ti 16GB 的专家 A/​B；​agents 1/​2/​4/​6 =​ 24/​26/​43/​66 s…</sub> | <sub><a href="https://github.com/CheneyX2000/qwen4-strata-16gb">#108 qwen4-​strata-​16gb</a></sub> |
| <sub>16GB</sub> | <sub>NVIDIA RTX 5060 Ti 16GB…</sub> | <sub>Basalt 0.11.0（​sm_​120 专用核 +​ PCIe…</sub> | <sub>STQ 3.0 bpw pack（​256K 上下文）</sub> | <sub>code 207 /​ reasoning 268 /​ prose 143…</sub> | <sub>16 GB RAM；​3-​bit Top-​1 92.0%（​前版 93.9%）​…</sub> | <sub><a href="https://github.com/L4TN/qwen4-35b-a3b-5060ti">#151 qwen4-​35b-​a3b-​5060ti</a></sub> |
| <sub>16GB</sub> | <sub>AMD Radeon RX 9070 XT 16GB…</sub> | <sub>Strata 0.1.84（​HIP，​Windows）</sub> | <sub>Unsloth UD-​IQ4_​XS…</sub> | <sub>151.0（​engine；​150.4 /​ 151.6）​；​波动 68–​263 随机器状态</sub> | <sub>⚠ 视觉开启；​⚠ abliterated 去审查衍生权重；​同机 UD-​Q4_​K_​XL 不稳定</sub> | <sub><a href="https://github.com/kaze985/qwen4-35b-strata-tuning">#112 qwen4-​35b-​strata-​tuning</a></sub> |
| <sub>16GB</sub> | <sub>AMD Radeon RX 9060 XT 16GB…</sub> | <sub>Radiance（​Linux RDNA4 Docker）</sub> | <sub>Qwen4-​35B-​A3B（​Radiance…</sub> | <sub>约 145 @256K（​1M 配置 ~120；​Vulkan llama.cpp 35–​44）</sub> | <sub>短提示下上下文几乎不影响速度（​冷专家最少使用）​；​1M 档 i4r 缓存 +​ 磁盘专家降速</sub> | <sub><a href="https://github.com/pedrohrqe/qwen4-local-rx9060xt">#230 qwen4-​local-​rx9060xt</a></sub> |
| <sub>16GB</sub> | <sub>RTX 5060 Ti 16GB（​sm_​120，​31 GiB RAM）</sub> | <sub>tqLLM 3.0.0（​YTan2000）</sub> | <sub>TQT（​4.125 bpw，​29.21 GiB）​+​ MTP</sub> | <sub>79.7–​84.9 @2K /​ 71.3–​74.4 @7K /​ 40.8–​43.0 @27K…</sub> | <sub>vs 2.0.0 提速 1.40×（​7K decode）​；​16GB DFlash2 多轮 0 Xid/​OOM</sub> | <sub><a href="https://tqllm.com/performance.html">#85 tqLLM</a></sub> |
| <sub>16GB</sub> | <sub>Tesla V100 16GB（​sm_​70，​单卡）</sub> | <sub>tqLLM 3.0.0（​YTan2000）</sub> | <sub>TQ_​XS（​FNT-​512，​25.32 GiB）​+​ MTP…</sub> | <sub>157.7 @8K /​ 127.8 @128K；​峰值 237.1</sub> | <sub>vs 2.0.0 提速 2.97×（​128K decode 2.10× /​ wall 1.89×）​…</sub> | <sub><a href="https://tqllm.com/performance.html">#84 tqLLM</a></sub> |
| <sub>16GB</sub> | <sub>AMD RX 9070 XT 16GB（​gfx1201…</sub> | <sub>LookAtMyQuant RDNA4 fork…</sub> | <sub>LookAtMyQuant 11.8 GB…</sub> | <sub>greedy MTP 123–​137；​采样 MTP 104–​113；​plain 81–​84…</sub> | <sub>较 stock ROCm 预填 9.3×；​AIME 95.3% /​ GPQA 95.3%（​18.6GB 档）</sub> | <sub><a href="https://github.com/mxft/lookatmyquant-rdna4">#128 lookatmyquant-​rdna4</a></sub> |
| <sub>16GB</sub> | <sub>AMD Radeon RX 6800 XT 16GB…</sub> | <sub>llama.cpp RDNA2 补丁栈（​f81a5a7…</sub> | <sub>UD-​IQ4_​XS /​ Q4_​K +​ DFlash2…</sub> | <sub>202 tok/​s–​203 编码（​草稿 KV q4_​0 后 205.4…</sub> | <sub>草稿 KV q4_​0 释放 +​214–​336 MiB VRAM；​230K 针召回 3/​3；​568 MiB 空闲显存</sub> | <sub><a href="https://github.com/jrv-f/qwen4-rx6800xt">#221 qwen4-​rx6800xt</a></sub> |
| <sub>16GB</sub> | <sub>RTX 5080 Laptop 16GB…</sub> | <sub>Google LiteRT-​LM…</sub> | <sub>LiteRT-​LM 单文件 .litertlm：​Q3…</sub> | <sub>5080 Laptop Q2 125 tok/​s（​256K 零 OOM）​；​4090 Q4 198</sub> | <sub>官方称单 token 常规解码、​未启用 MTP；​Q3 HumanEval 92.1%…</sub> | <sub><a href="https://www.163.com/dy/article/LEC4GP6G0511CPVM.html">#101 快科技</a></sub> |
| <sub>16GB</sub> | <sub>AMD BC-​250 16GB UMA（​Vulkan/​RADV…</sub> | <sub>PreonStar（​p36-​bench 2,048-​token…</sub> | <sub>BCQ-​M（​SealKV K4V2 64K）</sub> | <sub>105.3（​纯 decode）​；​MTP-​4× 194.2–​197.6 greedy（​chat 149.0 med…</sub> | <sub>BCQ v3.0 同机 94.2 /​ MTP 1-​slot 143.6；​q36 同机 61.60…</sub> | <sub><a href="https://github.com/Trecto34/PreonStar">#178 PreonStar</a></sub> |
| <sub>16GB</sub> | <sub>AMD RX 9070 XT 16GB（​RDNA4，​ROCm 7.2…</sub> | <sub>Strata v0.2.33（​amd-​one route）</sub> | <sub>ISTA-​DASLab GSQ-​RCO IQ3_​XXS…</sub> | <sub>171.3 tok/​s（​HumanEval+​ avg；​295.5 med /​ 325.0 peak）</sub> | <sub>HumanEval+​ 94.51% Base /​ 90.85% Plus…</sub> | <sub><a href="https://llamaperf.com/report/77a01365-7fc2-41e4-b0ba-55fcc650c79c">#98 llamaperf</a></sub> |
| <sub>16GB</sub> | <sub>NVIDIA RTX 5060 Ti 16GB +​ 64GB DDR5-​5200…</sub> | <sub>Strata 0.2.33（​engine 0.1.83…</sub> | <sub>Strata Ultra 专家包（​基线）</sub> | <sub>prose 76.5 /​ new code 109.8 /​ code edit 153.8…</sub> | <sub>同机对照 Hybrid 的基线（​Hybrid 解码 1.42–​1.74×）​；​专家槽 2,483</sub> | <sub><a href="https://github.com/CheneyX2000/qwen4-strata-16gb">#107 qwen4-​strata-​16gb</a></sub> |
| <sub>16GB</sub> | <sub>RTX 5060 Ti 16GB</sub> | <sub>Basalt</sub> | <sub>NVFP4 pack +​ MTP</sub> | <sub>104 对话 /​ 139 结构化 /​ 100 散文</sub> | <sub>专家命中率 99.5%</sub> | <sub><a href="https://github.com/jesdga95/basalt/pull/1263">#6 PR #1263</a></sub> |
| <sub>16GB</sub> | <sub>AMD Radeon RX 7800 XT 16GB…</sub> | <sub>squid7800xt（​单二进制 Zig +​ Vulkan Co…</sub> | <sub>AdrienBrault/​Swift-​Qwen4-​35B-​A…</sub> | <sub>136.07 tok/​s Swift xhigh 中位（​Base default 164.75–​166.10…</sub> | <sub>128/​128 dflashcheck；​640×320 视觉 220 ms…</sub> | <sub><a href="https://github.com/nife1060/squid7800xt">#216 squid7800xt</a></sub> |
| <sub>16GB</sub> | <sub>RTX 4080 SUPER 16GB</sub> | <sub>Seppia v0.6.3（​Windows 原生）</sub> | <sub>UD-​IQ4_​XS +​ Seal2 +​ DFlash2…</sub> | <sub>127.50</sub> | <sub>三轮端到端中位 100.03 tok/​s；​首 token P50 219.6 ms；​需释放主机内存</sub> | <sub><a href="community/rtx4080super-seppia/README.md">#39 社区实测</a></sub> |
| <sub>16GB</sub> | <sub>AMD Radeon RX 6800 16GB（​NoTensorStrata）</sub> | <sub>NoTensorStrata（​无张量核心 Strata 分支）</sub> | <sub>GSQ-​RCO IQ3_​XXS +​ DFlash2 +​ nv…</sub> | <sub>114.0–​122.2（​56.5% 接受率）</sub> | <sub>Ryzen 7 5800X3D +​ 64 GB DDR4；​20/​20 needle 至 200K、​4/​4 工具调用…</sub> | <sub><a href="https://github.com/fgroo/NoTensorStrata">#174 NoTensorStrata</a></sub> |
| <sub>16GB</sub> | <sub>RTX 5080 16GB</sub> | <sub>llama.cpp</sub> | <sub>UD-​IQ2_​XXS +​ IQ4_​NL Engram</sub> | <sub>~120</sub> | <sub>2-​bit，​质量下降</sub> | <sub><a href="https://huggingface.co/Jfish123/Qwen4-35B-A3B-Smart-16GB-GGUF">#10 Jfish123</a></sub> |
| <sub>16GB</sub> | <sub>AMD Radeon RX 7800 XT 16GB +​ 96GB DDR4…</sub> | <sub>RedStrata（​gfx1101 Wave32 ROCm 10…</sub> | <sub>q4_​lite /​ Unbound…</sub> | <sub>97.3 Python code /​ 84.7 日语思考；​99.6–​116.3 热缓存；​41K 仍 83.9</sub> | <sub>Windows 11；​hipBLASLt 100500 调谐表 0 prefill fallback…</sub> | <sub><a href="https://github.com/dai8647/RedStrata">#176 RedStrata</a></sub> |
| <sub>16GB</sub> | <sub>NVIDIA RTX 5060 Ti 16GB（​cuTile 纯核）</sub> | <sub>qwen4-​cutile（​全部 GPU 算子为 cuTile 核…</sub> | <sub>稠密 int8 +​ 专家 int4…</sub> | <sub>单流 ~115（​开 MTP）​/​ ~73（​无 MTP）</sub> | <sub>仅 16GB 单卡；​其余专家驻主机内存</sub> | <sub><a href="https://github.com/sjjeong94/qwen4-cutile">#144 qwen4-​cutile</a></sub> |
| <sub>16GB</sub> | <sub>AMD BC-​250 16GB UMA（​q36，​UD-​IQ2_​XXS）</sub> | <sub>q36（​自研 Vulkan/​CPU 引擎，​BC-​250 快路径）</sub> | <sub>Unsloth UD-​IQ2_​XXS +​ Q8_​0 K…</sub> | <sub>61.60（​纯 decode）​；​adaptive MTP（​2–​8）​114.81</sub> | <sub>同机 PreonStar 另列（​105.3）​；​Muse DFlash2 支持见 docs</sub> | <sub><a href="https://github.com/Ninnix/q36">#179 q36</a></sub> |
| <sub>16GB</sub> | <sub>NVIDIA RTX 4080 16GB…</sub> | <sub>Augur（​预测式 MoE 卸载 +​ 1207 MTP…</sub> | <sub>RadixArk Qwen4-​35B-​A3B NVFP4…</sub> | <sub>114.5 tok/​s 40 题总均（​113.7 中位；​Plain LRU 93.2…</sub> | <sub>较 LRU +​22.9%（​40/​40 胜）​；​pinned PLE 44 GB RAM 或 ~25 GB RAM +​…</sub> | <sub><a href="https://github.com/R4ZZ3/Augur">#207 Augur</a></sub> |
| <sub>16GB</sub> | <sub>AMD Radeon RX 9070 XT 16GB…</sub> | <sub>Caldera fork（​H64/​D275 HIP 内核…</sub> | <sub>Pumita 2.75 D275 mixed…</sub> | <sub>93.39 tok/​s 直接 PLE 读（​76.00 含 prompt 时间；​早期开发版无投机解码）</sub> | <sub>8,128 位置 KL vs BF16：​H64 0.16817 /​ D275 0.10889…</sub> | <sub><a href="https://github.com/casanovaalonso/pumita">#225 pumita</a></sub> |
| <sub>16GB</sub> | <sub>RTX 5080 16GB</sub> | <sub>llama.cpp</sub> | <sub>UD-​IQ1_​M +​ IQ4_​NL Engram</sub> | <sub>~89</sub> | <sub>1-​bit 类，​只为超长上下文</sub> | <sub><a href="https://huggingface.co/Jfish123/Qwen4-35B-A3B-256K-16GB-GGUF">#11 Jfish123</a></sub> |
| <sub>16GB</sub> | <sub>1× V100 16GB</sub> | <sub>Strata q4_​lite</sub> | <sub>UD-​Q4_​K_​M</sub> | <sub>77.8</sub> | <sub>—</sub> | <sub><a href="https://github.com/Niko1221/Strata/pull/7774">#13 PR #7774</a></sub> |
| <sub>16GB</sub> | <sub>Apple MacBook Pro M5 16GB…</sub> | <sub>dotori（​turbo 模式：​专家 prefetch +​ SS…</sub> | <sub>Qwen4 4bit dotori 16GB-​Mac…</sub> | <sub>turbo on：​chat 53.5 /​ code 63.2 /​ tool 66.9（​无 turbo 31.3…</sub> | <sub>SSD 流式路线（​7.2 GB 内存常驻）​；​48K 对话 19；​旧版无 turbo 17.4–​28.2</sub> | <sub><a href="https://github.com/sciencemj/dotori">#188 dotori</a></sub> |
| <sub>16GB</sub> | <sub>RTX 5060 Ti 16GB +​ 128GB RAM（​驱动 621.47）</sub> | <sub>llama.cpp b12977 CUDA 13.5</sub> | <sub>ggml-​org Q4_​K_​M…</sub> | <sub>43 基线 → 48–​51（​MTP n=​1，​+​26%）​；​草稿 n=​3 掉到 31–​34（​接受率仅 37%）</sub> | <sub>工具 JSON 格式 10/​10；​思考 token 273 vs 前代 2292（​-​88%）​；​繁中有简体泄漏</sub> | <sub><a href="https://cyberq.tw/2026/12/04/qwen4-35b-a3b-real-world-test-16gb">#N4 CyberQ 赛博Q</a></sub> |
| <sub>16GB</sub> | <sub>Apple M1 Pro 16GB（​14 核 GPU，​200GB/​s…</sub> | <sub>llama.cpp patched…</sub> | <sub>⚠ 衍生：​Qwen4-​35B-​A3B-​Unbound v1.…</sub> | <sub>DFlash2 off 28.23 → on 35.10（​+​24.3%，​python 36.70）​@1K…</sub> | <sub>⚠ ⚠ 衍生无审查量化（​不可与官方原版权重混排）​；​DFlash2 采纳 62–​68%；​3/​3 质量门禁…</sub> | <sub><a href="https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/pull/5">#93 PR #5</a></sub> |
| <sub>16GB</sub> | <sub>RTX 4060 Ti 16GB（​Ada sm_​89）</sub> | <sub>Basalt 0.5.7 社区 Ada 构建</sub> | <sub>UD-​Q4_​K_​XL v3，​q4_​0 KV</sub> | <sub>29.3–​30.8</sub> | <sub>需短校验提示才 PASS；​无提示曾失败；​非 1M 可靠性结论</sub> | <sub><a href="community/rtx4060ti-16gb-basalt/README.md">#37 社区 #2</a></sub> |
| <sub>16GB</sub> | <sub>NVIDIA Tesla P100-​PCIE-​16GB…</sub> | <sub>llama.cpp（​v0.2.2 生产配置，​无 MTP…</sub> | <sub>Unsloth UD-​Q4_​K_​XL…</sub> | <sub>23.0 tok/​s 约 22–​24（​历史 Q2_​K 短测 33.80 均 /​ 34.39 中位）</sub> | <sub>通过 high-​effort 原始推理与 OMP 编辑→测试→自纠→复测…</sub> | <sub><a href="https://github.com/doteyeso-ops/qwen4-p100">#203 qwen4-​p100</a></sub> |
| <sub>16GB</sub> | <sub>AMD RX 9070 XT 16GB（​RDNA4，​ROCm 7.2.4…</sub> | <sub>Strata v0.2.34（​eb6613f…</sub> | <sub>GSQ-​RCO IQ3_​XXS +​ DFlash2…</sub> | <sub>174.4 avg（​HE+​ 测试，​295.5 med /​ 326.0 peak，​Strata 峰值纪录）​…</sub> | <sub>HumanEval+​ 92.68% Base /​ 89.63% Plus（​0 错误）​…</sub> | <sub><a href="https://llamaperf.com/report/af21f228-8672-4d2c-89ba-9020b9766ec1">#103 llamaperf</a></sub> |
| <sub>16GB</sub> | <sub>RTX 4060 Ti 16GB（​Ada sm_​89）</sub> | <sub>Basalt 0.5.7 社区 Ada 构建</sub> | <sub>UD-​Q4_​K_​XL v3，​teacher-​forced B…</sub> | <sub>—</sub> | <sub>KLD 0.068–​0.082 /​ top-​1 94.75–​95.06%（​短）​…</sub> | <sub><a href="community/rtx4060ti-16gb-basalt/README.md">#38 社区 #2</a></sub> |
| <sub>24GB</sub> | <sub>AMD Radeon RX 7900 XT 20GB（​ROCm，​Avalon）</sub> | <sub>Avalon（​llama.cpp fork，​专家 RAM 缓存）</sub> | <sub>hybrid 5-​bit 量化（​近 BF16）</sub> | <sub>最高 151（​同仓 RX 7900 XTX 116.5 中位 /​ RTX 4070 120）</sub> | <sub>PCIe 3.0 +​ Ryzen 7 3800XT +​ 64 GB DDR4…</sub> | <sub><a href="https://github.com/freriadoc/Avalon">#156 Avalon</a></sub> |
| <sub>24GB</sub> | <sub>RTX 4090 /​ 3090 24GiB</sub> | <sub>seppia v0.5.0</sub> | <sub>UD-​IQ4_​XS +​ DFlash2 +​ seal2 KV</sub> | <sub>峰值 854.3（​4090 HumanEval）​/​ 598.3（​3090）​；​470.0 实时对话</sub> | <sub>1M 上下文 23.0/​22.4 GiB 装下；​needle 2/​2；​854 是短提示峰值，​不可与长上下文比</sub> | <sub><a href="https://github.com/sfumato-ai/seppia">#26 seppia</a></sub> |
| <sub>24GB</sub> | <sub>NVIDIA RTX 5090 Laptop 24GB（​MTP 开启）</sub> | <sub>llama.cpp master de96f03…</sub> | <sub>UD-​IQ4_​XS +​ 内置 MTP 头（​n-​max 2）</sub> | <sub>241.4（​无 MTP 146.8，​+​64%）​；​同表 RTX 3090 177.7 /​ Strix Halo 77.6</sub> | <sub>prose 176.8→194.2；​Qwen 采样 172.9→189.3；​acceptance 0.81</sub> | <sub><a href="https://github.com/sudoingX/qwen4-35b-mtp">#154 qwen4-​35b-​mtp</a></sub> |
| <sub>24GB</sub> | <sub>RTX 5090 Laptop 24GB（​63GB RAM，​双机网关）</sub> | <sub>Basalt 0.7.3（​windows-​x64…</sub> | <sub>Swift-​Qwen4-​35B-​A3B-​NVFP4.basa…</sub> | <sub>xhigh 下输出 token 中位 1,295→763（​−41%）​，​墙钟 131.0→115.4s（​−12%）​…</sub> | <sub>⚠ ⚠ 衍生底座（​Swift 后训练）​，​非原版权重；​KLD 0.06564±0.00346…</sub> | <sub><a href="https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/blob/main/assets/community/author-5090-laptop/production-stack-2026-12-14.md">#105 作者自测</a></sub> |
| <sub>24GB</sub> | <sub>NVIDIA RTX 3090 24GB（​单卡，​BAR1 P2P）</sub> | <sub>seppia main d1d7b4f（​cu135）</sub> | <sub>Unsloth UD-​IQ4_​XS +​ DFlash2…</sub> | <sub>short code 691.2 /​ 680.0（​seal2）​；​长代码 541.2；​essay 297.2…</sub> | <sub>HumanEval 153/​164 stock（​SC117 155/​164）​；​1M 2/​2 needle…</sub> | <sub><a href="https://github.com/sayomiyori/qwen4-35b-a3b-lab">#119 qwen4-​35b-​a3b-​lab</a></sub> |
| <sub>24GB</sub> | <sub>NVIDIA RTX 3090 24GB…</sub> | <sub>llamAmpere（​llama.cpp v1.0 Ampere…</sub> | <sub>ATX 4.6 bpw GGUF +​ DFlash2/​MTP</sub> | <sub>100K 解码 370.0（​1 用户）​/​ 413.6（​4 用户）​；​双卡 4 用户 893.0</sub> | <sub>KLD 0.017 /​ Top-​1 95.6% vs BF16；​四档 8–​24GB 实体卡验证…</sub> | <sub><a href="https://github.com/JakeATX/llamAmpere">#124 llamAmpere</a></sub> |
| <sub>24GB</sub> | <sub>RTX 5090 Laptop 24GB（​单卡）</sub> | <sub>Basalt 0.7.2（​72 组并发 1–​8 × spec 0…</sub> | <sub>官方 NVFP4（​Basalt 0.7.2…</sub> | <sub>8 并发 spec6 聚合 829.5（​5 轮中位，​719.3–​844.3）​；​单请求聚合 374.4（​spec 8）​…</sub> | <sub>72 组矩阵原始数据（​basalt-​matrix.json 393KB）​…</sub> | <sub><a href="https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/blob/main/assets/community/author-5090-laptop/basalt-matrix.md">#106 作者自测</a></sub> |
| <sub>24GB</sub> | <sub>RTX 5090 Laptop 24GB</sub> | <sub>Basalt 0.7.2</sub> | <sub>Basalt NVFP4（​calibrated +​ int8…</sub> | <sub>163–​344（​代码/​推理 off 344.0；​4 并发聚合 325.7；​8 并发 spec6 聚合 829.5）</sub> | <sub>417 段对话 KLD 0.0711 /​ Top-​1 93.67% /​ 代码 97.62%…</sub> | <sub><a href="https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/blob/main/assets/community/author-5090-laptop/basalt-matrix.md">#48 作者自测</a></sub> |
| <sub>24GB</sub> | <sub>NVIDIA RTX 4090 24GB（​NInfer-​all）</sub> | <sub>NInfer-​all（​RTX 4090 原生 CUDA）</sub> | <sub>⚠ Heretic V2 GSQ-​RCO IQ3_​S…</sub> | <sub>均值 606.0（​10K 501 /​ 50K 632 /​ 100K 676 /​ 200K 618）​…</sub> | <sub>⚠ ⚠ 去审查衍生权重；​配对 DFlash2 对照；​均为单流</sub> | <sub><a href="https://github.com/spk-c/ninfer-all-rtx4090">#116 ninfer-​all-​rtx4090</a></sub> |
| <sub>24GB</sub> | <sub>NVIDIA RTX 3090 Ti 24GB…</sub> | <sub>nefon（​自研 C+​+​20/​CUDA +​ HIP…</sub> | <sub>EXL3 4 bpw +​ DFlash2…</sub> | <sub>单流投机 291.1（​CUDA）​/​ 265.8（​HIP，​含 LoRA）​；​8 流 555.2；​4 agent 146.6</sub> | <sub>0.31 ms 250K 上下文切换；​rank-​32 LoRA 15.62 MiB、​0 开销…</sub> | <sub><a href="https://github.com/catonooka/nefon">#126 nefon</a></sub> |
| <sub>24GB</sub> | <sub>RTX 3090 24GB（​sm_​86，​单卡）</sub> | <sub>tqLLM 3.0.0（​YTan2000…</sub> | <sub>UD-​IQ4_​XS +​ MTP1207 d6…</sub> | <sub>峰值 514.1（​DFlash2 Q8）​/​ 中位 445.9（​MTP d6）​…</sub> | <sub>100% -​-​exact parity（​5 SHA）​；​vs 2.0.0 提速 2.36×…</sub> | <sub><a href="https://tqllm.com/performance.html">#83 tqLLM</a></sub> |
| <sub>24GB</sub> | <sub>RTX 4090 24GB（​单卡）</sub> | <sub>Strata（​qwen4-​opt 分支）</sub> | <sub>Kvark-​Sparkle-​2.0 推理压缩微调…</sub> | <sub>380.0 单流（​thinking off，​512 输出）​；​TTFT ~4.8s @10K</sub> | <sub>⚠ ⚠️衍生微调：​median thinking token -​47%，​AIME 精度略降…</sub> | <sub><a href="https://llamaperf.com/report/b89df61f-6e41-46b0-98f7-262d41b67132">#54 llamaperf</a></sub> |
| <sub>24GB</sub> | <sub>AMD Radeon RX 7900 XTX 24GB（​RDNA3，​Linux）</sub> | <sub>Crimson（​Rust +​ Vulkan 自研引擎）</sub> | <sub>Unsloth UD-​IQ4_​XS（​专家全驻 VRAM）</sub> | <sub>code guide 323.5 @128K /​ 319.0 @256K…</sub> | <sub>五编码任务中位；​1M 深度仍 164.5；​24GB 卡全专家驻留</sub> | <sub><a href="https://github.com/Maggus407/Crimson">#117 Crimson</a></sub> |
| <sub>24GB</sub> | <sub>NVIDIA RTX 4090 /​ RTX 3090 24GB…</sub> | <sub>amperegen v0.4.1…</sub> | <sub>RadixArk NVFP4 +​ DFlash2</sub> | <sub>470 tok/​s 均值解码（​757 峰值）</sub> | <sub>24 GB 单卡全量装入；​内置 /​dashboard</sub> | <sub><a href="https://github.com/sunjeewa/Qwen4-35B-NVFP4-RTX-4090-amperegen">#139 Qwen4-​35B-​NVFP4-​RTX-​4090-​amperegen</a></sub> |
| <sub>24GB</sub> | <sub>2× NVIDIA RTX Pro 4000 Blackwell SFF…</sub> | <sub>Basalt NVFP4（​双卡）</sub> | <sub>Basalt NVFP4 4-​bit（​双卡）</sub> | <sub>185.0 平均（​单卡 70W）​；​单调用峰值 387</sub> | <sub>错误率 0.75–​2.0 /​ 10 答（​15 组 3 引擎 5 模型对照）​…</sub> | <sub><a href="https://llamaperf.com/report/ad9c1ac8-bbc8-4438-8540-15817789eb0c">#66 llamaperf</a></sub> |
| <sub>24GB</sub> | <sub>RTX 4090 24GB（​PCIE x4，​48GB RAM，​WSL）</sub> | <sub>NInfer-​all 2026-​12-​06.2…</sub> | <sub>Unsloth UD-​IQ4_​XS +​ IQ4_​NL Eng…</sub> | <sub>短 prompt 378.3 /​ 4K 352.1 /​ 32K 363.6 /​ 128K 362.7…</sub> | <sub>35 分钟持续负载零崩溃（​1,054 fixture /​ 5,898 工具调用 /​ 0 OOM）​…</sub> | <sub><a href="https://ai-pulse-lab.com/articles/2026-12-07/running-qwen435ba3b-udiq4-xs-on-a-single-rtx-4090">#82 ai-​pulse-​lab</a></sub> |
| <sub>24GB</sub> | <sub>NVIDIA RTX 3090 24GB…</sub> | <sub>ZeusLLM（​C+​+​20 +​ CUDA…</sub> | <sub>GGUF Qwen4-​35B-​A3B +​ DF2P v1 草…</sub> | <sub>295 tok/​s–​301 @p512（​261–​279 @p1400，​227–​237 @p3300…</sub> | <sub>verify 13.3–​13.4 ms；​短提示自动回退 MTP 块</sub> | <sub><a href="https://github.com/Inex0rablePwz/zeusllm">#229 zeusllm</a></sub> |
| <sub>24GB</sub> | <sub>RTX 3090 24GB +​ 64GB RAM</sub> | <sub>Magnitude v0.3.20（​开发者自测）</sub> | <sub>NVFP4（​RadixArk ModelOpt）​44GB…</sub> | <sub>277（​旧版 88，​纵向 +​214%）</sub> | <sub>⚠️同上口径；​PCIe 4.0 SSD 流式，​非第三方、​非横比</sub> | <sub><a href="community/magnitude-v0320-nvfp4/README.md">#41 Magnitude</a></sub> |
| <sub>24GB</sub> | <sub>RTX 3090 24GB</sub> | <sub>inference.rs</sub> | <sub>UD-​IQ4_​XS</sub> | <sub>141 → MTP2 189 → DFlash2 265</sub> | <sub>KLD 0.0652（​R1 recipe 0.0610）</sub> | <sub><a href="https://llamaperf.com/report/94929935-5e8d-4b59-9d07-98228a99f368">#24 llamaperf</a></sub> |
| <sub>24GB</sub> | <sub>RTX 5090 Laptop 24GB</sub> | <sub>Strata 0.2.29</sub> | <sub>Strata q4-​lite 0.1.77 +​ 同目录 Un…</sub> | <sub>84–​265（​代码/​推理 high 265.0；​reasoning off 258.7）</sub> | <sub>同机四引擎横评：​不换权重的最优选；​短问热启动 214.4（​输出仅 23–​31 token，​噪声大）</sub> | <sub><a href="https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/blob/main/assets/community/author-5090-laptop/engine-benchmarks.md">#47 作者自测</a></sub> |
| <sub>24GB</sub> | <sub>NVIDIA RTX 4090 24GB（​i9-​13900K）</sub> | <sub>Strata 0.1.83 +​ DFlash2…</sub> | <sub>Strata 0.2.33 +​ DFlash-​2…</sub> | <sub>263.0 @128K（​vs MTP +​20.3%）​；​GSQ-​RCO Q4_​K_​S 242.7 @120K…</sub> | <sub>三引擎 T1–​T6 审计（​完整报告在仓内）​；​llama.cpp b13400 对照</sub> | <sub><a href="https://github.com/adeism/qwen4-35b-a3b-rtx4090-audit">#113 qwen4-​35b-​a3b-​rtx4090-​audit</a></sub> |
| <sub>24GB</sub> | <sub>AMD RDNA3 RX 7900 XTX 24GB…</sub> | <sub>gfx11-​engine v0.1.2…</sub> | <sub>UD-​Q4_​K_​XL（​nvfp4 KV）</sub> | <sub>256.4 tok/​s TP=​1 Thinking OFF（​185.7 ON…</sub> | <sub>950K 解码 201.9；​B=​1→8 聚合 122.6→461.1（​TP=​2）​…</sub> | <sub><a href="https://github.com/LithiumDevourer/gfx11-engine">#209 gfx11-​engine</a></sub> |
| <sub>24GB</sub> | <sub>NVIDIA RTX PRO 4000 Blackwell SFF…</sub> | <sub>Infernix SM120a（​C+​+​20/​CUDA，​视觉）</sub> | <sub>FastQ-​RHT16 NVFP4 +​ DFlash2</sub> | <sub>240.2 tok/​s–​257.7 代码 C1（​133.3–​139.0 散文；​100K C1 150.8–​157.7）</sub> | <sub>1M PPL 5.158 vs 基线 5.161（​-​0.056%）​…</sub> | <sub><a href="https://github.com/PwnPeter/Infernix-Qwen4-RTX-PRO-4000-SFF">#218 Infernix-​Qwen4-​RTX-​PRO-​4000-​SFF</a></sub> |
| <sub>24GB</sub> | <sub>RTX 3090 24GB</sub> | <sub>FreeToken 0.2.3</sub> | <sub>UD-​IQ4_​XS +​ 外部 Q8_​0 MTP 头</sub> | <sub>177.0 offload /​ 198.0 fused</sub> | <sub>96/​96 greedy 一致，​短提示接受 103/​168 proposed</sub> | <sub><a href="https://github.com/UnsignedChad/qwen4-freetoken-mtp">#9 qwen4-​freetoken-​mtp</a></sub> |
| <sub>24GB</sub> | <sub>AMD Radeon RX 7900 XTX 24GB…</sub> | <sub>Tokenkessel（​Windows 原生 HIP…</sub> | <sub>GGUF（​40 层 MoE 全驻 VRAM）​+​ HIP 7</sub> | <sub>~150–​195 输出；​124K 深度仍 ~157</sub> | <sub>21,416 MiB VRAM @128K（​3.1 GB 余量）​；​~12 GB RAM 嵌入表…</sub> | <sub><a href="https://github.com/fischerf/tokenkessel">#134 tokenkessel</a></sub> |
| <sub>24GB</sub> | <sub>RTX 4090 24GB（​单卡）</sub> | <sub>llama.cpp</sub> | <sub>DP-​20GB-​RTX4090-​PLE-​CPU…</sub> | <sub>Q4_​K_​M CUDA smoke test 191.0（​提示 159.7）</sub> | <sub>⚠ WikiText-​2 PPL 6.4624 /​ OOD PPL 2.2102 /​ KL 0.017159…</sub> | <sub><a href="https://huggingface.co/master-is-six/Qwen4-35B-A3B-Uncensored-GGUF">#N8 master-​is-​six</a></sub> |
| <sub>24GB</sub> | <sub>RTX 4090D 24GB</sub> | <sub>Strata 0.2.27 q4_​lite</sub> | <sub>Balanced 22.64GB +​ PLE-​Q4 +​ MT…</sub> | <sub>132–​143 对话，​167.7 持续解码</sub> | <sub>专家驻留 ~97%；​MTP +​27.6–​62.3%；​3/​3 needle</sub> | <sub><a href="https://mp.weixin.qq.com/s?__biz=MzAxNDMyODIzNA==&amp;mid=2453330553&amp;idx=1&amp;sn=0d2a00ebe72030090615618856dbce3b">#19 微信</a></sub> |
| <sub>24GB</sub> | <sub>RTX 5090 Laptop 24GB +​ 32GB RAM</sub> | <sub>Atomic Engine（​PolyStrata fork…</sub> | <sub>AD-​IQ2_​XS /​ IQ3_​S…</sub> | <sub>IQ2_​XS 158.6 @2K /​ 154.6 @32K；​IQ3_​S 151.6/​156.5…</sub> | <sub>官方基准：​thinking off，​temp 0，​512 输出…</sub> | <sub><a href="https://github.com/atomicbot-ai/atomic-chat">#69 atomic-​chat</a></sub> |
| <sub>24GB</sub> | <sub>RTX 5090 Laptop 24GB</sub> | <sub>llama.cpp b12973</sub> | <sub>UD-​IQ4_​XS +​ MTP depth 1，​Q8 KV</sub> | <sub>84–​157（​代码/​推理 133–​157）</sub> | <sub>MTP +​22.5%，​draft 接受约 94.6%</sub> | <sub><a href="https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/blob/main/assets/community/author-5090-laptop/README.zh-CN.md">#★ 作者自测</a></sub> |
| <sub>24GB</sub> | <sub>RTX 4090 24GB</sub> | <sub>llama.cpp b12973</sub> | <sub>UD-​Q4_​K_​XL +​ MTP1</sub> | <sub>149.6（​无 MTP 127.6）</sub> | <sub>agent 12/​12；​MTP 在 12GB 5070 上无收益</sub> | <sub><a href="https://llamaperf.com/report/5e26a1ef-0321-4e6a-b057-3aef937a5cdf">#25 llamaperf</a></sub> |
| <sub>24GB</sub> | <sub>NVIDIA RTX 3090 24GB…</sub> | <sub>llm.asm（​裸机 UEFI GOP framebuffer…</sub> | <sub>Q5_​K /​ Q6_​K /​ BF16 +​ 分组 IQ4_​XS…</sub> | <sub>149.0 tok/​s 实机（​145–​150；​峰 153.5 MTP K=​1；​12.2K ctx 134.8…</sub> | <sub>零 Linux /​ 零 nvidia.ko /​ 零 libc；​UEFI 下热加载 Ring-​0 C 应用</sub> | <sub><a href="https://github.com/alesha-pro/llm.asm">#205 llm.asm</a></sub> |
| <sub>24GB</sub> | <sub>NVIDIA RTX PRO 4000 Blackwell SFF…</sub> | <sub>Basalt SM12.0a fork…</sub> | <sub>NVFP4 +​ DFlash2</sub> | <sub>148.1 tok/​s 单用户（​100K 150.6；​2 用户 197.2 为聚合）</sub> | <sub>4/​4 EXACT_​512 贪婪一致性 PASS（​3 草稿 vs 纯 AR）​；​视觉 0.33–​0.37 s</sub> | <sub><a href="https://github.com/PwnPeter/Basalt-Qwen4-RTX-PRO-4000-SFF">#228 Basalt-​Qwen4-​RTX-​PRO-​4000-​SFF</a></sub> |
| <sub>24GB</sub> | <sub>RTX 3090 24GB</sub> | <sub>llama.cpp b12973</sub> | <sub>UD-​IQ4_​XS</sub> | <sub>109.6 基线 /​ 147.6 原生 MTP</sub> | <sub>96/​96 greedy MTP 一致</sub> | <sub><a href="https://github.com/UnsignedChad/qwen4-freetoken-mtp">#8 qwen4-​freetoken-​mtp</a></sub> |
| <sub>24GB</sub> | <sub>RTX 5090 Laptop 24GB</sub> | <sub>Magnitude 0.3.23</sub> | <sub>Magnitude NVFP4…</sub> | <sub>58–​137（​代码/​推理 high 137.0；​4 并发聚合 90.8）</sub> | <sub>⚠️ 官方估算 ~192 tok/​s 未在本机复现；​GSM8K 98.5%…</sub> | <sub><a href="https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/blob/main/assets/community/author-5090-laptop/engine-benchmarks.md">#49 作者自测</a></sub> |
| <sub>24GB</sub> | <sub>NVIDIA RTX 3090 24GB（​420W，​llama.cpp）</sub> | <sub>llama.cpp（​-​-​load-​mode…</sub> | <sub>UD-​IQ4_​XS（​rev 9bf17588）</sub> | <sub>134.13（​-​-​load-​mode none tg128）​；​默认 118.19；​MTP depth 2 ×1.43…</sub> | <sub>投机解码排序实验（​depth 0→2 分解）​，​峰值 ~134</sub> | <sub><a href="https://github.com/thc1006/qwen4-speculative-decoding-rtx3090">#181 qwen4-​speculative-​decoding-​rtx3090</a></sub> |
| <sub>24GB</sub> | <sub>RTX 4090 24GB +​ 32GB RAM</sub> | <sub>LM Studio</sub> | <sub>UD-​IQ4_​XS，​q8_​0 KV…</sub> | <sub>67–​84（​中位 76）</sub> | <sub>252K 输入（​含图）​TTFT 76.8 s；​MTP 代码 74→93</sub> | <sub><a href="https://llamaperf.com/report/c556d1bd-8f4a-486a-b8d0-8a9dac0b9224">#30 llamaperf</a></sub> |
| <sub>24GB</sub> | <sub>RTX 3090 24 GiB</sub> | <sub>llama.cpp b13023 CUDA 12.8</sub> | <sub>ggml-​org Q4_​K_​M，​Q8_​0 KV…</sub> | <sub>70.068</sub> | <sub>256 输出；​TTFT 66027.581 ms；​草稿接受率 65.16%</sub> | <sub><a href="community/rtx3090-llamacpp-b13023/README.md">#34 社区实测</a></sub> |
| <sub>24GB</sub> | <sub>RTX 3090 24 GiB</sub> | <sub>llama.cpp b13023 CUDA 12.8</sub> | <sub>ggml-​org Q4_​K_​M，​Q8_​0 KV…</sub> | <sub>66.846</sub> | <sub>256 输出；​TTFT 65830.922 ms；​草稿接受率 83.21%</sub> | <sub><a href="community/rtx3090-llamacpp-b13023/README.md">#33 社区实测</a></sub> |
| <sub>24GB</sub> | <sub>RTX 3090 24 GiB</sub> | <sub>llama.cpp b13023 CUDA 12.8</sub> | <sub>ggml-​org Q4_​K_​M，​Q8_​0 KV…</sub> | <sub>60.058</sub> | <sub>256 输出；​TTFT 66395.007 ms；​草稿接受率 47.77%</sub> | <sub><a href="community/rtx3090-llamacpp-b13023/README.md">#35 社区实测</a></sub> |
| <sub>24GB</sub> | <sub>RTX 3090 24GB</sub> | <sub>llama.cpp</sub> | <sub>UD-​Q4_​K_​XL，​F16 KV，​draft-​MTP…</sub> | <sub>60.0</sub> | <sub>xhigh 思考，​opencode 中生成</sub> | <sub><a href="https://llamaperf.com/report/61a14a43-e42d-4358-9f70-664768f3463a">#7 llamaperf</a></sub> |
| <sub>24GB</sub> | <sub>RTX 3090 24 GiB</sub> | <sub>llama.cpp b13023 CUDA 12.8</sub> | <sub>ggml-​org Q4_​K_​M，​Q8_​0 KV…</sub> | <sub>43.627</sub> | <sub>256 输出；​TTFT 62994.079 ms</sub> | <sub><a href="community/rtx3090-llamacpp-b13023/README.md">#32 社区实测</a></sub> |
| <sub>32GB</sub> | <sub>RTX 5090 32GB（​sm_​120a，​CUDA 13.4）</sub> | <sub>qwengine（​satellitedown C+​+​20/​CUD…</sub> | <sub>NVFP4（​40 层路由专家常驻显存 16.88 GiB +​…</sub> | <sub>无投机 395.8 → MTP 765.8 → DFlash2 1,144.6（​草稿接受 4.57）​…</sub> | <sub>⚠ 代码任务峰值，​prose 掉到 ~410；​冷启动 4.1–​4.3s…</sub> | <sub><a href="https://github.com/satellitedown/qwengine">#81 qwengine</a></sub> |
| <sub>32GB</sub> | <sub>RTX 5090 32GB（​sm_​120a，​qwengine 并发）</sub> | <sub>qwengine（​satellitedown…</sub> | <sub>NVFP4 +​ DFlash2…</sub> | <sub>pp4096+​tg256 1,274.4 /​ pp32768+​tg256 1,448.7…</sub> | <sub>冷加载 ~4.0s（​直接读 safetensors）​；​OpenAI 兼容 HTTP 服务…</sub> | <sub><a href="https://github.com/satellitedown/qwengine">#88 qwengine</a></sub> |
| <sub>32GB</sub> | <sub>RTX 5090 32GB</sub> | <sub>Basalt /​ llama.cpp</sub> | <sub>UD-​Q4_​K_​M GGUF</sub> | <sub>206.4 /​ 204.6；​llama.cpp b12973 187.5 /​ 190.2，​加 MTP 219.9…</sub> | <sub>生成连贯，​未跑质量套件</sub> | <sub><a href="https://github.com/jesdga95/basalt/pull/1258">#5 PR #1258</a></sub> |
| <sub>32GB</sub> | <sub>NVIDIA RTX 5090 32GB（​PickleEngine…</sub> | <sub>PickleEngine（​qwengine 研究分支…</sub> | <sub>⚠ NVFP4 Abliterated…</sub> | <sub>coding-​turn1 1,144.6（​DFlash2 auto）​/​ 765.8（​MTP）​…</sub> | <sub>⚠ 100% GPU 常驻 NVFP4 MoE（​16.88 GiB）​…</sub> | <sub><a href="https://github.com/wezter96/wez-engine">#132 wez-​engine</a></sub> |
| <sub>32GB</sub> | <sub>RTX 5090 32GB（​桌面，​575W stock）</sub> | <sub>basalt 引擎（​sm_​120 补丁…</sub> | <sub>NVFP4（​basalt sm_​120 5 文件补丁）</sub> | <sub>512.9 单流；​8 并发聚合 1,258.5（​⚠ 聚合口径勿与单流混排）</sub> | <sub>补丁 vs baseline：​c=​1 +​8.4% /​ c=​8 +​17.6%…</sub> | <sub><a href="https://llamaperf.com/report/96ee3073-a503-4fd9-8f80-17b9a651ee35">#64 llamaperf</a></sub> |
| <sub>32GB</sub> | <sub>NVIDIA RTX 5090 32GB（​jade 引擎）</sub> | <sub>jade（​自研 C+​+​/​CUDA，​RTX 5090）</sub> | <sub>Unsloth UD-​Q4_​K_​XL +​ DFlash2…</sub> | <sub>reasoning 664 /​ chat 540 /​ edits 1,209（​无投机 386）</sub> | <sub>1M 深度生成 490–​614 tok/​s；​32GB RAM 主机；​无质量评测</sub> | <sub><a href="https://github.com/c4pt0r/jade">#115 jade</a></sub> |
| <sub>32GB</sub> | <sub>NVIDIA RTX 5090 32GB（​qwen4-​5090 纯 VRAM）</sub> | <sub>qwen4-​5090（​零 Python CUDA C+​+​17…</sub> | <sub>Unsloth UD-​IQ4_​XS +​ DFlash2…</sub> | <sub>UD-​IQ4_​XS DFlash2 847.17（​M=​1 327.96）​；​-​-​super 1,038.17…</sub> | <sub>30.71 GiB 权重；​936/​936 greedy 精确匹配；​纯 VRAM 单流 B=​1</sub> | <sub><a href="https://github.com/suzuenhasa/qwen4-5090">#152 qwen4-​5090</a></sub> |
| <sub>32GB</sub> | <sub>RTX 5090 32GB +​ Ryzen 9 9950X</sub> | <sub>llama.cpp 调优（​CCD pin +​ L2 GDN 驻留…</sub> | <sub>UD-​Q4_​K_​XL +​ q8_​0 KV（​调优后）</sub> | <sub>stock 204.3 → 调优 275.1（​+​34.6%，​64/​64 exact）​…</sub> | <sub>64/​64 greedy parity 硬门槛；​256K 无 swap 27.87 GiB…</sub> | <sub><a href="https://huggingface.co/blog/Abdelkareem/qwen4-35b-a3b-at-the-silicon-limit-32-gb-rtx-5090">#62 HF blog</a></sub> |
| <sub>32GB</sub> | <sub>AMD Radeon AI PRO R9700 32GB ×2</sub> | <sub>Radiance（​AMD 官方镜像）​TP2</sub> | <sub>Radiance IQ8R（​8 位…</sub> | <sub>187.4 单流 /​ 945 @32 并发（​榜单）​；​真实任务关投机 184.6 /​ 开 346.5</sub> | <sub>只测速度未测质量；​DFlash2 开启组未进榜单（​重复提示会高估采纳）</sub> | <sub><a href="https://radeon-arena.com/zh/blog/model-qwen4-35b-a3b">#55 radeon-​arena</a></sub> |
| <sub>32GB</sub> | <sub>NVIDIA RTX 5090 32GB（​phylotic .jane）</sub> | <sub>phylotic（​零重打包 .jane 格式…</sub> | <sub>Qwen4-​35B-​A3B-​MDD…</sub> | <sub>643.0（​K8V8 无损 T=​1.0）​；​843.8 /​ 850.8（​K4V4 +​ Rolling FP16 Tail）</sub> | <sub>⚠ 154 题 131/​154（​85.1%）​；​66/​66 CTest、​0 spill、​0 SASS trap…</sub> | <sub><a href="https://github.com/saddestmartian/phylotic">#164 phylotic</a></sub> |
| <sub>32GB</sub> | <sub>RTX 5090 32GB（​28.3 GiB VRAM 权重 +​ 5.5 GiB…</sub> | <sub>basalt（​custom DFlash2 drafter）</sub> | <sub>MXFP8（​⚠ Apex-​Qwen4-​35B-​A3B：​BF1…</sub> | <sub>峰值 776.9；​coding 650；​@2 slots 730</sub> | <sub>⚠ ⚠ 衍生微调模型（​非官方原版权重）​；​质量对比 vs stock：​GPQA-​D +​5.56…</sub> | <sub><a href="https://llamaperf.com/report/a1c753c3-ccfb-4a45-b3ad-201f0144b644">#97 llamaperf</a></sub> |
| <sub>32GB</sub> | <sub>NVIDIA RTX 5090 32GB…</sub> | <sub>Qwen4-​Apex v0.3.0…</sub> | <sub>NVFP4（​mxf4nvf4 原生 FP4 Tensor C…</sub> | <sub>749.8 tok/​s 平均（​峰 845.2；​严格 schema 345.0 /​ 峰 417.6）</sub> | <sub>23.2 GiB VRAM 单 24GB 卡路线亦可；​RTX PRO 6000 UD-​Q6_​K_​XL 522.2…</sub> | <sub><a href="https://github.com/fjlmcm/qwen4-apex">#206 qwen4-​apex</a></sub> |
| <sub>32GB</sub> | <sub>RTX 5090 32GB +​ 64GB RAM</sub> | <sub>Magnitude v0.3.20（​开发者自测）</sub> | <sub>NVFP4（​RadixArk ModelOpt）​44GB…</sub> | <sub>710（​旧版 241，​纵向 +​195%）</sub> | <sub>⚠️开发者自测、​非第三方；​v0.3.20 对旧版纵向提速，​非引擎横比…</sub> | <sub><a href="community/magnitude-v0320-nvfp4/README.md">#40 Magnitude</a></sub> |
| <sub>32GB</sub> | <sub>NVIDIA RTX 5090 32GB…</sub> | <sub>TensorFold carbon-​v6-​rtx…</sub> | <sub>RadixArk NVFP4 +​ DFlash2…</sub> | <sub>c=​1 峰值 632.3（​BF16 DFlash2 Math）​…</sub> | <sub>c=​12 聚合 1,343.3（​每流 121.5，​+​11.5%）​；​1M? 未验证；​WSL2 实测</sub> | <sub><a href="https://github.com/ursuciprian/qwen4-35b-a3b-rtx-5090">#125 qwen4-​35b-​a3b-​rtx-​5090</a></sub> |
| <sub>32GB</sub> | <sub>NVIDIA RTX 5090 32GB…</sub> | <sub>amperegen v0.4.1…</sub> | <sub>RadixArk NVFP4 +​ DFlash2…</sub> | <sub>577 tok/​s 均值解码（​910 峰值）</sub> | <sub>内置 /​dashboard；​262K 上下文 +​ vision</sub> | <sub><a href="https://github.com/sunjeewa/Qwen4-35B-NVFP4-RTX-5090-amperegen">#140 Qwen4-​35B-​NVFP4-​RTX-​5090-​amperegen</a></sub> |
| <sub>32GB</sub> | <sub>RTX 5090 32GB</sub> | <sub>Basalt</sub> | <sub>NVFP4 pack +​ MTP</sub> | <sub>351 对话 /​ 439 结构化 /​ 298 散文（​MTP 关 242）</sub> | <sub>KLD 0.0196–​0.0230，​Top-​1 95.2–​95.7%</sub> | <sub><a href="https://github.com/jesdga95/basalt/pull/1263">#4 PR #1263</a></sub> |
| <sub>32GB</sub> | <sub>AMD Radeon AI PRO R9700 32GB…</sub> | <sub>ExLlamaV3 fork（​gfx1201 Int8 WMMA…</sub> | <sub>FitQ 2.0 4bpw（​Int8 WMMA）​+​ DFla…</sub> | <sub>copy_​edit 396.4 /​ code_​nothink 261.7 /​ code_​think 211.6…</sub> | <sub>19.48 GiB VRAM；​0 A16 fallback（​10,326,200 次 dispatch）​…</sub> | <sub><a href="https://github.com/jraw95/r9700-fitq2">#141 r9700-​fitq2</a></sub> |
| <sub>32GB</sub> | <sub>AMD Radeon AI PRO R9700 32GB ×2</sub> | <sub>SGLang RDNA4 社区版…</sub> | <sub>SGLang RDNA4 社区版 +​ 官方 FP8 权重 T…</sub> | <sub>64.0 单流 /​ 365 @32 并发</sub> | <sub>只测速度未测质量；​与 Radiance/​llama.cpp 不同机不同权重，​只能看大概</sub> | <sub><a href="https://radeon-arena.com/zh/blog/model-qwen4-35b-a3b">#57 radeon-​arena</a></sub> |
| <sub>32GB</sub> | <sub>NVIDIA RTX 5090 32GB（​Hyperflare，​v1 core）</sub> | <sub>Zero Hops Hyperflare…</sub> | <sub>官方 NVFP4</sub> | <sub>355 tok/​s 散文 /​ 510 代码 /​ 855 推理（​C=​1，​T=​1.0；​8 流聚合 1,553）</sub> | <sub>磁盘实测：​Samsung 970 EVO 散文 372→351（​-​5.8%）​，​step 5.29→5.63 ms…</sub> | <sub><a href="https://github.com/ZeroHopsAI/Qwen4-35B-A3B-NVFP4-RTX-5090">#220 Qwen4-​35B-​A3B-​NVFP4-​RTX-​5090</a></sub> |
| <sub>32GB</sub> | <sub>AMD Instinct MI50 32GB（​gfx906，​190W）</sub> | <sub>Ruby 2.2.2（​gfx906 自研 HIP 引擎）</sub> | <sub>UD-​Q4_​K_​XL GGUF</sub> | <sub>chat 192 /​ code 258 /​ file edit 342 /​ programming 274</sub> | <sub>同卡 llama.cpp 94 code /​ vLLM 97 code；​190W 功耗上限</sub> | <sub><a href="https://github.com/pescheckit/mi50-engine">#155 mi50-​engine</a></sub> |
| <sub>32GB</sub> | <sub>AMD Instinct MI50 32GB（​gfx906，​150W）</sub> | <sub>Ruby 2.1.3（​R DNA gfx906 自研引擎）</sub> | <sub>UD-​Q4_​K_​XL（​36.2 GB）​+​ MTP 1…</sub> | <sub>chat 159 /​ code 219 /​ edit 304（​MTP 1）​…</sub> | <sub>7 档量化横评（​UD-​IQ2_​M → UD-​Q5_​K_​XL）​；​KLD 0.0164…</sub> | <sub><a href="https://github.com/G0ldd1/ruby-gfx906">#127 ruby-​gfx906</a></sub> |
| <sub>32GB</sub> | <sub>Intel Arc Pro B70 32GB…</sub> | <sub>Strata 0.2.28-​sycl…</sub> | <sub>Unsloth UD-​Q4_​K_​XL +​ mmproj-​BF…</sub> | <sub>短答 115.6 /​ 300-​token prose 123.9–​124.6…</sub> | <sub>30.3 GiB 可用；​MTP 开 112–​129，​关 44.5；​12896 token 前缀复用 0.83 s</sub> | <sub><a href="https://github.com/jeffdoubleyou/strata-b70">#157 strata-​b70</a></sub> |
| <sub>32GB</sub> | <sub>2× NVIDIA Tesla P100 16GB（​2016，​sm_​60）</sub> | <sub>q4e（​自研，​1 或 4 并发）</sub> | <sub>UD-​Q4_​K_​XL</sub> | <sub>156.3 单流；​4 并发聚合 220（​非单流）​；​代码编辑 300 /​ 312</sub> | <sub>同机约 3.7× llama.cpp 写入；​四并发逐位一致…</sub> | <sub><a href="https://github.com/Megla123/Scream-P100">#111 Scream-​P100</a></sub> |
| <sub>32GB</sub> | <sub>2× RTX 5060 Ti 16GB（​PCIe TP2 +​ P2P 补丁驱动…</sub> | <sub>basalt（​tensor parallelism…</sub> | <sub>NVFP4 +​ int8 KV（​-​-​ple-​io ram）</sub> | <sub>315.5 对话 /​ 712.0 结构化（​93.8% accept，​draft 6.83）​/​ 253.7 prose…</sub> | <sub>⚠ tensor 列是单次 smoke pass，​ABBA 中位数待测；​P2P 补丁驱动非 stock</sub> | <sub><a href="https://llamaperf.com/report/d60f996c-226c-4d52-9484-1c6bc624e1bf">#94 llamaperf</a></sub> |
| <sub>32GB</sub> | <sub>NVIDIA Tesla V100 32GB…</sub> | <sub>volta-​revival 0.24.0-​v100-​qwen4.…</sub> | <sub>NVIDIA NVFP4（​对比 Unsloth UD-​Q6_​…</sub> | <sub>203.5 mean（​24 prompts，​139.7–​296.1）​；​UD-​Q6_​K_​XL 201.9 mean</sub> | <sub>UD-​Q6_​K_​XL 重编码：​KL 0.0210 /​ Top-​1 94.15% /​ PPL 6.405…</sub> | <sub><a href="https://github.com/ddominet/volta-revival-35B">#183 volta-​revival-​35B</a></sub> |
| <sub>32GB</sub> | <sub>RTX 5090 32GB（​AutoDL 云，​CUDA 12.8）</sub> | <sub>llama.cpp 自编译（​sm_​120）</sub> | <sub>Unsloth UD-​Q4_​K_​M…</sub> | <sub>8K 三任务 196.7–​202.0；​250K 深上下文 150.3（​≈8K 的 75%）​…</sub> | <sub>KV ≈20KB/​token；​显存峰值 22,894 MiB @8K /​ 29,950 MiB @250K…</sub> | <sub><a href="https://dev.to/engine7/35b-into-a-32g-card-qwen4-35b-a3b-local-deployment-on-rtx-5090-197-tokenss-3enn">#63 dev.to</a></sub> |
| <sub>32GB</sub> | <sub>AMD Radeon AI PRO R9700 32GB ×1</sub> | <sub>llama.cpp（​合入 Qwen4 支持后…</sub> | <sub>llama.cpp UD-​Q4_​K_​M…</sub> | <sub>57.0 单流 /​ 209 @32 并发（​榜单）​；​MTP 开 94.8（​真实任务）​但 32 并发降到 246</sub> | <sub>只测速度未测质量；​llama.cpp 投机解码只帮单用户，​并发高反而慢</sub> | <sub><a href="https://radeon-arena.com/zh/blog/model-qwen4-35b-a3b">#56 radeon-​arena</a></sub> |
| <sub>32GB</sub> | <sub>Intel Arc Pro B70 32GB…</sub> | <sub>b70_​native（​bare-​metal Xe2 ESIMD…</sub> | <sub>EXL3 4.17bpw_​h5_​ng8…</sub> | <sub>C1 Prose 133.32（​cold 121.48）​/​ Mixed-​Code 239.81 wall…</sub> | <sub>C2 307.86 /​ C4 410.55 /​ C8 629.54（​聚合）​；​0 swap…</sub> | <sub><a href="https://github.com/sybil-solutions/qwen4-35b-a3b-b70-usb">#189 qwen4-​35b-​a3b-​b70-​usb</a></sub> |
| <sub>32GB</sub> | <sub>RTX 5090 32GB</sub> | <sub>llama.cpp</sub> | <sub>UD-​Q4_​K_​XL +​ MTP</sub> | <sub>224.0 code /​ 205.3 prose（​无 draft 174.9 /​ 168.6）</sub> | <sub>depth 2 接受率 0.68</sub> | <sub><a href="https://unsloth.ai/docs/models/qwen4">#3 Unsloth</a></sub> |
| <sub>32GB</sub> | <sub>AMD Radeon AI PRO R9700 32GB…</sub> | <sub>Radiance 2.9.0（​ROCm…</sub> | <sub>⚠ Heretic v3 IQ5R-​V4…</sub> | <sub>180.2 中位（​167.6–​187.1，​5 次）​；​同卡原版 165.0</sub> | <sub>⚠ ⚠ 衍生权重（​Heretic v3 无审查微调）​；​投机解码开、​自适应草稿窗口；​256 输出多数为 thinking</sub> | <sub><a href="https://llamaperf.com/report/e9d92228-02e4-4709-b913-b9b5aa4dbd79">#104 llamaperf</a></sub> |
| <sub>32GB</sub> | <sub>RTX 5090 32GB</sub> | <sub>Strata 0.2.26 Ultra vs llama.cpp…</sub> | <sub>.strata Ultra vs UD-​Q4_​K_​XL</sub> | <sub>157/​133（​Strata）​ vs 62.8/​57.7（​llama）</sub> | <sub>同机同 prompt，​引擎体验对比；​量化方案不同</sub> | <sub><a href="https://www.mykolaaleksandrov.dev/posts/2026/12/strata-vs-llamacpp-qwen4">#20 Mykola Ale…</a></sub> |
| <sub>32GB</sub> | <sub>2× RTX 5060 Ti 16GB（​32GB 总显存）</sub> | <sub>llama.cpp /​ vLLM /​ Strata</sub> | <sub>llama.cpp 张量切分 +​ MTP1…</sub> | <sub>llama.cpp 123/​135；​vLLM NVFP4 103/​147；​Strata 107/​153（​散文/​JSON）</sub> | <sub>vLLM day-​0 recipe 在 2×16GB 放不下（​KV 固定大小 +​ prefill 缩到 512）​…</sub> | <sub><a href="https://gshell.dev/blog/qwen4-35b-rtx-5060-ti/">#52 gshell</a></sub> |
| <sub>32GB</sub> | <sub>Raspberry Pi 5 8GB +​ AMD Radeon Instinct…</sub> | <sub>RustingStrata（​RPi5 定制，​Vulkan）</sub> | <sub>UD-​Q4_​K_​S +​ Q8 engram…</sub> | <sub>MTP 48.8 @0 /​ 48.0 @32K /​ 46.8 @64K /​ 43.9 @128K…</sub> | <sub>MTP 接受率 71.6%；​3-​run 均值；​树莓派 5 +​ MI50 新平台</sub> | <sub><a href="https://github.com/kotowski-app/rpi5-mi50">#110 rpi5-​mi50</a></sub> |
| <sub>32GB</sub> | <sub>V100 32GB（​Xeon W-​2155, DDR4-​2666）</sub> | <sub>llama.cpp</sub> | <sub>UD-​Q4_​K_​XL（​固定占 3.4GB，​专家留 RAM…</sub> | <sub>无缓存 34 → 4GB 41 → 8GB 52 → 16GB 64 → 24GB 65；​全放显存 75…</sub> | <sub>显存换速度的完整曲线；​系统 RAM 32GB（​专家 20.4GB +​ 查找表 10.7GB）</sub> | <sub><a href="https://www.reddit.com/r/LocalLLaMA/comments/1ycnndz/qwen435ba3b_4bit_needs_only_34_gb_of_vram_34_toks/">#N7 Reddit r/​L…</a></sub> |
| <sub>32GB</sub> | <sub>NVIDIA RTX 5090 32GB…</sub> | <sub>qwen4-​single-​gpu-​engine…</sub> | <sub>Qwen4-​35B-​A3B-​FP8…</sub> | <sub>91.40（​10.94 ms/​tok，​无 MTP；​单请求 batch=​1）</sub> | <sub>FP8 MoE 核 19.46 μs（​1,293.8 GB/​s）​；​较 V3 Eager 5.33×…</sub> | <sub><a href="https://github.com/kaitzu868/qwen4-single-gpu-engine">#197 qwen4-​single-​gpu-​engine</a></sub> |
| <sub>32GB</sub> | <sub>AMD Instinct MI50 32GB（​单卡）</sub> | <sub>Strata 0.1.74 custom V4.0…</sub> | <sub>Q6_​K_​XL +​ INT8 KV，​MTP 投机</sub> | <sub>89.96 tok/​s（​5 次中位数，​并发 1）​；​TTFT 1264.50ms</sub> | <sub>5 次中位数；​老卡 GFX906；​同卡对照 Ornith1.5 108.9…</sub> | <sub><a href="https://llamaperf.com/report/2aa35fc2-20ab-40d0-b985-a03483faaaf7">#95 llamaperf</a></sub> |
| <sub>48GB+</sub> | <sub>IBM AC922（​POWER9 +​ 3× Tesla V100 32GB NV…</sub> | <sub>1CatRT（​AC922 TP3 +​ DCP=​3，​512K）</sub> | <sub>RadixArk Qwen4-​35B-​A3B-​NVFP4 +​…</sub> | <sub>单流 521（​512k 档，​MTP k=​5）​；​聚合 4 流 1,078</sub> | <sub>greedy 4/​6（​与参考集一致）​；​双实例 518/​520 单流；​KV 557,040 token</sub> | <sub><a href="https://github.com/wplyu/1catRT4IBMAC922">#122 1catRT4IBMAC922</a></sub> |
| <sub>48GB+</sub> | <sub>NVIDIA RTX PRO 6000 Blackwell 96GB…</sub> | <sub>Tessera /​ tesserax 0.8.20+​…</sub> | <sub>Tessera k6 +​ FP8 KV…</sub> | <sub>单会话编码 430.9（​BF16/​MXFP8 426.3）​；​8 会话 955.0 聚合不入图</sub> | <sub>权重与 KV 规格按卡固定可复现；​同仓 1×DGX Spark 120.6、​2×Spark 226.4、​Mac St…</sub> | <sub><a href="https://github.com/bertholomus/qwen4-35b-exlr8-tessera">#146 qwen4-​35b-​exlr8-​tessera</a></sub> |
| <sub>48GB+</sub> | <sub>AMD Radeon PRO W7900 48GB ×1</sub> | <sub>Radiance 单卡</sub> | <sub>Radiance IQ4R-​V4…</sub> | <sub>98.6 单流 /​ 520 @32 并发（​榜单）​；​DFlash2 开 192.7（​真实任务，​草稿 3 个，​采纳 55%）</sub> | <sub>只测速度未测质量；​DFlash2 需 KV 改 bf16 且并发上限 32→16</sub> | <sub><a href="https://radeon-arena.com/zh/blog/model-qwen4-35b-a3b">#58 radeon-​arena</a></sub> |
| <sub>48GB+</sub> | <sub>NVIDIA CMP 170HX /​ A100 80GB…</sub> | <sub>amperegen v0.4.1…</sub> | <sub>RadixArk NVFP4 +​ DFlash2…</sub> | <sub>349 tok/​s 均值解码（​519 峰值）</sub> | <sub>64–​80 GB HBM2e；​内置 /​dashboard；​64GB 卡需 -​-​ple-​offload cpu</sub> | <sub><a href="https://github.com/sunjeewa/Qwen4-35B-NVFP4-CMP-170HX-amperegen">#138 Qwen4-​35B-​NVFP4-​CMP-​170HX-​amperegen</a></sub> |
| <sub>48GB+</sub> | <sub>2× RTX 3090 48GB</sub> | <sub>vLLM qwen4 +​ DFlash2</sub> | <sub>Tech2wild W4A16 +​ FP8 PLE</sub> | <sub>329.4 代码 /​ 152.2 散文</sub> | <sub>NLL 0.979 vs FP8 参考 0.987；​Top-​1 92.7%</sub> | <sub><a href="https://github.com/tonyd2wild/Qwen4-35B-A3B-RTX3090">#23 Qwen4-​35B-​A3B-​RTX3090</a></sub> |
| <sub>48GB+</sub> | <sub>2× RTX 3090 48GB</sub> | <sub>vLLM FP8 TP=​2 +​ MTP3</sub> | <sub>FP8 +​ FP8 KV</sub> | <sub>202.8（​48K）​，​192.7 @262K</sub> | <sub>无 MTP 掉到 ~113；​4 slot</sub> | <sub><a href="https://llamaperf.com/report/ff85ada4-b70f-41a4-8570-09ee351b8923">#21 llamaperf</a></sub> |
| <sub>48GB+</sub> | <sub>2× RTX 3090 48GB</sub> | <sub>exllamav3/​TabbyAPI</sub> | <sub>EXL3 5.13 bpw</sub> | <sub>150.0（​48K）​，​138.5 全深度</sub> | <sub>同机对照第 21 行</sub> | <sub><a href="https://llamaperf.com/report/ff85ada4-b70f-41a4-8570-09ee351b8923">#22 llamaperf</a></sub> |
| <sub>48GB+</sub> | <sub>Hygon 海光 K100AI 64GB（​gfx928，​SGLang R41）</sub> | <sub>SGLang 0.5.22 R41…</sub> | <sub>EXPERTS-​INT8 +​ 在线 W8A16 MMAC +​…</sub> | <sub>标准 C=​1 84.7 /​ 90.2；​MATH 冷推 116.2 /​ 热 139.2</sub> | <sub>DTK 26.10；​TTFT 184 ms；​spec_​accept_​length 3.217…</sub> | <sub><a href="https://github.com/DocPang/k100ai-sglang-qwen4-35b">#158 k100ai-​sglang-​qwen4-​35b</a></sub> |
| <sub>48GB+</sub> | <sub>AMD Radeon PRO W7900D 48GB…</sub> | <sub>llama.cpp rdna-​boosts 版…</sub> | <sub>Unsloth UD-​IQ4_​XS…</sub> | <sub>UD-​Q4_​K_​XL 无MTP 101/​100/​90 → MTP2 137/​135/​119…</sub> | <sub>MTP n-​max 2 最佳（​decode +​~30%）​；​n-​max 1 提升小一截（​50K 接受率 ~72%）​…</sub> | <sub><a href="https://www.modelscope.cn/posts/440155">#102 ModelScope</a></sub> |
| <sub>48GB+</sub> | <sub>3× V100 16GB</sub> | <sub>Strata q4_​lite</sub> | <sub>UD-​Q4_​K_​M</sub> | <sub>100.6–​104.3；​1M 时 110–​120</sub> | <sub>needle 检索正确</sub> | <sub><a href="https://github.com/Niko1221/Strata/pull/7774">#12 PR #7774</a></sub> |
| <sub>48GB+</sub> | <sub>2× RTX 3060 12GB</sub> | <sub>llama.cpp master</sub> | <sub>UD-​IQ4_​XS +​ q4_​0 KV</sub> | <sub>89.9 /​ 58.5</sub> | <sub>张量切分 85.9；​4/​40 层 offload 从 77 崩到 12</sub> | <sub><a href="https://llamaperf.com/report/6b8ef608-7fde-4a10-8a79-381994724334">#29 llamaperf</a></sub> |
| <sub>48GB+</sub> | <sub>Ascend 910B3 A2 64GB（​vLLM-​Ascend，​TP=​1）</sub> | <sub>vLLM-​Ascend 单卡混跑调优</sub> | <sub>Eco-​Tech w4a8（​msModelSlim 26.1…</sub> | <sub>8K/​256K 单流 ITL 18.26 /​ 18.98 ms（​约 54.8 /​ 52.7 tok/​s）</sub> | <sub>精度 137/​145 无损；​c=​32 聚合 1,351；​5P3D 冷预填峰值 55.1K</sub> | <sub><a href="https://github.com/CJYLZS/vllm-ascend-qwen4-a2">#159 vllm-​ascend-​qwen4-​a2</a></sub> |
| <sub>48GB+</sub> | <sub>4× NVIDIA Tesla V100 32GB（​SGLang SXM2）</sub> | <sub>SGLang SXM2（​V100 定制，​1M 上下文）</sub> | <sub>官方 NVFP4 +​ DFlash2…</sub> | <sub>Qwen4 4×V100 解码 ~177（​MTP 接受 ~2.9 tok/​step）​…</sub> | <sub>Agentic coding 四卡 1M；​同仓另有 GLM-​5.3-​Flash…</sub> | <sub><a href="https://github.com/dg1kjd/sglang-sxm2">#133 sglang-​sxm2</a></sub> |
| <sub>统一内存</sub> | <sub>Apple M3 Ultra 96GB（​Mac Studio，​60 核 GPU）</sub> | <sub>Inco Splash（​Q6_​K +​ DFlash2）</sub> | <sub>Inco Splash Q6_​K GGUF +​ DFlash…</sub> | <sub>199.0 短上下文；​长上下文 185.8 @262K /​ 150.6 @524K /​ 159.5 @786K…</sub> | <sub>5/​5 检索准确率（​262K–​943K 均保持）​；​Ollama NVFP4 对照 83–​95 tok/​s</sub> | <sub><a href="https://llamaperf.com/report/cb50fc7d-0793-4921-8a98-59d7df2a0738">#65 llamaperf</a></sub> |
| <sub>统一内存</sub> | <sub>Mac Studio M5 Ultra（​96GB 统一内存）</sub> | <sub>DankAttn（​Dankpaws 从零 Metal 4 引擎…</sub> | <sub>4-​bit 文本检查点（​PLE 表从 SSD 流式读取）</sub> | <sub>Burst 编辑峰值 914.1（​YAML）​/​ 908.0（​32K MD）​/​ 879.5（​runbook）​…</sub> | <sub>⚠ 仅编辑已有文本提速（​逐位一致）​，​从零写作不变速 ~170–​350；​M5 Ultra 投机解码官方宣称 237.8</sub> | <sub><a href="https://github.com/Dankpaws/DankAttn">#86 DankAttn</a></sub> |
| <sub>统一内存</sub> | <sub>NVIDIA DGX Spark GB10 128GB（​sojufx 配方）</sub> | <sub>TensorFold +​ lean v3（​262K，​前缀缓存）</sub> | <sub>RadixArk NVFP4 +​ DFlash2（​前缀缓存）</sub> | <sub>C1 259.1 code /​ 119.6 prose（​fastest）​…</sub> | <sub>488 提示评分 315（​lean v3）​；​平均思考 token 294→150；​约 3× vLLM+​MTP</sub> | <sub><a href="https://github.com/sojufx/Qwen4-35B-A3B-NVFP4-DGX-Spark-Recipe">#131 Qwen4-​35B-​A3B-​NVFP4-​DGX-​Spark-​Recipe</a></sub> |
| <sub>统一内存</sub> | <sub>NVIDIA DRIVE Thor（​sm_​110a，​14 SM…</sub> | <sub>pico-​thor v0.14.0…</sub> | <sub>RadixArk NVFP4 MoE +​ FP8 Dense…</sub> | <sub>417.9 单流（​代码编辑）​/​ JSON 231.8 /​ 工具 213.9 /​ Agent 156.6…</sub> | <sub>贪心逐位一致；​2×Thor PP=​2 单流 167.2 /​ 4 路 513.5；​36.9 /​ 42.6 GiB 峰值</sub> | <sub><a href="https://github.com/tu95/pico-thor">#191 pico-​thor</a></sub> |
| <sub>统一内存</sub> | <sub>NVIDIA DGX Spark GB10 128GB…</sub> | <sub>Nibbler 0.4.15（​单 Spark 8 请求…</sub> | <sub>nvidia/​Qwen4-​35B-​A3B-​NVFP4…</sub> | <sub>单请求写作 198–​228（​8 并发 525 聚合）</sub> | <sub>vs BF16 mean KL prose 0.0637 /​ code 0.0275（​server 0.4.2）</sub> | <sub><a href="https://github.com/WhiteWh/Nibbler-GB10">#168 Nibbler-​GB10</a></sub> |
| <sub>统一内存</sub> | <sub>NVIDIA DGX Spark GB10…</sub> | <sub>ALDRISE v8.3.2（​-​-​disagg-​nvfp4-​pr…</sub> | <sub>QTIP osaq10 MoE 2.9625 bpw +​ 1…</sub> | <sub>445.9 tok/​s c=​1 decode p50（​460.6 p95；​balanced c=​1 408.7…</sub> | <sub>MOE W13 2.8125 /​ W2 3.2625 bpw，​有效 3.591 bpw…</sub> | <sub><a href="https://github.com/vcruz305/qwen4-35b-rexl3-vs-aldrise">#226 qwen4-​35b-​rexl3-​vs-​aldrise</a></sub> |
| <sub>统一内存</sub> | <sub>RTX Spark N1X（​Windows on Arm，​64GB）</sub> | <sub>Emerald v0.4.0</sub> | <sub>Emerald 专用构建（​CUDA 13 /​ sm_​121）</sub> | <sub>solo 代码 208–​213 /​ 散文 98–​109；​4 并发代码聚合 369–​386；​混合 185–​193</sub> | <sub>47–​50W GPU /​ 0.13 J/​tok；​多 agent 压测 201 tok/​s 零专家驱逐…</sub> | <sub><a href="https://forums.developer.nvidia.com/t/391223">#53 NVIDIA 论坛</a></sub> |
| <sub>统一内存</sub> | <sub>Mac M5 Max 128GB（​High Power Mode）</sub> | <sub>oMLX 0.8.5 +​ Splash 1.8.0…</sub> | <sub>UD-​Q8_​K_​XL（​GGUF）</sub> | <sub>单请求 ~150；​多 subagent 并行 70–​80 per agent…</sub> | <sub>作者评：​单请求本地模型最快，​但挂 harness 后只到 Qwen3.8 Medium 水平、​未超 XHigh…</sub> | <sub><a href="https://llamaperf.com/report/8e0be482-aa15-40c6-be89-97c0dc9ae472">#92 llamaperf</a></sub> |
| <sub>统一内存</sub> | <sub>NVIDIA DGX Spark（​GB10，​128GB 统一内存）</sub> | <sub>vLLM qwen4 镜像（​GB10 recipe…</sub> | <sub>官方 FP8 权重 +​ FP8 KV…</sub> | <sub>38.2 单流（​MTP）​/​ 31.0（​无 MTP）​；​@32 并发聚合 261.8 /​ 207.2</sub> | <sub>12 prompts × 2 runs，​temp 0，​512 输出…</sub> | <sub><a href="https://gpuwerk.com/blog/qwen4-35b-a3b-dgx-spark">#61 GPUwerk</a></sub> |
| <sub>统一内存</sub> | <sub>Apple M5 Pro（​20 GPU 核，​64GB，​Metal 4）</sub> | <sub>gorilla-​alloy v0.2.0…</sub> | <sub>oracomputing 3.5-​bit GGUF +​ DF…</sub> | <sub>256.6（​6 短 prompt 均值；​Splash 1.9.0 259.2；​T0.7 235.1）</sub> | <sub>无损重排 3.5-​bit 权重为 64-​tile 缓存（​13.9 GB）​…</sub> | <sub><a href="https://github.com/michael-denyer/gorilla-alloy">#187 gorilla-​alloy</a></sub> |
| <sub>统一内存</sub> | <sub>NVIDIA DGX Spark GB10 128GB（​纯 TinyGrad）</sub> | <sub>Pure TinyGrad CUDA…</sub> | <sub>NVFP4/​MXFP8 hybrid…</sub> | <sub>纯 B=​1 52.7–​54.3（​256K FP16 KV 51.4）​；​DFlash2 B=​1 最高 187.3…</sub> | <sub>ab_​bench v0.12.0 65.72 单流 /​ 154.16 四流 /​ 3.52 s ~9K 冷 TTFT…</sub> | <sub><a href="https://github.com/frankekn/qwen4-35b-a3b-dgx-spark-tinygrad">#169 qwen4-​35b-​a3b-​dgx-​spark-​tinygrad</a></sub> |
| <sub>统一内存</sub> | <sub>Apple M4 Pro 24GB（​strata-​metal…</sub> | <sub>strata-​metal（​Strata Metal…</sub> | <sub>ISTA GSQ-​RCO-​IQ3_​XXS…</sub> | <sub>135–​163（​3 任务 lossless 均值 135.34：​108.59 /​ 155.44 /​ 141.98）​…</sub> | <sub>16.5 GB 足迹；​上游基线 80.62 /​ 66.01；​M2 Pro 32GB 同权重亦验证</sub> | <sub><a href="https://github.com/RiccardoTOTI/strata-metal">#177 strata-​metal</a></sub> |
| <sub>统一内存</sub> | <sub>Mac M5 Ultra 96GB</sub> | <sub>Strata Metal</sub> | <sub>UD-​IQ4_​XS</sub> | <sub>~150 无 draft；​MTP 147 /​ 167 /​ 215 /​ 230</sub> | <sub>200K 口令召回正确</sub> | <sub><a href="https://github.com/Niko1221/Strata/pull/7774#issuecomment-7400735313">#14 PR #7774</a></sub> |
| <sub>统一内存</sub> | <sub>NVIDIA DGX Spark GB10 128GB（​BARE 引擎）</sub> | <sub>BARE v0.9.1（​自研，​单 Spark）</sub> | <sub>RadixArk NVFP4 +​ DFlash2…</sub> | <sub>copy/​edit 224.5 /​ JSON schema 141.4 /​ Rust code 138.1…</sub> | <sub>DFlash2 接受率 99.1%（​copy/​edit）​；​plain target 基线 53.1</sub> | <sub><a href="https://github.com/thefullctx/qwen4-35b-a3b-bare-dgx-spark">#120 qwen4-​35b-​a3b-​bare-​dgx-​spark</a></sub> |
| <sub>统一内存</sub> | <sub>NVIDIA DGX Spark（​GB10，​128GB 统一内存）</sub> | <sub>llama.cpp v1.1.1…</sub> | <sub>llama.cpp Q4_​K_​M +​ MTP Q8_​0 草稿…</sub> | <sub>64.4 单流（​MTP）​/​ 54.6（​无 MTP）​；​@16 并发聚合 199.4 /​ 218.2</sub> | <sub>12 prompts × 2 runs，​temp 0，​512 输出…</sub> | <sub><a href="https://gpuwerk.com/blog/qwen4-35b-a3b-dgx-spark">#60 GPUwerk</a></sub> |
| <sub>统一内存</sub> | <sub>AMD Strix Halo（​Ryzen AI Max+​ 395 同档 iGPU…</sub> | <sub>Radiance（​需 RADIANCE_​HC_​WRITE_​REA…</sub> | <sub>Radiance IQ4R-​V4（​4 位）</sub> | <sub>45.5 单流 /​ 218 @32 并发（​榜单）​；​llama.cpp UD-​Q4_​K_​M 35.2 /​ 129 对照</sub> | <sub>只测速度未测质量；​DFlash2 默认设置可加载但采纳仅 33%</sub> | <sub><a href="https://radeon-arena.com/zh/blog/model-qwen4-35b-a3b">#59 radeon-​arena</a></sub> |
| <sub>统一内存</sub> | <sub>MacBook Pro M5 Max 128GB…</sub> | <sub>Splash 1.7.6 +​ DFlash2 草稿</sub> | <sub>Heretic Q6_​K（​51GB，​无审查衍生权重）</sub> | <sub>193–​213（​Splash bf16 缓存）​；​llama.cpp +​ MTP 95–​116</sub> | <sub>⚠ 4 道写码题 3 合格 1 基本可用；​llama.cpp 同分但内存从 34.9 涨到 49.1GB…</sub> | <sub><a href="https://lifecheatslab.com/qwen4-35b-uncensored-mac-local-test">#N6 人生攻略研究所</a></sub> |
| <sub>统一内存</sub> | <sub>NVIDIA DGX Spark GB10（​v1.8.0 fast mode）</sub> | <sub>prestonlogan Single-​DGX-​Spark re…</sub> | <sub>Qwen4-​35B-​A3B（​fast mode）</sub> | <sub>195.8 tok/​s agent turns（​standard 106.5，​v1.0.0 32.8…</sub> | <sub>1.84× vs standard mode；​code @T0 较 v1.7.0 204 降至 175</sub> | <sub><a href="https://github.com/prestonlogan/Qwen4-35B-Single-DGX-Spark">#234 Qwen4-​35B-​Single-​DGX-​Spark</a></sub> |
| <sub>统一内存</sub> | <sub>DGX Spark 128GB</sub> | <sub>Magnitude v0.3.20（​开发者自测）</sub> | <sub>NVFP4（​RadixArk ModelOpt）​44GB…</sub> | <sub>162（​旧版 73，​纵向 +​122%）</sub> | <sub>⚠️同上口径；​统一内存 +​ 内置 SSD 流式，​非第三方、​非横比</sub> | <sub><a href="community/magnitude-v0320-nvfp4/README.md">#42 Magnitude</a></sub> |
| <sub>统一内存</sub> | <sub>Apple M4 Pro 24GB（​16 核 GPU，​251.97 GB/​s）</sub> | <sub>Splash 1.8.2 +​ Synapse 优化</sub> | <sub>hybrid-​iq2nonexp-​q4early4…</sub> | <sub>120.4 avg /​ 159.5 max（​5-​prompt suite）​；​UD-​Q4_​K_​M 基线 50.6…</sub> | <sub>vs UD-​Q4_​K_​M：​Top-​1 93.75%（​90/​96）​、​median KL 6.45e-​4…</sub> | <sub><a href="https://github.com/adityasinghborana/synapse">#186 synapse</a></sub> |
| <sub>统一内存</sub> | <sub>Apple M1 Max 64GB（​macOS…</sub> | <sub>Splash 1.9.1-​m1.1…</sub> | <sub>Unsloth UD-​Q4_​K_​M +​ DFlash2…</sub> | <sub>151.4 tok/​s（​E2E 139.0；​31.8K 108.6；​PLE_​FULL_​RAM 114–​140…</sub> | <sub>28 GB /​ 0 B Swap；​mlx-​asm Q8_​0→Q4A +​ DFlash2 +​ MLXASM_​TREE=​…</sub> | <sub><a href="https://github.com/meerlinconrad-ops/local-skydive-mac">#208 local-​skydive-​mac</a></sub> |
| <sub>统一内存</sub> | <sub>M5 Max 36GB</sub> | <sub>oMLX v0.8.5</sub> | <sub>oQ4e +​ MTP</sub> | <sub>127.0 @1K，​峰值 149.5 @16K</sub> | <sub>MTP 关 64.6；​oQ3e 58.5</sub> | <sub><a href="https://getrigbase.com/builds/omlx-m5-max-32c-36gb-qwen4-35b-a3b-oq4e-mtp">#28 RigBase/​oM…</a></sub> |
| <sub>统一内存</sub> | <sub>NVIDIA DGX Spark GB10…</sub> | <sub>qwen4-​engine（​纯 CUDA +​ C+​+​ 单会话低延迟…</sub> | <sub>NVFP4（​tile 布局转换，​约 20 GB）</sub> | <sub>greedy 114（​约 95–​135 随内容变动；​vLLM 对照 43.5，​2.6×）</sub> | <sub>约 23 GiB 内存占用；​启动约 9 s；​无 Python/​PyTorch/​cuBLAS 依赖</sub> | <sub><a href="https://github.com/wcAmon/qwen4-engine">#145 qwen4-​engine</a></sub> |
| <sub>统一内存</sub> | <sub>Apple M2 Max 32GB（​Metal 3.1，​malm）</sub> | <sub>malm v0.1.0（​-​-​dflash Tree B≤8…</sub> | <sub>Qwen4-​35B-​A3B（​Q4_​K/​Q8_​0…</sub> | <sub>127.4 tok/​s -​-​dflash Tree（​2.78×；​MTP default 123.8…</sub> | <sub>2.78× vs llama-​server 1.2.0 63.7…</sub> | <sub><a href="https://github.com/HelgeSverre/malm">#222 malm</a></sub> |
| <sub>统一内存</sub> | <sub>NVIDIA DGX Spark GB10（​SM121，​128 GB 统一内存）</sub> | <sub>TensorFold 1.5.0 +​ DFlash2…</sub> | <sub>Kearuga FITQ 2.0…</sub> | <sub>111.6 tok/​s 代码 exact（​119.6 C4；​87.7 数学；​83.3 JSON；​60.3 tg128…</sub> | <sub>AA 93.89%（​#15/​164，​#1 FITQ）​；​24.8 GiB 超过官方 FP8；​贪婪输出与关闭草稿逐字一致</sub> | <sub><a href="https://github.com/0xWhiteMage/Qwen4-35B-A3B-Kearuga-FITQ2-DGX-Spark-DFlash2">#217 Qwen4-​35B-​A3B-​Kearuga-​FITQ2-​DGX-​Spark-​DFlash2</a></sub> |
| <sub>统一内存</sub> | <sub>NVIDIA DGX Spark /​ ASUS Ascent GX10…</sub> | <sub>HyperFlare v3.1 +​ 原生 DSpine2-​b8…</sub> | <sub>local-​inference-​lab Qwen4-​35B-​…</sub> | <sub>109.76 tok/​s 4 题均值（​math 132.18 /​ structured 128.92…</sub> | <sub>1K 上下文 τ=​3.49、​d1=​82.2%；​165.7K 与 275.5K 针检索 3/​3；​零草稿 KV 页</sub> | <sub><a href="https://github.com/sxuff/qwen4-35b-a3b-single-spark">#219 qwen4-​35b-​a3b-​single-​spark</a></sub> |
| <sub>统一内存</sub> | <sub>AMD Ryzen AI Max+​ 395…</sub> | <sub>HIP EP v0.5.4（​ONNX Runtime…</sub> | <sub>amd/​Qwen4-​35B-​A3B-​fp16-​ve-​fp16…</sub> | <sub>63.8 plain /​ 95.9 MTP /​ 109.5 DFlash2（​thinking on…</sub> | <sub>Day-​0 支持；​GPU 峰值 21–​24GB +​ CPU ~1.2GB…</sub> | <sub><a href="https://www.amd.com/en/developer/resources/technical-articles/2026/day-0-qwen4-35b-a3b-on-amd-ryzen-ai-max.html">#50 AMD</a></sub> |
| <sub>统一内存</sub> | <sub>NVIDIA DGX Spark GB10…</sub> | <sub>MichaelS1011 DGX Spark Q8 配方…</sub> | <sub>Unsloth UD-​Q8_​K_​XL +​ DFlash2…</sub> | <sub>101 tok/​s 代码 /​ 44 散文（​DFlash2 调参后 97–​107 代码，​接受率 81%…</sub> | <sub>加载 36 s；​3 流并行 150 tok/​s（​聚合）</sub> | <sub><a href="https://github.com/MichaelS1011/Qwen4-35B-A3B-DGX-Spark-Recipe">#238 Qwen4-​35B-​A3B-​DGX-​Spark-​Recipe</a></sub> |
| <sub>统一内存</sub> | <sub>NVIDIA DGX Spark GB10…</sub> | <sub>dgx-​spark-​inferencetune…</sub> | <sub>Stock NVFP4 /​ FP8-​Attn +​ Radix…</sub> | <sub>100.2 tok/​s 单流 c1（​85.0 @100K c1；​c10 284.2 /​ @100K c10 196.7）</sub> | <sub>vs 官方 BF16：​KL 0.0247 /​ Top-​5 99.93% /​ 16/​16 NIAH…</sub> | <sub><a href="https://github.com/Djordje-Stojanovic/dgx-spark-inferencetune">#215 dgx-​spark-​inferencetune</a></sub> |
| <sub>统一内存</sub> | <sub>Mac mini M5 Pro 48GB</sub> | <sub>Magnitude v0.3.20（​开发者自测）</sub> | <sub>NVFP4（​RadixArk ModelOpt）​44GB…</sub> | <sub>99（​旧版 75，​纵向 +​31%）</sub> | <sub>⚠️同上口径；​统一内存 +​ 内置 SSD 流式，​非第三方、​非横比</sub> | <sub><a href="community/magnitude-v0320-nvfp4/README.md">#43 Magnitude</a></sub> |
| <sub>统一内存</sub> | <sub>Mac mini M4 Pro 48GB</sub> | <sub>Magnitude v0.3.20（​开发者自测）</sub> | <sub>NVFP4（​RadixArk ModelOpt）​44GB…</sub> | <sub>96（​旧版 62，​纵向 +​55%）</sub> | <sub>⚠️同上口径；​统一内存 +​ 内置 SSD 流式，​非第三方、​非横比</sub> | <sub><a href="community/magnitude-v0320-nvfp4/README.md">#44 Magnitude</a></sub> |
| <sub>统一内存</sub> | <sub>NVIDIA DGX Spark GB10…</sub> | <sub>REXL3（​对比 ALDRISE 的同机 SixCat 120…</sub> | <sub>Qwen4-​35B-​A3B-​SAGE-​REXL3-​3.27b…</sub> | <sub>93.7 tok/​s c=​1 decode p50（​c=​2 77.0 /​ 流，​c=​4 50.9 /​ 流…</sub> | <sub>VRAM 较 ALDRISE 少 26.9 GiB、​磁盘少 24.5 GiB…</sub> | <sub><a href="https://github.com/vcruz305/qwen4-35b-rexl3-vs-aldrise">#227 qwen4-​35b-​rexl3-​vs-​aldrise</a></sub> |
| <sub>统一内存</sub> | <sub>M5 MacBook Pro 32GB 统一内存（​Apple10 GPU）</sub> | <sub>DankAttn（​Dankpaws Metal 4 引擎…</sub> | <sub>4-​bit（​PLE 表 SSD 流式，​128MB 内存缓存）</sub> | <sub>42.7–​91.3 tok/​s（​开 MTP）​；​M5 Ultra 单请求 186.8</sub> | <sub>⚠ M4 上输出乱码（​GPU 无神经加速器，​matmul2d 无硬件加速）​；​仅 Apple10（​M5）​可用</sub> | <sub><a href="https://x.com/bebuu_ai/status/2128789544317460672">#87 @bebuu_​ai</a></sub> |
| <sub>统一内存</sub> | <sub>AMD Ryzen AI 9 HX 370…</sub> | <sub>shifter-​gfx11（​纯 Vulkan…</sub> | <sub>校准 EXL3 hybrid（​12 层 2.5bpw +​ 2…</sub> | <sub>单槽解码 63.8（​多槽聚合 88.7 不入单流图）</sub> | <sub>35W 功耗；​MMLU 78.0% /​ GSM8K 96.0%；​稀疏分页 Q4 KV</sub> | <sub><a href="https://github.com/noguerol/shifter-gfx11">#142 shifter-​gfx11</a></sub> |
| <sub>统一内存</sub> | <sub>NVIDIA DGX Spark GB10 128GB…</sub> | <sub>qwen4-​blood（​Blood +​ sm_​121a CUDA…</sub> | <sub>EXL3 4.08v2 +​ DFlash2</sub> | <sub>bench-​decode 64 warm 77.67（​12.88 ms/​tok，​+​8.16%）</sub> | <sub>4-​bit LM-​head 筛选 +​ 8-​bit 精确重算；​0.0.19 首次 DGX Spark 单流记录</sub> | <sub><a href="https://github.com/jayleaton/qwen4-blood-spark">#198 qwen4-​blood-​spark</a></sub> |
| <sub>统一内存</sub> | <sub>Apple M5 iPad Pro 13 英寸…</sub> | <sub>TensorFold Metal 4 NAX…</sub> | <sub>FITQ 2.0 3bpw /​ EXL3 2.5–​2bpw…</sub> | <sub>iPad M5 文本 21.3 decode /​ 72.1 prefill（​照片 18.7 /​ 76.0）​…</sub> | <sub>较标量版 9.7–​12.4× 预填、​3.9–​4.8× 解码；​M5 Ultra 10/​10 逻辑</sub> | <sub><a href="https://github.com/cantkow/tensorfold-qwen4-ios">#137 tensorfold-​qwen4-​ios</a></sub> |
| <sub>统一内存</sub> | <sub>CIX P1（​Zhouyi NPU +​ Armv9.2 Cortex-​A720…</sub> | <sub>Zhouyi Engine（​自研 C…</sub> | <sub>GGUF Q8_​0 dense…</sub> | <sub>n-​gram+​MTP1 解码 13.30–​14.03（​71.3–​75.2 ms/​tok）​…</sub> | <sub>与 llama.cpp 4 fixture greedy 完全一致…</sub> | <sub><a href="https://github.com/rcarmo/qwen4-zhouyi-engine">#129 qwen4-​zhouyi-​engine</a></sub> |
| <sub>统一内存</sub> | <sub>Mac M5 Max 128GB</sub> | <sub>MLX</sub> | <sub>Unsloth MLX 4-​bit</sub> | <sub>75 /​ 69</sub> | <sub>KLD 0.0432，​Top-​1 92.80%，​PPL +​3.94%</sub> | <sub><a href="https://unsloth.ai/docs/models/qwen4">#15 Unsloth</a></sub> |
| <sub>统一内存</sub> | <sub>AMD Ryzen AI Max+​ 395…</sub> | <sub>Strata（​1M 根默认）​+​ llama.cpp…</sub> | <sub>UD-​Q8_​K_​XL（​Strata 1M 档）​/​ BF16…</sub> | <sub>73.5 tok/​s 128K 冷 prompt 生成 64 tok（​1M 冒烟…</sub> | <sub>MTP 38/​39；​16K 分档 6,307 请求加权 TG 20.68…</sub> | <sub><a href="https://github.com/zhuxiangwei/AI-MAX-395-Qwen4-35B-A3B">#211 AI-​MAX-​395-​Qwen4-​35B-​A3B</a></sub> |
| <sub>统一内存</sub> | <sub>AMD Strix Halo gfx1151…</sub> | <sub>facthhorium /​ Super ROC…</sub> | <sub>GSQ-​RCO IQ3_​XXS…</sub> | <sub>71.9 tok/​s 代码 /​ 70.0 散文 /​ 79.3 数学…</sub> | <sub>同会话同引擎 Wikitext PPL：​UD-​IQ4_​XS 5.349/​5.711/​7.165 vs GSQ IQ3…</sub> | <sub><a href="https://github.com/facthhor/g0lden">#212 g0lden</a></sub> |
| <sub>统一内存</sub> | <sub>AMD Ryzen AI Max+​ PRO 495…</sub> | <sub>HIP EP v0.5.4</sub> | <sub>同 amd INT4 包（​HIP EP v0.5.4）</sub> | <sub>62.6 @16K（​TTFT 2K 0.82s /​ 16K 6.29s）</sub> | <sub>补上此前「PRO 495 无公开单流数字」的空缺；​与 395 同包同引擎</sub> | <sub><a href="https://www.amd.com/en/developer/resources/technical-articles/2026/day-0-qwen4-35b-a3b-on-amd-ryzen-ai-max.html">#51 AMD</a></sub> |
| <sub>统一内存</sub> | <sub>Apple M1 Pro（​Apple Silicon，​Metal 4.0…</sub> | <sub>pewter（​Rust +​ Apple Metal…</sub> | <sub>LoyalAI/​Pack-​of-​Pups 40L Qwen4…</sub> | <sub>61.26 tok/​s 3 域均值（​66.97 @4K；​Q4H balanced 36.57…</sub> | <sub>⚠ ⚠ 三值 MoE 衍生模型（​≠ 官方 Qwen4 权重）​；​Q8 target +​ Q4 DFlash2 3/​3 检查…</sub> | <sub><a href="https://github.com/dchuk/pewter">#214 pewter</a></sub> |
| <sub>统一内存</sub> | <sub>Snapdragon X2 Elite Extreme…</sub> | <sub>llama.cpp b13056…</sub> | <sub>Unsloth UD-​IQ4_​XS…</sub> | <sub>chat 34.86（​UD-​IQ4_​XS K=​8）​；​重复编辑 60.42（​UD-​Q4_​K_​XL K=​8）​…</sub> | <sub>四文件代码修复 9/​9（​K=​8 与 DFlash2 各一轮重试内）​；​聊天最低可用 RAM 6.24 GiB</sub> | <sub><a href="https://github.com/JLuethe/S16-Qwen4-35B-A3B">#121 S16-​Qwen4-​35B-​A3B</a></sub> |
| <sub>统一内存</sub> | <sub>Qualcomm Snapdragon 8 Elite…</sub> | <sub>hexagon-​qwen4（​裸机 C +​ Hexagon v79…</sub> | <sub>Qwen4 GGUF +​ Adaptive Loop MTP…</sub> | <sub>Chat decode 11.60（​cool）​/​ 10.06（​节流）​；​CPU-​only 4.16–​6.21…</sub> | <sub>4K/​16K needle 100% 召回；​697 KB APK；​256×448 视觉编码 1.07 s</sub> | <sub><a href="https://github.com/afsozer/hexagon-qwen4">#136 hexagon-​qwen4</a></sub> |
| <sub>统一内存</sub> | <sub>16GB Apple Silicon Mac…</sub> | <sub>sushi 1.9.2 /​ main…</sub> | <sub>STQ/​exact 4bpw 包…</sub> | <sub>39–​47 @32K；​MLX 引擎 46–​54；​pi agent 会话 31–​37</sub> | <sub>KLD 0.049 vs exact 4bpw（​优于 exact 3bpw 0.112）​…</sub> | <sub><a href="https://github.com/jason-huanghao/qwen4-35b-16gb-mac">#171 qwen4-​35b-​16gb-​mac</a></sub> |
| <sub>统一内存</sub> | <sub>AMD Ryzen AI Max+​ 395 128GB 共享内存</sub> | <sub>llama.cpp</sub> | <sub>UD-​Q4_​K_​M</sub> | <sub>42.56 平均 /​ 峰值 ~49；​TTFT 0.2–​0.3s</sub> | <sub>1M 上下文下可读；​单条视频转述，​未独立复核</sub> | <sub><a href="https://aipick.news/items/iu5ghbnaizv4ld6mroteqvacj">#N9 AIPick 转述视…</a></sub> |
| <sub>统一内存</sub> | <sub>AMD Strix Halo 128GB（​统一内存）</sub> | <sub>llama.cpp b13084…</sub> | <sub>Q8_​0（​GGUF，​~52GB）​…</sub> | <sub>Q8_​0 42.0；​Q4_​K_​M 46 @8K；​对照 Flash-​Next 25…</sub> | <sub>同机对照：​Flash-​Next TED 0.943 最佳但慢一半且占满整机；​thinking 约翻倍耗时不涨准确率…</sub> | <sub><a href="https://llamaperf.com/report/f49ab031-3b9e-4798-8dc3-8503a82188d4">#90 llamaperf</a></sub> |
| <sub>统一内存</sub> | <sub>Mac mini M2 Pro 32GB</sub> | <sub>Magnitude v0.3.16（​开发者自测，​旧版）</sub> | <sub>NVFP4（​RadixArk ModelOpt）​44GB…</sub> | <sub>36</sub> | <sub>⚠️唯一 v0.3.16 条目，​不与 v0.3.20 混比；​统一内存 +​ 内置 SSD 流式，​非第三方</sub> | <sub><a href="community/magnitude-v0320-nvfp4/README.md">#46 Magnitude</a></sub> |
| <sub>统一内存</sub> | <sub>Mac mini M4 16GB 统一内存…</sub> | <sub>llama.cpp v1.1.1…</sub> | <sub>UD-​IQ2_​XXS（​23.4GB…</sub> | <sub>29–​31（​中位 31.0）​；​长上下文 30.5</sub> | <sub>20 次请求 0 错误；​质量 10 项全过；​峰值 swap 6.2GB，​内存可用仅 7%</sub> | <sub><a href="https://www.cnblogs.com/zhaolongisme/p/23881942">#N5 天海沙 /​ 博客园</a></sub> |
| <sub>统一内存</sub> | <sub>Apple M4 32 GiB（​纯 CPU…</sub> | <sub>llama.cpp b13709…</sub> | <sub>Unsloth UD-​IQ3_​XXS…</sub> | <sub>14.734 tok/​s 中位（​10 条短编码请求，​90–​350 tok prompt）</sub> | <sub>范围 12.821–​15.086 tok/​s；​10/​10 本地检查通过…</sub> | <sub><a href="https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/issues/6">#200 @WalkeYu ·​ issue #6</a></sub> |
| <sub>统一内存</sub> | <sub>Apple M5 MacBook Air 32GB…</sub> | <sub>KV Rebuild（​模型状态写盘并按需重载，​无重训练）</sub> | <sub>Qwen4-​35B-​A3B 原版权重（​KV 状态磁盘重建）</sub> | <sub>10.04 tok/​s–​11.38 长回复（​含提问与首 token 7.48–​8.45…</sub> | <sub>771/​771 token ID 与全 KV 参考逐位一致；​峰值进程内存 7.14 GB…</sub> | <sub><a href="https://github.com/enescingoz/kv-rebuild">#210 kv-​rebuild</a></sub> |
| <sub>服务器</sub> | <sub>MI355X</sub> | <sub>SGLang</sub> | <sub>BF16 +​ EAGLE monokernel</sub> | <sub>c1 494.3（​+​41.6%）​，​c4 1,007.8（​+​11.1%）</sub> | <sub>P90 交互性 +​22–​28%</sub> | <sub><a href="https://github.com/sgl-project/sgl-amd-mono/pull/254">#17 PR #254</a></sub> |
| <sub>服务器</sub> | <sub>MI355X (gfx950)</sub> | <sub>TokenSpeed</sub> | <sub>AMD Quark MXFP4 +​ monokernel</sub> | <sub>673 /​ user（​c1）​，​TTFT 0.115 s</sub> | <sub>GSM8K 94.5%，​batch16 TPOT 5.0→3.2 ms</sub> | <sub><a href="https://github.com/lightseekorg/tokenspeed/pull/4173">#16 PR #4173</a></sub> |
| <sub>服务器</sub> | <sub>NVIDIA A100-​SXM4-​80GB（​2020，​2.0 TB/​s）</sub> | <sub>llama.cpp 61 补丁 hyperopt</sub> | <sub>⚠ Qwen4-​35B-​A3B-​Cyber-​Q4_​K_​M…</sub> | <sub>0K 峰值 427.31 /​ 稳态 322.59；​4K 378.29 峰值；​8.36M 唯一代码 283.84 峰值…</sub> | <sub>⚠ 5/​5 needle；​bit-​exact 校验；​同仓 M3 Pro 36GB 峰值 82.59</sub> | <sub><a href="https://github.com/GBMilady/qwen4-hyperopt">#118 qwen4-​hyperopt</a></sub> |
| <sub>服务器</sub> | <sub>NVIDIA H200（​Hopper，​BF16…</sub> | <sub>live-​vlm P2.6B（​单图 CUDA Graph +​ 原…</sub> | <sub>BF16（​无损基线）</sub> | <sub>287.3 tok/​s 贪婪 MTP K=​3（​198.8 原始 CUDA Graph；​259.5 XML 工具调用…</sub> | <sub>2.36 平均接受草稿/​周期；​3.5–​3.9 ms/​tok；​从 P2.0 22.5 → P2.6B 287.3</sub> | <sub><a href="https://github.com/PrithviSeran/live-vlm">#204 live-​vlm</a></sub> |
| <sub>服务器</sub> | <sub>B200</sub> | <sub>llama.cpp</sub> | <sub>Unsloth UD-​IQ4_​XS</sub> | <sub>172.3 (tg128)</sub> | <sub>准确率 95.2%，​KLD 0.0532，​Top-​1 91.83%</sub> | <sub><a href="https://unsloth.ai/docs/models/qwen4">#1 Unsloth</a></sub> |
| <sub>服务器</sub> | <sub>B200</sub> | <sub>llama.cpp</sub> | <sub>Unsloth UD-​Q4_​K_​XL</sub> | <sub>167.3</sub> | <sub>95.0%，​KLD 0.0375，​Top-​1 93.20%</sub> | <sub><a href="https://unsloth.ai/docs/models/qwen4">#2 Unsloth</a></sub> |
| <sub>服务器</sub> | <sub>Huawei Ascend 910C 单 Die…</sub> | <sub>qwen4_​35b_​a3b_​ascend v2.0…</sub> | <sub>Qwen4-​35B-​A3B-​w4a8c8…</sub> | <sub>115.0 tok/​s 6 题均值（​峰 153.8；​AR 59.7…</sub> | <sub>1.93× vs AR；​W4A8 下 DFlash2 位置严格匹配而非语义等价…</sub> | <sub><a href="https://github.com/zabr1314/qwen4-35b-a3b-ascend">#202 qwen4-​35b-​a3b-​ascend</a></sub> |
| <sub>服务器</sub> | <sub>2× B200</sub> | <sub>vLLM Dynamo</sub> | <sub>FP8 recipe</sub> | <sub>未公开吞吐</sub> | <sub>文本/​图像/​视频/​工具调用均通过</sub> | <sub><a href="https://github.com/ai-dynamo/dynamo/pull/20058">#18 PR #20058</a></sub> |
| <sub>多卡</sub> | <sub>RTX 5070 Ti 16GB /​ RTX 3090 24GB…</sub> | <sub>JetBrains Strata fork…</sub> | <sub>Unsloth UD-​Q3_​K_​XL…</sub> | <sub>5070 Ti 16GB 324（​450K 134）​；​3090 24GB 321（​vs upstream 1.8×）​…</sub> | <sub>Terminal-​Bench 2.1 66/​88（​75.0%，​vs full server FP8 55/​88）​…</sub> | <sub><a href="https://blog.jetbrains.com/junie/2026/12/qwen4-35b-junie-local">#100 JetBrains</a></sub> |
| <sub>多卡</sub> | <sub>NVIDIA Tesla M40 24GB +​ GTX 1080 Ti 11GB…</sub> | <sub>m40forge（​Maxwell 手写内核）</sub> | <sub>Q4_​0（​llamaxwell 内核）</sub> | <sub>63.5（​M40 +​ 1080 Ti，​greedy 德语散文）​；​M40 单卡 57.3；​llamaxwell-​35 42</sub> | <sub>单请求；​聊天采样 75.4–​76.4 /​ 最高 390 字段；​Qwen3.6 同类 106</sub> | <sub><a href="https://github.com/kn0sti/m40forge">#192 m40forge</a></sub> |
| <sub>多卡</sub> | <sub>4× Apple M1 MacBook Air…</sub> | <sub>qwen4-​blood-​ring…</sub> | <sub>MLX Qwen4-​35B-​A3B-​oQ4e-​mtp</sub> | <sub>Standard 60.98（​8 prompt×10）​/​ 40 变化 64.89…</sub> | <sub>K=​1 ANE 95.8% 重叠；​R3 8GB Air B4 L4 360.8 tok/​s/​rank…</sub> | <sub><a href="https://github.com/s-smits/qwen4-blood-ring">#190 qwen4-​blood-​ring</a></sub> |
| <sub>多卡</sub> | <sub>2× NVIDIA RTX 5090 32GB…</sub> | <sub>vLLM main bbeefbde4d（​r25…</sub> | <sub>Swift-​Qwen4（​FP8 L15–​24 +​ 30L s…</sub> | <sub>559.0 tok/​s Floor c1（​r25；​r20 sign-​SGD 529.9…</sub> | <sub>同协议 KL vs Swift-​Qwen4 BF16：​r20 sign-​SGD 0.0163 frozen…</sub> | <sub><a href="https://github.com/adrienbrault/qwen4-35b-a3b-2x-rtx5090">#201 qwen4-​35b-​a3b-​2x-​rtx5090</a></sub> |
| <sub>多卡</sub> | <sub>2× NVIDIA RTX 2080 Ti 22GB…</sub> | <sub>LaJiLao（​qwen4exp TP…</sub> | <sub>Unsloth UD-​Q4_​K_​XL shard1 +​ PL…</sub> | <sub>200.68 ± 1.50（​tg512 206.66）​；​同机 Strata 无 draft 95.01…</sub> | <sub>固定 prompt 前 5 token 与 Strata 一致（​11751 13 561 6511 314）​…</sub> | <sub><a href="https://github.com/HeisenbergUwU/LaJiLao">#199 LaJiLao</a></sub> |
| <sub>多卡</sub> | <sub>2× Ascend 310P（​TP=​2，​8 slots…</sub> | <sub>aerinfer-​ascend（​自研 C+​+​20…</sub> | <sub>GGUF 直读 UD-​Q4_​K_​XL…</sub> | <sub>32.6（​C1 聚合，​vllm-​ascend310p 对照 28.57）​…</sub> | <sub>8 逻辑 slot，​kMaxBatch=​32；​HCCL AllReduce；​bit-​exact 算子校验</sub> | <sub><a href="https://github.com/wdhash119/aerinfer-ascend">#123 aerinfer-​ascend</a></sub> |
| <sub>多卡</sub> | <sub>2× NVIDIA RTX 2080 Ti 22GB…</sub> | <sub>T-​Engine /​ QEngine…</sub> | <sub>A-​KF（​KF4 网格专家 +​ 加载时 INT8 稠密…</sub> | <sub>289.0 tok/​s k=​4 DFlash2 2 GPU（​223.4 1 GPU；​k=​0 155.5 /​ 122.2）</sub> | <sub>WikiText-​2 PPL 6.2817（​vs llama.cpp UD-​Q4_​K_​XL 6.2402 +​0.67…</sub> | <sub><a href="https://github.com/Adamyno/T-Engine">#237 T-​Engine</a></sub> |
| <sub>多卡</sub> | <sub>2× Intel Arc B580 12GB（​SYCL…</sub> | <sub>arc-​engine（​C+​+​20 SYCL/​ESIMD…</sub> | <sub>XeBit3 production profile…</sub> | <sub>约 180 @262K（​XeBit3，​81% 接受率；​GGUF UD-​IQ4_​XS 147.3 @4K -​-​mtp 1）</sub> | <sub>上下文无关解码；​180.5/​180.3/​180.7/​180.3 同提示扫描</sub> | <sub><a href="https://github.com/eSlider/arc-engine">#232 arc-​engine</a></sub> |
| <sub>多卡</sub> | <sub>2× Intel Arc B580 12GB…</sub> | <sub>xe-​serve v0.18.0…</sub> | <sub>XeBit4.3 +​ DFlash-​2…</sub> | <sub>153.9–​237.9 短/​代码（​134.6–​147.2 散文）​；​16K/​16K 205.8；​32K/​32K 186.8</sub> | <sub>无草稿基线 111.9–​128.7；​10.78/​9.85 GiB 每卡（​视觉在 RAM）​；​912 GB/​s 聚合带宽</sub> | <sub><a href="https://github.com/mrelmida/b580-xeserve-cookbook">#175 b580-​xeserve-​cookbook</a></sub> |
| <sub>多卡</sub> | <sub>2× NVIDIA V100-​SXM2 16GB…</sub> | <sub>Scream V100 /​ q4e（​Volta 移植）</sub> | <sub>Unsloth UD-​Q4_​K_​XL…</sub> | <sub>189 tok/​s–​273 写作（​llama.cpp 同文件 106–​109；​1.7–​2.6×）</sub> | <sub>opt -​-​batch 2 双槽共解码 ~245（​聚合）​；​独立 run-​ID 排除前缀缓存作弊</sub> | <sub><a href="https://github.com/Code-of-the-Geeks/scream-v100">#236 scream-​v100</a></sub> |
| <sub>多卡</sub> | <sub>4× NVIDIA Tesla V100 16GB…</sub> | <sub>1CatRT v2.1.0 /​ 自研无 NVLink 服务栈</sub> | <sub>Qwen4-​35B-​A3B NVFP4</sub> | <sub>186 tok/​s–​251 无 NVLink（​1CatRT v2.1.0 172–​199）​…</sub> | <sub>4×32 GB V100 各限 16,144 MiB 运行…</sub> | <sub><a href="https://github.com/ProprietaryLegal/V100-4x16GB-Qwen4-35B-A3B-NVFP4">#213 V100-​4x16GB-​Qwen4-​35B-​A3B-​NVFP4</a></sub> |
| <sub>多卡</sub> | <sub>2× AMD Radeon RX 6900 XT 16GB…</sub> | <sub>Strata prod/​v0238-​tp…</sub> | <sub>Q4_​K_​S /​ UD-​Q4_​K_​XL GGUF +​ Str…</sub> | <sub>135–​164 解码（​双卡 TP2 单请求）</sub> | <sub>Ryzen 5 5600X +​ 128 GB RAM；​PCIe 4.0 x8 双卡；​12 轮工具循环</sub> | <sub><a href="https://github.com/Vop3p/dual-6900xt-flash-next-tuning">#143 dual-​6900xt-​flash-​next-​tuning</a></sub> |
| <sub>多卡</sub> | <sub>3× NVIDIA P102-​100 10GB…</sub> | <sub>p102-​3gpu-​qwen4（​AI agent 编写 CUDA…</sub> | <sub>Qwen4-​35B-​A3B（​定制 CUDA 核）</sub> | <sub>114 tok/​s 中位短提示贪婪（​109 生产采样；​153K 86；​stock llama.cpp 44.7）</sub> | <sub>3×10 GB Pascal 矿卡，​无 NVLink，​PCIe 0.8 GB/​s/​链路</sub> | <sub><a href="https://github.com/FarmerAndzej/p102-3gpu-qwen4">#233 p102-​3gpu-​qwen4</a></sub> |
| <sub>多卡</sub> | <sub>4× Apple M1 MacBook Air…</sub> | <sub>qwen4-​mlx-​ring（​4 节点 MLX 流水线并行…</sub> | <sub>mlx-​community/​Qwen4-​35B-​A3B-​oQ…</sub> | <sub>66.16 common-​window /​ 56.58 whole-​request（​conc=​8，​短提示）</sub> | <sub>98.05% top-​1（​1,004/​1,024）​、​+​0.0093 PPL、​0.03648 nats…</sub> | <sub><a href="https://github.com/s-smits/qwen4-mlx-ring">#172 qwen4-​mlx-​ring</a></sub> |
| <sub>手机</sub> | <sub>Samsung Galaxy S26 Ultra…</sub> | <sub>TensorFold Android v0.4.0…</sub> | <sub>Qwen4-​35B-​A3B（​手机端约 47 GB）</sub> | <sub>7.8 tok/​s 典型（​13.6 最佳；​669 token demo 7.26）</sub> | <sub>手机端离线运行 Qwen4-​35B-​A3B；​同机 LFM3-​1.7B 31.8…</sub> | <sub><a href="https://github.com/ThinkOffApp/tensorfold-android">#223 tensorfold-​android</a></sub> |
| <sub>手机</sub> | <sub>Motorola Edge+​ 2023（​Snapdragon 8 Gen 2…</sub> | <sub>moto-​qwen（​手机闪存直读 +​ Hexagon NPU 草…</sub> | <sub>UD-​IQ1_​S（​21.27 GB…</sub> | <sub>6.0 tok/​s 中位（​5 次；​关闪存专家读 CPU 上限 10.7）</sub> | <sub>Qwen3-​1.7B Q4_​0 在 Hexagon NPU 40.4 tok/​s（​CPU 5.7）</sub> | <sub><a href="https://github.com/phantomic12/moto-qwen">#235 moto-​qwen</a></sub> |
| <sub>CPU</sub> | <sub>AMD Zen 4 AVX-​512 CPU…</sub> | <sub>Gwenedeg v0.12 -​-​repack…</sub> | <sub>Unsloth UD-​IQ4_​XS</sub> | <sub>41.3 tok/​s 纯 tg128（​53.4 @128K MTP；​47.2 @16T 8K…</sub> | <sub>30 GiB RAM 内可跑；​ik_​llama.cpp -​rtr 1 OOM…</sub> | <sub><a href="https://github.com/j3k0/gwenedeg">#224 gwenedeg</a></sub> |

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

- 2026-12-20（页面优化）：速度图重做为全量 109 条单流「设备 × 量化模型 × 引擎」分组条形图（按量化族着色、标场景与 ⚠）；硬件地图只保留并放大 6 列 × 6 行网格（去掉右侧路线栏与底部对决条）；首页改为三图直出（图前不再放大段说明）；114 条明细合并为一张小字表（档位列按显存归类、无横向滚动）；顶部三图 PNG 压缩到 78–470KB。

- 2026-12-21（六轮）：矩阵 114→**123 条**——新增 9 条社区一手：RTX 5090 jade（reasoning 664 / edits 1,209；115）、RTX 4090 NInfer-all Heretic GSQ-RCO（均值 606；116，⚠ 去审查衍生）、RX 7900 XTX Crimson UD-IQ4_XS（323.5；117）、A100 hyperopt（0K 峰值 427.31；118，⚠ Cyber 微调）、单卡 3090 seppia（691.2 / 1M 136；119）、DGX Spark BARE（copy/edit 224.5；120）、Snapdragon X2 ARM（chat 34.86；121）、IBM AC922 3×V100 TP3（521；122）、2×Ascend 310P（32.6；123）。速度图扩至 118 条单流。

- 2026-12-22（七轮）：矩阵 123→**130 条**——新增 7 条社区一手：RTX 3090 llamAmpere（100K 解码 370.0；124）、RTX 5090 TensorFold carbon-v6（c=1 峰值 632.3；125）、RTX 3090 Ti nefon（291.1 / 预填 19,845；126）、MI50 Ruby 2.1.3（MTP 160.9；127）、RX 9070 XT LookAtMyQuant（137；128）、CIX P1 周易 NPU（13.30–14.03；129）、PS5 Linux Vulkan（~97–100；130）。速度图扩至 125 条单流。

- 2026-12-23（八轮）：矩阵 130→**137 条**——新增 7 条社区一手：DGX Spark sojufx（C1 259.1 / C4 684.7；131）、RTX 5090 PickleEngine（1,274.4 峰值；132，⚠ 去审查）、4×V100 SGLang（~177；133）、RX 7900 XTX Tokenkessel（~150–195；134）、XDNA2+RTX 8GB Polymerase（35.4；135）、Hexagon v79 手机（11.60；136）、M5 iPad Pro / iPhone 17 Pro Max TensorFold iOS（21.3 / 13.3；137）。速度图扩至 132 条单流。

- 2026-12-24（九轮）：矩阵 137→**150 条**——新增 13 条社区一手：amperegen 三档（CMP 170HX 349 / RTX 4090 470 / RTX 5090 577；138–140）、R9700 FitQ 2.0 Int8 WMMA（396.4 copy_edit；141）、HX 370 shifter-gfx11 Vulkan（63.8 @35W；142）、2×6900 XT Strata TP2（135–164；143）、RTX 5060 Ti cuTile（115 MTP；144）、DGX Spark qwen4-engine（114；145）、RTX PRO 6000 Tessera k6（430.9；146）、RTX 4060 Laptop Ada（53.5 @64K；147）、RTX 5070 Laptop Mantissa（113；148）、Jetson Orin Nano 8GB 2-bit+MTP（26.1；149，⚠ 剪枝衍生）、Tesla V100 Strata（295；150）。速度图扩至 145 条单流。

- 2026-12-25（十轮）：矩阵 150→**164 条**——新增 14 条社区一手：RTX 5060 Ti Basalt 0.11.0 STQ 3.0bpw（code 207；151）、RTX 5090 qwen4-5090（847.17 DFlash2；152）、RTX 2070 8GB qwen4-cuda（115.49；153）、RTX 5090 Laptop MTP（241.4；154）、MI50 Ruby 2.2.2（code 258；155）、RX 7900 XT Avalon（151；156）、Arc Pro B70 Strata（124.6 prose；157）、海光 K100AI SGLang R41（90.2 C=1；158）、Ascend 910B3 w4a8（54.8；159）、RTX 4050 Laptop 6GB Tachyon（48.25；160）、GTX 1660 6GB（20.4；161）、RX 9070 XT SolemnLlama（78 chat；162）、RX 7600 XT+780M Strata（64.1；163）、RTX 5090 phylotic MDD（643.0；164，⚠ .jane 衍生格式）。速度图扩至 159 条单流。

- 2026-12-26（十一轮）：矩阵 164→**176 条**——新增 12 条社区一手：RTX 3070 Ti 8GB Strata P07（150.38 / 12/12 PASS；165）、RX 9070 XT Strata 512K（112.5；166）、RX 9070 XT Qwen4-HIP EXL3（346.6 @320K；167）、DGX Spark Nibbler（198–228；168）、DGX Spark TinyGrad（187.3 DFlash2 / 52.7 B=1；169）、RTX 5060 Laptop Halcyon（110–130 @72K；170）、16GB Mac sushi 4bpw（39–54 / KLD 0.044；171）、4×M1 Air MLX-ring（66.16；172）、RTX 5080 Basalt（679 write；173）、RX 6800 NoTensorStrata（114.0–122.2；174）、2×Arc B580 xe-serve（153.9–237.9；175）、RX 7800 XT RedStrata（97.3 Python；176）。速度图扩至 171 条单流；新增「同体积量化质量对比」图。

- 2026-12-27（十二轮）：矩阵 176→**199 条**——新增 23 条社区一手：M4 Pro strata-metal（135.34；177）、AMD BC-250 PreonStar（105.3；178）与 q36（61.6；179）、RX 6700 XT DeaSTL 七档扫描（48.3；180）、RTX 3090 thc1006（134.13；181）、RTX 5060 Ti KGuile NVFP4（173；182）、Tesla V100 volta-revival（203.5；183）、RTX 3060 strata-lab（159.91；184）、RTX 5080 Heretic NVFP4（会话 406 / structured 1,622；185，⚠）、M4 Pro synapse hybrid（120.4；186）、M5 Pro gorilla-alloy（256.6；187）、MacBook M5 16GB dotori（53.5；188）、Arc Pro B70 USB4（239.81；189）、4×M1 Air blood-ring（81.2；190）、DRIVE Thor pico-thor NVFP4（417.9；191）、M40+1080 Ti m40forge（63.5；192）、RX 6700 XT ocak（101；193）、5070 Ti Laptop Basalt Unbound（317 @250K；194，⚠）、RTX 3060 strata-relic（160.83；195，⚠）、RTX 2050 polystrata（35.9；196）、RTX 5090 FP8 引擎（91.4；197）、DGX Spark Blood（77.67；198）、2×RTX 2080 Ti LaJiLao（200.68；199）。速度图扩至 194 条单流；质量图新增 BFuzed 分级（BFuzed8.88：KLD 0.0147 / Top-1 97.35%）与 16GB 配方 / V100 组。
- 2026-12-27（issue #6 · @WalkeYu）：并入 Apple M4 32 GiB 纯 CPU 实测（UD-IQ3_XXS、llama.cpp b13709、8192 上下文、10 条短编码请求 decode 中位 14.734 tok/s，12.821–15.086；⚠ 短提示自定义单观测，与定长 llama-bench / Metal / 投机解码 / 长上下文分开统计）；矩阵 199→**200 条**，速度图 194→195 条单流；原始 CSV 与 Provenance 见 [apple-m4-32gb-cpu-iq3xxs-issue6](assets/community/apple-m4-32gb-cpu-iq3xxs-issue6/README.md)，贡献者 [@WalkeYu](https://github.com/WalkeYu) 已署名。
- 2026-12-28（十三轮）：矩阵 200→**214 条**——新增 14 条社区一手：2×5090 Swift-Qwen4 r25 559.0（sign-SGD KL 0.0348）、Ascend 910C 115.0、Tesla P100 23.0、H200 live-vlm 287.3、RTX 3090 裸机 llm.asm 149.0、RTX 5090 Qwen4-Apex 749.8、RTX 4080 Augur 114.5、M1 Max Splash 151.4、2×7900 XTX gfx11-engine 256.4、M5 Air KV Rebuild 10.04、Strix Halo 128GB Strata 73.5、gfx1151 facthhorium 71.9、4×V100 186–251、M1 Pro Pack-of-Pups 61.26。速度图扩至 209 条；质量图新增同协议 E（Swift-Qwen4 sign-SGD）与 F（g0lden 同会话 Wikitext PPL）。
## 10. 数据来源

- 2026-12-20 社区档案（107–110 原始记录与 caveat）：[assets/community/github-2026-12-20/README.md](assets/community/github-2026-12-20/README.md)
- 2026-12-28 社区档案（201–214 原始记录与 caveat）：[assets/community/github-2026-12-28/README.md](assets/community/github-2026-12-28/README.md)
- 2026-12-29 社区档案（215–225 原始记录与 caveat）：[assets/community/github-2026-12-29/README.md](assets/community/github-2026-12-29/README.md)
- 2026-12-30 社区档案（226–238 原始记录与 caveat）：[assets/community/github-2026-12-30/README.md](assets/community/github-2026-12-30/README.md)
- 2026-12-29（十四轮）：矩阵 214→**225 条**——新增 11 条社区一手：RTX 5090 Zero Hops 355 散文/510 代码、RTX PRO 4000 SFF Infernix 240.2–257.7、RX 6800 XT 202–203、RX 7800 XT squid7800xt 136.07、DGX Spark Kearuga FITQ2 111.6、HyperFlare DSpine2 109.76、DGX Spark vLLM 100.2（KL 0.0247 / Top-5 99.93%）、RX 9070 XT Pumita D275 93.39、M2 Max malm 127.4、Zen4 AVX-512 Gwenedeg 41.3、Galaxy S26 Ultra TensorFold 7.8。质量图新增同协议 G/H/I（DGX Spark BF16 KL 0.0247、Pumita KL vs BF16、Gwenedeg Q4T PPL）。
- 2026-12-30（十五轮）：矩阵 225→**238 条**——新增 13 条社区一手：DGX Spark ALDRISE QTIP 2.96bpw c1 445.9、2×2080 Ti T-Engine A-KF 289.0、RTX 3090 ZeusLLM DF2P 295、DGX Spark v1.8 fast 195.8、2×Arc B580 XeBit3 180、RTX PRO 4000 SFF Basalt 148.1、RX 9060 XT Radiance 145、Arc B580 Strata 126、3×P102-100 114、DGX Spark UD-Q8_K_XL 101、DGX Spark REXL3 93.7、2×V100 Scream 189、Moto Edge+ 手机 6.0。质量图新增同协议 J（T-Engine sm_75 WikiText-2 PPL）。
- [@WalkeYu](https://github.com/WalkeYu) / Context Lab：Apple M4 32 GiB 纯 CPU UD-IQ3_XXS（[issue #6](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/issues/6)，[原始档案](assets/community/apple-m4-32gb-cpu-iq3xxs-issue6/README.md)）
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

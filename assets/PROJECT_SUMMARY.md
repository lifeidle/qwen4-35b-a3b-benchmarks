# Qwen4-35B-A3B Benchmarks — 项目总结

[English](PROJECT_SUMMARY.en.md) · 简体中文 · [AI 交接文档](HANDOFF.md)

> 一句话：把公开实测、作者自测和社区贡献的 Qwen4-35B-A3B 数据，按「量化档 × 硬件 × 引擎」整理成能直接查的表，再用一个选型对决器回答「24GB 到底选谁」。

仓库：<https://github.com/lifeidle/qwen4-35b-a3b-benchmarks> · 默认分支 `main` · Apache-2.0

## 为什么做这个仓库

Qwen4-35B-A3B 于 2026-12-03 开源：35B 总参 / 3B 激活 MoE，带 20B n-gram Engram 查表（PLE）和 2B MTP 头，原生 1M 上下文。发布后 48 小时内涌现大量量化档和引擎适配，但数据散落在 Unsloth 文档、ggml-org 模型卡、Strata / Basalt / TokenSpeed / SGLang 的 PR 和社区实测仓库里，口径不一、难以横向比较。

本仓库只做**数据整理、索引和选型工具**，不跑分、不跨来源混算。每个数字保留原始条件（提示词长度、KV 精度、上下文、MTP 深度、引擎版本）和来源链接；作者自测标 ★，社区贡献单独署名。

## 现在有什么

| 内容 | 数量 / 说明 |
| --- | --- |
| 硬件实测矩阵 | **56 行**（原 38 + 2026-12-08 新增 9 条一手本地实测 + ★ + 2026-12-09 PR #3 新增 RTX 4080 SUPER + 2026-12-09 Magnitude 官方自测 7 行）：覆盖 RTX 3060 / 3050 / 3090 / 4090 / 4090D / 5090 / 5060 Ti / 5070 Ti / 5080 / 4070 / 4060 Ti / 2080 Ti / RX 7600 / V100 / MI355X / B200，以及 Apple M1/M2/M3/M4/M5、Ryzen AI Max+ PRO 395、R9700、DGX Spark、RTX Spark、ASUS GX10。⚠️ 其中 40–46 行为 Magnitude 纵向自测口径，不与其余行混算 |
| 三层分类矩阵 | 每条实测打三个标签（L1 硬件/显存 × L2 量化版本 × L3 引擎驱动技术）；离线交互筛选页 `assets/matrix3d.html` + 静态总览图 + `assets/matrix3d/data.json`（唯一数据源） |
| 作者自测 | ★ RTX 5090 Laptop 24GB，llama.cpp b12973 + UD-IQ4_XS + MTP depth 1（预填充 3.4–4.0k、解码最高 157.3 tok/s） |
| 社区贡献 | PR #1（@2409324124，RTX 3090 128K MTP 96 请求原始 CSV）、issue #2（@zefstones，RTX 4060 Ti 16GB Ada Basalt 完整实测）、PR #3（@luckiday，RTX 4080 SUPER 16GB Windows seppia 三轮 + 36 条请求计时）；三人都已计入 Contributors。两笔 PR 已转为**真 merge**（贡献者原始 commit 作第二父进 main、紫色 Merged 徽章）；issue 无法 merge，已致谢并保留 open |
| 量化档位 | Unsloth Dynamic v3.1 全 21 档（体积 / 驻留 / 准确率 / KLD / Top-1）；另有 ggml-org 官方档、Strata 三档包、MLX / EXL3 / W4A16 / NVFP4 / MXFP4 |
| 引擎 | llama.cpp、Unsloth Desktop、Basalt、Strata、FreeToken、TokenSpeed、SGLang、vLLM、MLX / oMLX / Rapid-MLX、inference.rs、seppia、gufo、Infernix、hrx-loom 等 |
| 选型对决器 | `assets/decision.html`：58 档 / 9 个机构面板、双口径（A 任务分保持率拍板、B Unsloth 同源 Top-1 参考）、24GB 竖线、任意两档对决、原始数据表 |
| 在线 4D 选型 | [模型站量化选型矩阵 4D](https://models.specul.com/benchmark/matrix4d.html)：按任务 × 模型 × 显存档位 × 量化族/位宽 × 发布方口径筛选 54 档估算分；跨口径只判方向。README 顶部与 GitHub About 均有入口 |
| 顶部静态图 | hero、全景图（体积 × 估算质量）、硬件速查地图（6 档位 × 6 引擎族 + 同卡换引擎增益）；均为 2 倍 PNG + SVG，中英 × 明暗共 12 张 PNG，右下角带仓库地址与彩色图例。旧速度排行榜 `speed-by-hardware*` 保留归档、首页不再引用 |
| 文档 | 根目录只有 `README.md` / `README.en.md`；其余全部在 `assets/`：双语 BENCHMARKS、项目总结、AI 交接文档、启动脚本、实测模板 |

## 关键结论

1. **24GB 消费卡首选 `UD-IQ4_XS`**：权重驻留 20.5 GB、准确率 95.2%（BF16 95.3%），开专家缓存 131–138 tok/s。24.7 GB 驻留的 `UD-Q4_K_XL` 别当 24GB 默认，会挤压 KV Cache。
2. **4-bit 是质量拐点**：UD-IQ4_XS 已在 BF16 ±1 点噪声带内；再加比特主要改善 KLD / Top-1，主准确率几乎不动。
3. **引擎差异可达 2 倍**：同一张 RTX 3090 上 llama.cpp 109.6 → FreeToken fused 198.0 tok/s；MTP depth 2 通常是甜点，专家溢出到内存时回落到 1。
4. **同硬件换引擎收益更大**：Strata 0.2.26+ 在 4090D 上持续 167.7 tok/s（llama.cpp 同卡 53–63）；2014 Xeon + RTX 4070 上 104 vs llama.cpp 46.5。**长 prefill / RAG 反过来用 llama.cpp**，交叉点约 50K token。
5. **作者自测（最可信）**：RTX 5090 Laptop 24GB + 63.4 GiB RAM，预填充 2K–30K 稳定 3,391–4,033 tok/s，代码/推理解码 133–157 tok/s（最高 157.3），MTP +22.5%，显存 20,960 / 24,463 MiB（85.7%）。
6. **单卡 1M 上下文已可行**：seppia（C++ 裸引擎）+ UD-IQ4_XS + seal2 KV，24 GiB 卡装下 1M（4090 23.0 / 3090 22.4 GiB），needle 2/2。⚠️ 公布的 854 / 598 tok/s 是 HumanEval 短提示 + DFlash2 峰值，不是常规对话速度。
7. **服务端数据**：MI355X TokenSpeed MXFP4 673 tok/s/user、SGLang BF16 EAGLE c1 +41.6%；2×3090 vLLM FP8 202.8 tok/s + 6,903 prefill；B200 / DGX Spark 等功能验证已通过。
8. **跨模型拍板**：官方同尺子基准 × 各家量化保持率，Qwen4 的 Q4 档约 20.5 GB 拿到同侪最高分；Flash-Next 要 66 GB+ 才够到 90 分，27B / Inkling2 Mini 底子低约 22 分。这是**方向性估算**，不是实测绝对分，详情见对决器。
9. **16GB 卡跑 seppia（社区 PR #3）**：RTX 4080 SUPER 16GB + 原生 Windows seppia v0.6.3 + UD-IQ4_XS + DFlash2，12 条短提示三轮中位端到端 100.03 / decode 127.50 tok/s、TTFT P50 219.6 ms；⚠️ 需释放主机内存并把锁页上限压到 5,600 MiB，恢复后台进程后两次重试均在加载阶段失败，输入仅 32–736 token，非长上下文或常规对话吞吐结论。
10. **Magnitude 官方自测的 710 tok/s（⚠️ 纵向口径，非引擎横比）**：Magnitude v0.3.20 在 RTX 5090 32GB+64GB RAM 上报告 decode 710 / prefill 14,696 tok/s（3090 277、DGX Spark 162、3 款 Mac 99/96/36），NVFP4 44GB 模型大于显存、专家从 SSD 流式读取、64K 上下文 + 投机解码（DFlash2）+ 默认设置、数字取整；「近 3 倍」是 v0.3.20 对自己旧版（241→710）的纵向提速，开发者自测非第三方，未报告质量指标。**不可与 llama.cpp / Unsloth 的驻留显存数据混算**，不代表 Qwen4-35B-A3B 在这些卡上的通用速度。原始表与 Methodology 见 `assets/community/magnitude-v0320-nvfp4/`。

## 文件地图

- `README.md` / `README.en.md`：首页入口。顶部 hero + 全景 + 硬件速查地图；「硬件速度速查」先给 6 档位路线速查，再给按档位分组、档位内按代表速度降序的 38 行明细（⚠ 标特殊口径；三笔社区贡献的来源列直接署 `@作者 · PR/issue · 实测` 三段式，作者、链接、内容一眼可见，表下附「欢迎提 Issue/PR」引导），TL;DR、24GB 选档、按硬件找方案、FAQ、启动示例、更新记录。
- `assets/BENCHMARKS.md` / `.en.md`：完整数据。第 0 节作者自测，第 1 节 56 行矩阵（含「三层标签」列），第 2 节量化质量基线，第 3 节按引擎细分，第 4 节贡献模板，第 5 节来源清单。
- `assets/matrix3d.html` + `assets/matrix3d/data.json`：三层分类交互筛选页及其唯一数据源（104 条 × L1/L2/L3 标签）；静态总览 `assets/matrix3d/overview{,-dark}.{svg,png}`。
- `assets/hardware-guide.html`：离线交互式硬件速查页，内嵌同一份 104 条数据；按档位 / 引擎族 / 量化族 / 常规-特殊口径 / 作者自测 / 衍生权重筛选，点地图格子联动明细表；同卡换引擎增益面板独立展示。
- `assets/decision.html` + `assets/decision/data.json`：选型对决器及其唯一数据源（58 档 / 9 面板）。`data.json` 的 `meta.providerColors` 是机构配色唯一映射。
- `assets/decision/panorama*.{svg,png}`、`hardware-map*.{svg,png}`：顶部静态图（明暗 / 中英）；`speed-by-hardware*.{svg,png}` 为旧排行榜归档，不再进首页。
- `assets/author/`：作者自测图表（明暗 SVG）；`assets/hero-*.{svg,png}`：首页横幅。
- `assets/community/rtx3090-llamacpp-b13023/`、`assets/community/rtx4060ti-16gb-basalt/`、`assets/community/rtx4080super-seppia/`：社区贡献原始数据、限制条件与溯源说明。
- `assets/community/magnitude-v0320-nvfp4/`：Magnitude 官方开发者自测逐项照录表（README + benchmark.csv，7 硬件），含 Methodology 全文与「纵向提速 / SSD 流式 / 非第三方」口径警示；⚠️ 非社区投稿，是维护者从官网一手数据录入。
- `assets/run-24gb.sh` / `.ps1`：默认 UD-IQ4_XS 的一键启动脚本；`assets/benchmarks-README.md`：实测记录模板。
- `assets/PROJECT_SUMMARY*.md` / `HANDOFF*.md`：本文件与 AI 交接文档。
- `.workbuddy/tools/`：11 个本地生成器（决策页 / 全景图 / 速度图 / 硬件速查地图 / 交互速查页 / 三层矩阵 / PNG / README 重排），**不上传 GitHub**；早期质量对比与探索器脚本已随其数据源清理（详见交接文档）。

## 数据来源

[Unsloth 官方 Qwen4 指南](https://unsloth.ai/docs/models/qwen4)、[Qwen 官方模型卡](https://huggingface.co/Qwen/Qwen4-35B-A3B)、[ggml-org GGUF](https://huggingface.co/ggml-org/Qwen4-35B-A3B-GGUF)、[Strata PR #7774](https://github.com/Niko1221/Strata/pull/7774)、[Basalt PR #1263](https://github.com/jesdga95/basalt/pull/1263)、[llamaperf](https://llamaperf.com/model/qwen4)、[TokenSpeed PR #4173](https://github.com/lightseekorg/tokenspeed/pull/4173)、[ISTA-DASLab GSQ-RCO](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF)、[作者自测仓库](https://github.com/lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB)、[Magnitude 官方 benchmark](https://magnitude.dev/benchmarks#qwen4)（⚠️ 开发者自测、纵向提速 + SSD 流式），以及社区贡献的 [PR #1](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/pull/1) / [issue #2](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/issues/2) / [PR #3](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/pull/3)。完整逐条链接见 BENCHMARKS 第 5 节和 README 第 10 节。

## 状态与下一步

- 当前状态：数据、图表、决策器、双语文档均已同步到 2026-12-09 并推送远端；共 72 个文件（assets 70 + 根目录 2），根目录极简；硬件速查重做、首页图表精简、社区作者署名均已上线，树 SHA 字节级校验 72/72 一致。
- 2026-12-09：硬件速查重做——旧「速度排行榜」升级为 `hardware-map`（6 档位 × 6 引擎族覆盖图 + 6 组同卡换引擎增益），seppia 峰值 / Magnitude SSD 流式 / 衍生权重标 ⚠ 且不计入区间；README 双语速查表改为档位速查 + 38 行分组明细；新增离线交互页 `assets/hardware-guide.html`，点格子可联动全部 56 条。
- 2026-12-09：社区贡献作者在首页表格署名——补入 PR #1（@2409324124）RTX 3090 行（此前只在 changelog），三笔贡献来源列统一为 `@作者 · PR/issue · 实测` 三段式；表下加「欢迎提 Issue/PR」引导并点名三位作者。生成器 `rework_readme_quickref.py` 已幂等（重跑两次 diff 为空），以后重生成不会冲掉署名。推送 2 个 README，树 SHA 校验 72/72 一致。
- 贡献者：lifeidle、@2409324124、@zefstones、@luckiday 四人均在 Contributors API 与详情页在册。PR #1 / #3 已转为真 merge（merge commit `a3f7a450` / `0d43e326`，贡献者原始 commit 作第二父、紫色 Merged 徽章、仓库内容零改动）；issue #2 无法 merge，已致谢并保留 open。/index 类列表 API 偶有 ≤24h 缓存延迟，判据看 `/contributors` 与 commit 的 `author.login`。
- 待补：Ollama / LiteRT-LM 的公开速度表；更多 24GB 卡（3090/4090 笔记本）实测；3090/4090 上的社区 Ada Basalt 构建验证；正式质量基准（PPL / GSM8K / BFCL）。
- 注意：数据集中在 12-04 ~ 12-07 发布后一周内，引擎迭代很快；跨来源数字不可混算；峰值（短提示 + 块扩散）≠ 常规 decode。本仓库只收录数据，不负责跑分。

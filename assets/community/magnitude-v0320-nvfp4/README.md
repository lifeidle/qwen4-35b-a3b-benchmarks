# Magnitude v0.3.20 — Qwen4-35B-A3B 官方 benchmark（开发者自测）

> ⚠️ **口径警示（先看这里）**：以下数字来自 Magnitude **开发者自测**，是 Magnitude **v0.3.20 对自己旧版本**的纵向提速（例如 RTX 5090 241→710 tok/s，媒体标题「近 3 倍」即出于此），**不是**对 llama.cpp / Basalt / vLLM 等引擎的横向对比。
> 量化为 **NVFP4（RadixArk ModelOpt），磁盘占用 44 GB**，模型远大于显存，未驻留的专家按需从 **SSD 流式读取**（盘速直接影响 decode）；测试条件为 **64K 上下文 + 投机解码开启（DFlash 2 drafter）+ 引擎默认设置**，数字取整。
> **不可与采用「全专家驻留显存 / 常规对话 / 不同提示词」口径的行混算**。收录目的是展示该引擎在此特定场景下的官方主张与硬件覆盖，不代表 Qwen4-35B-A3B 在这些卡上的通用速度。

- 官方来源：[magnitude.dev/benchmarks](https://magnitude.dev/benchmarks#qwen4)（页面标注 Latest v0.3.20 · Dec 7, 2026）
- 官方仓库：[github.com/magnitudedev/magnitude](https://github.com/magnitudedev/magnitude)（Apache-2.0 / Rust，约 13k stars）
- Release：[@magnitudedev/cli@0.3.20](https://github.com/magnitudedev/magnitude/releases/tag/%40magnitudedev%2Fcli%400.3.20)（2026-12-08）
- 开发者：Tom Greenwald（GitHub [@thrgreenwald](https://github.com/thrgreenwald)，X @tomgreenwald），在 X 平台于 2026-12-08 发布相关推文；本仓库数据取自其官网 benchmark 表而非媒体转述。
- 量化模型：[magnitudedev/Qwen4-35B-A3B-GGUF](https://huggingface.co/magnitudedev/Qwen4-35B-A3B-GGUF)（NVFP4 · RadixArk ModelOpt，含 DFlash 2 drafter）

## 官方原始表（逐项照录，未改数字）

型号：Qwen 4 35B A3B — 35B total / 3B active / 256 experts / 8 per token；Drafter：DFlash 2；量化：NVFP4；On disk：44 GB。

| 硬件 | 系统内存 / 盘 | Prefill tok/s | Decode tok/s | 版本 |
| --- | --- | ---: | ---: | --- |
| RTX 5090 (32 GB) | + 64 GB system RAM · PCIe 5.0 SSD | 14,696 | **710** | v0.3.20 |
| RTX 3090 (24 GB) | + 64 GB system RAM · PCIe 4.0 SSD | 4,294 | 277 | v0.3.20 |
| DGX Spark (128 GB) | unified memory · internal SSD | 3,477 | 162 | v0.3.20 |
| Mac mini M5 Pro (48 GB) | unified memory · internal SSD | 2,176 | 99 | v0.3.20 |
| Mac mini M4 Pro (48 GB) | unified memory · internal SSD | 922 | 96 | v0.3.20 |
| RTX 3060 (12 GB) | + 32 GB system RAM · PCIe 3.0 SSD | 1,788 | 77 | v0.3.20 |
| Mac mini M2 Pro (32 GB) | unified memory · internal SSD | 531 | 36 | v0.3.16 |

媒体转述的「近 3 倍」基线（v0.3.20 对旧版，来自早期版本测试，**官网当前表未再列旧版数字**）：RTX 5090 241→710（+195%）、RTX 3090 88→276（+214%）、DGX Spark 73→162（+122%）、Mac mini M5 Pro 75→98（+31%）、M4 Pro 62→96（+55%）、RTX 3060 46→77（+67%）。3090 表中 277 与媒体 276 差 1，为取整口径。这些基线不作为横向速度数据收录。

## 官方 Methodology（原文要点）

- **Engine**：Magnitude at its default settings — 引擎自行决定多少权重留在内存、其余流式读取。
- **Machines**：RTX 5090 32GB + 64GB RAM · PCIe 5.0 SSD；RTX 3090 24GB + 64GB RAM · PCIe 4.0 SSD；RTX 3060 12GB + 32GB RAM · PCIe 3.0 SSD；DGX Spark 128GB unified；Mac mini M2/M4/M5 Pro 32/48GB unified · internal SSD。
- **Settings**：64k context, with speculative decoding on（DFlash 2 drafter）。
- **Disk**：Each model needs its size in free disk space. When a model is bigger than memory, the experts it doesn't hold are read from the SSD as they are needed, so a slower drive gives slower decode.
- **Numbers**：Measured prefill and decode speeds in tokens per second, rounded to whole numbers.

## Scope and caveats

- **纵向而非横向**：v0.3.20 对 Magnitude 旧版提速；不能解读为「比 llama.cpp 快 3 倍」。
- **SSD 流式场景**：44 GB 模型 > 12/24/32 GB 显存，未驻留专家从 SSD 读取；盘速是变量，同一数字不代表显存驻留场景。
- **Developer self-test**：开发者自测，非第三方复现；单一引擎默认设置，未做提示词/KV 精度/批处理的跨引擎对齐。
- **版本不统一**：Mac mini M2 Pro 为 v0.3.16（旧版），其余为 v0.3.20；不要混为同一版本横比。
- **质量口径缺失**：未报告 PPL / KLD / Top-1 等质量指标；NVFP4（RadixArk ModelOpt）与 Unsloth UD-IQ / UD-Q 系列不是同一量化族。
- **估算条目**：RTX 4090 350–400 tok/s、RTX 5060 Ti 16GB 125/3976 等数字仅见于媒体推文补充、官网表未列，本仓库不收录。

## Provenance

数据由仓库维护者于 2026-12-09 从 Magnitude 官方 benchmark 页（`magnitude.dev/benchmarks#qwen4`）逐项核对录入，数字与官网表格一致（取整口径照录），未做四舍五入或跨来源换算。收录决定见 README changelog 与 BENCHMARKS 口径说明。开发者本人未直接向本仓库投稿；此处引用其公开发布的一手测试，并明确标注自测与特殊口径。

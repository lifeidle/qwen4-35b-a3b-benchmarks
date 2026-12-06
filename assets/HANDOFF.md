# AI 交接文档 — qwen4-35b-a3b-benchmarks

[English](HANDOFF.en.md) · 简体中文 · [项目总结](PROJECT_SUMMARY.md)

这份文档给下一个接手的 AI 使用：目标、现状、写作规则、技术操作方式和已知坑。读完后不应该再问「这个仓库是干嘛的」。

## 1. 目标与边界

- 目标：维护 Qwen4-35B-A3B 的**量化 × 硬件 × 引擎**实测索引，速度 + 质量都要有。
- 数据来源必须是公开 GitHub / Hugging Face 仓库、官方模型卡或社区实测；作者自测要单独标 ★。
- **禁止跨来源混算**：不同提示词长度、KV 精度、批处理、采样设置的数字不能合并成新数字。
- 本仓库只收录/整理数据，不跑分。跑分在 `lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB`。
- 中英双语必须同步；图表必须明暗两套。

## 2. 当前仓库状态

- 名称：`lifeidle/qwen4-35b-a3b-benchmarks`（https://github.com/lifeidle/qwen4-35b-a3b-benchmarks）
- 默认分支：`main`；公开仓库；About 为 232 字符关键词描述；Topics 20 个。
- 改名历史：`qwen4-35b-a3b-5090-24gb` → `Qwen4-35B-A3B-5090-Laptop-24GB` → 现名。**不要再改名。**
- 注意：旧名 `Qwen4-35B-A3B-5090-Laptop-24GB` 现在是一个**不同的仓库**，里面是作者的原始实测；不要和主库混淆。
- 远端约 48 个文件；本地工作区 `C:\Users\chenhua\Desktop\qwen4-35b-a3b`。

## 3. 文件职责

| 文件 | 职责 |
| --- | --- |
| `README.md` / `README.en.md` | 首页。顶部「硬件速度速查」表、TL;DR、FAQ、启动示例、明暗图表 |
| `BENCHMARKS.md` / `BENCHMARKS.en.md` | 主数据。第 0 节作者自测，第 1 节 18 行公开矩阵，后面按引擎细分 |
| `benchmarks/README.md` | 新增实测的模板与规范（一行一个配置，保留原数值，附来源链接） |
| `assets/` | hero 横幅、Unsloth 图表、作者图表，及其暗色变体 |
| `run-24gb.sh` / `run-24gb.ps1` | 默认 UD-IQ4_XS 的 llama.cpp 启动脚本 |
| `PROJECT_SUMMARY*.md` / `HANDOFF*.md` | 项目总结与本文档 |

## 4. 加一条数据的流程

1. 先确认来源链接可访问，提取**原始数值和条件**（硬件、显存、内存、驱动、引擎版本、量化、上下文、KV 精度、MTP 深度、批处理、采样）。
2. 在 `BENCHMARKS.md` / `.en.md` 第 1 节矩阵追加一行；如果是作者自测，放第 0 节并在矩阵用 ★。
3. 如果这条数据足以改变首页结论，再同步更新 README 顶部「硬件速度速查」表和 TL;DR。
4. 中英两版同步改，数字必须一致。
5. 按 API 流程推送（见第 6 节），最后用 contents API 读回校验。

## 5. 明暗主题规则

- 所有图片用 `<picture>`：
  - `<source media="(prefers-color-scheme: dark)" srcset="assets/dark/NAME">`
  - `<source media="(prefers-color-scheme: light)" srcset="assets/NAME">`
  - `<img src="assets/NAME" alt="...">`
- 已有 PNG 暗色版：`assets/dark/`，用 `ffmpeg -i in.png -vf negate out.png` 生成。
- 作者 SVG 暗色版：`assets/author/dark/`，由浅色 SVG 做颜色映射生成：
  `#ffffff→#0d1117`，`#1f2328→#e6edf3`，`#57606a→#9198a1`，`#f0f3f6→#21262d`，`#d8dee4→#30363d`，`#8c959f→#9198a1`，`#0969da→#58a6ff`，`#bf8700→#d29922`，`#1a7f37→#3fb950`，`#daf0e2→#1a4d2e`，`#fff4e6→#3b2f10`。
- 新图如果本身颜色复杂，优先手写一套暗色 SVG，不要只靠反色。

## 6. GitHub 操作方式（重要）

- 环境里**没有 gh CLI**；用 GitHub REST API。
- 令牌文件：`C:\Users\chenhua\.config\gh_api_env\lifeidle.env`，含 `GH_ACCOUNT=lifeidle` 和 `GH_TOKEN`。**不要在输出中打印令牌。**
- PowerShell 读取令牌、构造 `Authorization: Bearer ...` 请求头；JSON body 用 UTF-8 字节发送，避免中文变 `?????`。
- 推送文件：先 `GET /repos/.../contents/PATH` 拿现有文件 sha，再 `PUT` 带 `content = base64(bytes)`、`sha`、`branch=main`、`message`。
- 新增文件不需要 sha；更新必须带 sha。
- 校验：`GET contents/PATH` 读回，比较 base64 解码后的字节数和关键字符串；`GET git/trees/main?recursive=1` 看文件数。

## 7. 已知工具限制（少踩坑）

- Bash 里 `mkdir` / 部分命令会被沙箱拦截；用 Write 工具创建目录和文件通常可行。
- Bash 不能调 `cmd.exe`；PowerShell 也不能调 `cmd.exe`（被安全策略拦截）。
- PowerShell `Add-Type` 被拦截，不能用 .NET 图像处理。
- pip 镜像 `pypi.tuna.tsinghua.edu.cn` 里找不到 `pillow` / `ninja`；图像反色用 `ffmpeg`。
- `WebFetch` 访问 Hugging Face 失败，但 PowerShell `Invoke-WebRequest` 可以正常访问。
- `git clone` GitHub 仓库曾因 SSL EOF 失败；源码可通过 `codeload.github.com/.../tar.gz/refs/heads/master` 下载并用 `tar -xzf` 解压。
- 本地曾配置过 `D:\llama.cpp-master\build-nmake`（CUDA 13.3 + MSVC），但**未完成构建**，不要假设 `llama-server.exe` 可用。

## 8. 本地路径

- 工作区：`C:\Users\chenhua\Desktop\qwen4-35b-a3b`
- 模型权重目录：`D:\models\Qwen4-35B-A3B-GGUF\UD-IQ4_XS\`（两个分片 + 可选 mmproj）
- 已下载 llama.cpp 源码：`D:\llama.cpp-master`（未构建完成）
- 显卡：RTX 5090 Laptop 24GB，驱动 617.42，CUDA 13.3，系统 RAM 63.4 GiB，Windows 11。

## 9. 别做的事

- 不要再次改仓库名。
- 不要把 `README.md` 和 `BENCHMARKS.md` 的表格混成一张大表；首页只放速查表，完整数据在 BENCHMARKS。
- 不要把作者自测伪装成公开来源数据；始终标 ★ 并链接来源仓库。
- 不要在暗色主题下留白底图片。
- 不要为了凑数编造没有公开链接的速度数字。

## 10. 可继续的方向

- 补 Ollama / LiteRT-LM 的公开体积与速度表。
- 等作者自测仓库跑出更多 24GB 配置（MTP depth 2/3、视觉、64K+）后追加到 BENCHMARKS 第 0 节。
- 补正式质量基准（PPL / GSM8K / BFCL），目前质量数据主要来自 Unsloth 的 21 档评估。
- 若需要本地跑分，先从 `D:\llama.cpp-master` 完成 CUDA 构建，再用 `run-24gb.ps1` 作为启动参数基线。
- 追踪 Strata 0.2.27+、seppia、oMLX 的版本迭代；这三者仍在快速变化，数字容易过时。
- 候选清单 `NEW_BENCHMARKS_2026-12-06.md` 里还有未入库的单点（llamaperf 110+ 报告中的其余条目、H100/B300 等），按「有原始链接 + 条件完整」标准筛选后再加；DGX Spark 已由 tonyd2wild 仓库原始 README 入库。

## 11. 2026-12-06 更新记录

- 跨源增补 13 行实测，矩阵 18 → 31 行；新增 README「按你的硬件找方案」表，方便用户按硬件 × 引擎 × 量化 × 参数对号入座。
- **Strata 已正式支持 Qwen4（0.2.26 起）**，旧文档里「未合并 PR」的表述已全部修正；Basalt 上游仍是 PR（仅 sm_120），但社区 Ada sm_89 构建已由 issue #2 贡献实测（RTX 4060 Ti 16GB）。
- 新增个人仓库实测：`sfumato-ai/seppia`（24GiB 单卡 1M 上下文）、`tonyd2wild`（2×3090 W4A16 + DFlash2）、Mykola Aleksandrov（5090 引擎横评）、Gian Luca Bailo（2014 Xeon 老卡）。
- 口径红线：seppia 854/598 tok/s 与 Tech2wild 329 tok/s 是短提示 + 块扩散草稿峰值，**不能**与 llama.cpp 长上下文 decode 混算；llamaperf 硬件榜 5090 512.9 t/s 是单次极值，不当基准。

# AI 交接文档 — qwen4-35b-a3b-benchmarks

[English](HANDOFF.en.md) · 简体中文 · [项目总结](PROJECT_SUMMARY.md)

这份文档给下一个接手的 AI：目标、现状、文件职责、操作方式、已知坑。读完不应该再问「这仓库是干嘛的」或「东西放哪」。最后更新：2026-12-20。

## 1. 目标与边界

- 目标：维护 Qwen4-35B-A3B 的**量化 × 硬件 × 引擎**实测索引，速度 + 质量都要有，并提供一个能直接拍板的选型器。
- 数据只来自公开 GitHub / Hugging Face 仓库、官方模型卡、社区实测或作者自测；作者自测标 ★，社区贡献单独署名。
- **禁止跨来源混算**：不同提示词长度、KV 精度、并发、MTP 深度、采样设置的数字不能合并成新数字。
- 本仓库只收录 / 整理数据，**不跑分**。跑分在 `lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB`。
- 中英双语必须同步；图表必须明暗两套；首页顶部图必须是 PNG（微信 / GitHub 静态渲染不显示 JS，SVG 分享失败）。
- 首页内容取舍用户有明确偏好：**全景图置顶、旧对比图不堆首页、本仓主体是设备实测、所有设备数据并入原速查表**（不要单开「家用设备」板块）。

## 2. 当前仓库状态

- 名称：`lifeidle/qwen4-35b-a3b-benchmarks`（**全小写**，不要再改名）；默认分支 `main`；公开仓库。
- 改名历史：`qwen4-35b-a3b-5090-24gb` → `Qwen4-35B-A3B-5090-Laptop-24GB` → 现名。
- ⚠️ 旧名 `Qwen4-35B-A3B-5090-Laptop-24GB` **现在是另一个仓库**（作者原始实测），不要和主库混淆。
- **根目录极简：只有 `README.md` 和 `README.zh.md`**，其余全部在单一 `assets/` 下（远端 207 个文件）。`.workbuddy/` 是本地目录，**不上传**。
- 首页结构（2026-12-20 起）：顶部「三图速览」（统一首图 / 硬件地图 / 全量速度图，图前不放解释）→ 档位路线表 → 114 条合并小字明细表（单表、档位列归类、无横向滚动）→ 跨模型质量参考 → TL;DR 与正文。
- 本地工作区：`C:\Users\chenhua\Desktop\qwen4-35b-a3b`。
- Contributors：lifeidle、@2409324124（PR #1）、@zefstones（issue #2）、@luckiday（PR #3）四人均在 API 与详情页在册。

## 3. 文件职责

| 路径 | 职责 |
| --- | --- |
| `README.md` / `README.zh.md` | 首页：三图速览（统一首图 / 硬件地图 / 全量速度图）、档位路线表、114 条单表明细（`<sub>` 小字 + 零宽断点）、跨模型质量参考、TL;DR、24GB 选档、按硬件找方案、FAQ、启动示例、changelog、来源 |
| `assets/BENCHMARKS.md` / `.en.md` | 主数据。顶部引用三层总览图；§0 作者自测（★）、§1 矩阵 114 行（末列「三层标签」）、§2 量化质量基线、§3 按引擎细分、§4 贡献模板、§5 来源 |
| `assets/matrix3d.html` | 三层分类交互筛选页（离线）。六组标签勾选联动、表头排序、只看作者/衍生；数据内嵌自 `matrix3d/data.json` |
| `assets/matrix3d/data.json` | 三层矩阵**唯一数据源**：114 条 × L1（hwTier/platform）/ L2（quantFamily/bits）/ L3（engines/techniques）；`derivative=true` 标衍生权重 |
| `assets/matrix3d/overview*.{svg,png}` | 静态三层总览图（明暗），README 顶部已撤图改文字入口，静态图移到 BENCHMARKS 双语顶部引用 |
| `assets/decision.html` | 选型对决器（交互页）。结论卡、双口径散点图、24GB 竖线、任意两档对决、原始数据表 |
| 外部入口 | 在线 [量化选型矩阵 4D](https://models.specul.com/benchmark/matrix4d.html)（模型站，54 档估算分）由 README 顶部与 GitHub About 指向；它是外部站点，本仓不托管其数据/代码，不要误当离线文件改动 |
| `assets/decision/data.json` | 决策器**唯一数据源**：58 档 / 9 面板；`meta.providerColors` 是机构配色唯一映射 |
| `assets/decision/panorama*.{svg,png}` | 顶部静态全景图（明 / 暗）；右下角彩色图例 + 仓库地址 |
| `assets/decision/hardware-map*.{svg,png}` | **首页第 2 张图**：6 列 × 6 行网格放大版（1240×1084/1100，无右侧路线栏、无底部同卡对决条；中英 × 明暗共 8 文件）；⚠ 特殊口径不进区间。生成器 `gen_hardware_map.py`，数据源 `matrix3d/data.json` |
| `assets/decision/speed-by-hardware*.{svg,png}` | **首页第 3 张图**：全量 109 条单流「设备 × 量化 × 引擎」按档位分组条形图（1220×2898，按量化族着色、标场景与 ⚠；中英 × 明暗共 8 文件）；生成器 `gen_speed_chart.py`，读 `matrix3d/data.json` |
| `assets/hardware-guide.html` | 离线交互硬件速查页：内嵌 106 条数据，档位 / 引擎族 / 量化族 / 特殊口径 / 作者 / 衍生筛选，点地图格子联动明细表；生成器 `gen_hardware_guide_html.py` |
| `assets/author/` | 作者自测图表（明暗 SVG）；`assets/dark/` 只放 qwen4-rtx3090-freetoken 暗版 |
| `assets/hero-*.{svg,png}` | 首页横幅 |
| `assets/community/rtx3090-llamacpp-b13023/` | PR #1 原始数据、96 请求 CSV、Provenance |
| `assets/community/rtx4060ti-16gb-basalt/` | issue #2 原始数据、runs.csv、限制条件、Provenance |
| `assets/community/rtx4080super-seppia/` | PR #3 原始数据、runs.csv、requests.csv（36 条）、短提示限制、Provenance |
| `assets/community/magnitude-v0320-nvfp4/` | Magnitude 官方自测逐项照录（README + benchmark.csv，7 硬件），Methodology 全文 + 纵向/SSD流式/非第三方 caveat；⚠️ 维护者从官网录入，非社区投稿 |
| `assets/run-24gb.sh` / `.ps1` | 默认 UD-IQ4_XS 的 llama.cpp 启动脚本 |
| `assets/benchmarks-README.md` | 实测记录模板 |
| `assets/PROJECT_SUMMARY*.md` / `HANDOFF*.md` | 项目总结与本文档 |
| `.workbuddy/tools/*.py`（12 个） | 本地生成器，**不上传 GitHub**：`gen_decision_html.py`、`gen_panorama_svg.py`、`gen_speed_chart.py`、`gen_hardware_map.py`、`gen_speed_chart.py`、`gen_readme_detail.py`、`gen_hardware_guide_html.py`、`rework_readme_quickref.py`、`svg_to_png.py`、`gen_matrix3d.py`、`gen_matrix3d_html.py`、`gen_matrix3d_overview.py`、`patch_benchmarks_3d.py`。早期质量对比 / 探索器时代的脚本已在其数据源删除后一并清理 |

## 4. 加一条数据的流程

1. 确认来源链接可访问，提取**原始数值 + 条件**（硬件、显存、内存、驱动、引擎版本、量化、上下文、KV 精度、MTP 深度、批处理、采样）。
2. 在 `assets/BENCHMARKS.md` / `.en.md` §1 矩阵追加一行；作者自测放 §0 并标 ★；社区贡献同时在 `assets/community/<名字>/` 建目录存原始表格、限制和署名。
3. 数据进 `matrix3d/data.json` 后，重跑 `gen_hardware_map.py` + `gen_speed_chart.py` + `gen_readme_detail.py` + `gen_hardware_guide_html.py` + `svg_to_png.py`；首页三图、单表明细与交互页会自动带上新行（速度图需在 `gen_speed_chart.py` 的 `ROWS` 里补一行人工精简标签，脚本会校验速度值出现在 decode 文本里）。特殊口径只在 ⚠ 与 caveat 中出现，不进地图区间。
4. 中英两版同步改，数字必须一致。
5. 按 API 流程推送（§7），最后回读校验字节。

## 5. 明暗主题与配色规则

- 图片用 `<picture>`：
  - `<source media="(prefers-color-scheme: dark)" srcset="assets/...-dark.png">`
  - `<source media="(prefers-color-scheme: light)" srcset="assets/...png">`
  - `<img src="assets/...png" alt="...">`
- **双层配色（2026-12-07 起）**：连线 / 点描边 = 模型色（保留「按颜色认模型」）；点**填充** = 量化机构色。这样 Qwen4 的 Unsloth 橙点和 GSQ 紫点在同一条橙色模型线上能直接分开。
  - 模型：Qwen4 橙 `#e8590c`、Flash-Next 紫 `#7048e8`、27B 蓝 `#1c7ed6`、Inkling 绿 `#2f9e44`
  - 机构：Unsloth 橙、GSQ-RCO 紫 `#7048e8`、UD@ISTA 浅橙、KLX 蓝、superalesha 绿、LAMQ 青、QUASAR 粉
  - 实心圆 / 虚线菱形 = 主机构 / 补充机构
- 机构色唯一映射在 `assets/decision/data.json` 的 `meta.providerColors`，同时写入 `quants[].panelColor` 和 `panels[].color`。**改配色先改这里，再重生成图**。

## 6. 生成器链路（重要，有坑）

本地生成器在 `.workbuddy/tools/`，从 `assets/decision/data.json` 往外生成；调用顺序：

```bash
python .workbuddy/tools/gen_decision_html.py      # data.json → assets/decision.html
python .workbuddy/tools/gen_panorama_svg.py       # data.json → panorama{,-dark}.svg
python .workbuddy/tools/gen_speed_chart.py        # 脚本内嵌数据 → speed-by-hardware 4 张 svg
python .workbuddy/tools/svg_to_png.py             # 8 张 SVG → 2 倍 PNG（Edge headless）
```

三层分类矩阵另有一套生成器（`gen_matrix3d.py` 从 BENCHMARKS 表格解析旧行 + 脚本内 `add()` 新增行 → `data.json`；`patch_benchmarks_3d.py` 反向给 BENCHMARKS 加标签列和新行）：

```bash
python .workbuddy/tools/gen_matrix3d.py           # BENCHMARKS.md + add() → assets/matrix3d/data.json
python .workbuddy/tools/gen_matrix3d_html.py      # data.json → assets/matrix3d.html（离线交互页）
python .workbuddy/tools/gen_matrix3d_overview.py  # data.json → overview{,-dark}.svg
# 再用 Edge 把两张 overview.svg 渲染成 2x PNG（viewBox 1120x628）
python .workbuddy/tools/patch_benchmarks_3d.py    # 幂等：给 BENCHMARKS 双语矩阵加标签列 + 追加 N1-N9
```

- **加一条新实测到三层矩阵**：在 `gen_matrix3d.py` 的 `add(...)` 段追加一条（写明 hardware/quantText/engineText/decode 等；衍生权重设 `derivative=True`），重跑四个脚本；`patch_benchmarks_3d.py` 只认 `NEW_ZH` 字典里的 id，新 id 要先补进去。
- `gen_speed_chart.py` 是旧排行榜生成器（数据硬编码在 `ROWS`），**首页已不再引用**；现行首页图走 `gen_hardware_map.py`，直接读 `matrix3d/data.json` 的 74 条，档位/引擎族/特殊口径映射都在脚本顶部，新增引擎要补 `FAMILIES`/`LEGEND` 与 `family_of()`。
- `gen_hardware_guide_html.py` 把 `matrix3d/data.json` 内嵌成 `assets/hardware-guide.html`；改数据后重跑即可，无需手改 HTML。交互页与静态图共用同一套引擎族/档位语义，改分类时两边都要改。
- `svg_to_png.py` 用 Edge：`C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe`，`--force-device-scale-factor=2`，按 viewBox 尺寸截图。
- ⚠️ **`decision/data.json` 是唯一权威源，没有上游生成器**：早期从 `bench_matrix/data.json` 等目录派生它的 `gen_decision.py` 已随源目录删除而清理（2026-12-09）。要改档位 / 配色就直接编辑 `data.json`，再跑上面的 HTML / 全景图 / PNG 生成器。**不要试图重建旧的派生链**——那些中间目录（quality / bench_matrix / unsloth_compare / fidelity / est_score / single_metric / model_family）都已删除，重建只会覆盖现有 58 档数据。
- ⚠️ `gen_matrix3d.py` 的 BENCHMARKS 解析必须按**实际列数**取来源：11 列时来源是 `cells[10]`（第 10 列是「三层标签」），旧版误取 `cells[9]` 会把标签写进 `source` 且 `sourceUrl` 为空；2026-12-09 已修，重跑后应与原有记录零字段差异。
- 新引擎要同时补三处：`gen_matrix3d.py` 的 `ENGINES` 列表、`detect_engine()` 的 `order` + 映射字典、以及 `detect_techniques()`（若要识别新技术）。例如 Magnitude 在 2026-12-09 补了 `Magnitude` 引擎与 `SSD流式` 技术，否则会被归为「其他」。
- ⚠️ **官方自测 / 特殊口径数据（如 Magnitude v0.3.20）**：逐项照录到 `assets/community/<name>/`（README + CSV + Methodology + caveat），BENCHMARKS 打 ⚠️ 并写清「纵向 vs 旧版、SSD 流式、非第三方、不可混算」；三层矩阵照常收录（按硬件可筛），但 **不进 `gen_speed_chart.py` 的 ROWS、也不进 `gen_hardware_map.py` 的格子速度区间**（只在格子上打 ⚠），只在 README 速查表与交互页「只看特殊口径」中呈现并在图注说明。「近 3 倍」类说法一律注明是对旧版自测提速，不是引擎横比。
- ⚠️ 生成 HTML 的路径必须是 `assets/decision.html`（`gen_decision_html.py` 里 `path = os.path.join(ROOT, 'assets', 'decision.html')`）；曾因写到根目录导致 README 指向旧文件。
- 每次重生成后，用关键词计数校验：`qwen4-gsq`、`panelColor`、`线色 = 模型`、档数 58 / 面板 9。

## 7. GitHub 操作方式

- 环境里**没有 gh CLI**，用 GitHub REST API。
- token 文件：`C:\Users\chenhua\.config\gh_api_env\lifeidle.env`（`GH_TOKEN` 等）。**不要在输出中打印令牌。** Python 脚本逐行 `key=value` 解析，注意 `strip('"')`。
- 推送单个文件：
  ```python
  GET  /repos/{repo}/contents/{path}?ref=main       # 拿 sha（404 则无 sha）
  PUT  /repos/{repo}/contents/{path}
       {'message':..., 'content': base64(bytes), 'sha': sha, 'branch':'main'}
  ```
- **大 PNG 回读不要用 contents API**（`IncompleteRead`）：用 `https://raw.githubusercontent.com/lifeidle/qwen4-35b-a3b-benchmarks/main/<path>` 下载后逐字节 / SHA-256 比对。raw 有 CDN 缓存，必要时加 `?cb=<时间戳>`。
- 多文件想放进同一个 commit，用 Git Data API：`git/blobs` → `git/trees`（带 `base_tree`）→ `git/commits` → `PATCH git/refs/heads/main`。
- 校验：`GET contents/PATH?ref=main` 解码后与本地字节比对；`GET git/trees/main?recursive=1` 看文件数（推送 9 个新文件后应为 72 个 blob）。

## 8. 贡献者署名规则（踩过坑，照做）

- **首选：真 merge。** 对 PR，最优做法是让贡献者的原始 commit 作为第二父进入 main 历史——贡献者拿到紫色 Merged 徽章、自己的 commit 原样进历史、contribution graph 正确，这是对贡献者最尊重的方式。即使 PR 显示 `mergeable=dirty`（内容已用别的方式落地、措辞略有差异），也能用 Git Data API 构造 merge commit 绕开：
  1. `GET commits/main` 取当前 tree sha 与 HEAD sha；`GET pulls/N` 取 `head.sha`。
  2. `POST /git/commits`，`tree` = 当前 main tree（**内容零改动**），`parents` = `[当前 main HEAD, PR head sha]`，message 用 `Merge pull request #N from <owner>/<branch>`。
  3. `PATCH /git/refs/heads/main` 指向新 commit。GitHub 检测到 base 含 PR head 的 merge commit 后会在约 3 秒内自动标记 `merged=true`。
  4. **已验证**：PR #3 → `0d43e326`（第二父 luckiday `c9f8cc39`）、PR #1 → `a3f7a450`（第二父 2409324124 `dbed945f`），tree 前后同为 `4d509031`。
- **base 过旧不宜直接点合并按钮**：会回退后续结构（三层标签列、N 行等）。上面构造 merge commit 的方式不动 tree，正好规避。
- **Issue 不能被 merge**（无分支无 diff）。体面收尾 = 在 issue 里评论写明「内容已并入 + commit + 致谢 + issue 无法 merge 的机制」，保持 open 供后续补充；@zefstones 的 issue #2 即如此处理。
- **备选（无法 merge 时）**：用 Git Data API 生成带真实文件改动的 commit，`author`/`committer` 设为对方 noreply 邮箱，或在 message 写 `Co-authored-by:`。GitHub 算 contributor **只看提交作者邮箱**，与来源是 PR 还是 Issue 无关；PR/Issue 本身不计数。
- GitHub 索引有延迟：`/contributors` 与 `commits?author=` 是两套缓存，真 merge 后当场可能仍显示旧值（最长约 24h）。**判断标准看 `GET commits/{sha}` 的 `author.login` 与 `/contributors` 最终一致性，不要因列表未即时刷新而反复补提交让头像跳。** 2026-12-09 验证：两个真 merge 后 Contributors API 当场显示四人齐全（lifeidle/2409324124/zefstones/luckiday）。

## 9. 已知工具限制（少踩坑）

- Bash 里 `mkdir` 有时被沙箱拦截；`Write` 工具通常可直接创建目录和文件。
- Bash / PowerShell 不能调 `cmd.exe`；PowerShell `Add-Type` 被拦截。
- pip 镜像找不到 `pillow` / `ninja`；图像反色用 `ffmpeg` 或现成的 `svg_to_png.py`。
- `WebFetch` 访问 Hugging Face 曾返回 502；改用 WebSearch 多源交叉，或 PowerShell `Invoke-WebRequest` / `curl`。
- `git clone` GitHub 仓库曾因 SSL EOF 失败；可改用 `codeload.github.com/.../tar.gz/refs/heads/main` + `tar -xzf`。
- 本地曾有 `D:\llama.cpp-master\build-nmake`（CUDA 13.3 + MSVC）但**未完成构建**，不要假设 `llama-server.exe` 可用。

## 10. 本地路径

- 工作区：`C:\Users\chenhua\Desktop\qwen4-35b-a3b`
- 模型权重：`D:\models\Qwen4-35B-A3B-GGUF\UD-IQ4_XS\`（两个分片 + 可选 mmproj）
- llama.cpp 源码：`D:\llama.cpp-master`（未构建完成）
- 显卡：RTX 5090 Laptop 24GB，驱动 617.42，CUDA 13.3，RAM 63.4 GiB，Windows 11

## 11. 别做的事

- 不要再次改仓库名；不要把内容移出 `assets/` 回到根目录；不要把 `.workbuddy/` 上传。
- 不要把 README 速查表和 BENCHMARKS 矩阵混成一张大表；首页只放速查，完整数据在 BENCHMARKS。
- 不要把作者自测伪装成公开数据；始终标 ★。
- 不要为了凑数编造没有公开链接的速度数字；不要把峰值（短提示 + 块扩散）当常规 decode。
- 不要在暗色主题下留白底图片；首页顶部图必须用 PNG 不用 SVG。
- 不要寻找 / 重建 `gen_decision.py` 或任何 `bench_matrix` 派生脚本（已清理，见 §6）；`decision/data.json` 直接编辑即可。
- 不要把衍生权重（无审查 / Heretic / 混合精度定制量化）与官方 Qwen4 原版权重混排比较；三层矩阵里标 `derivative=true`、页面上标 ⚠️ 单列。
- 不要在三层矩阵里跨层相减数字（换量化/换引擎/换技术各是一维），也不要把二手转述（视频/聚合站）当成作者一手实测。

## 12. 可继续的方向

- 补 Ollama / LiteRT-LM 的公开体积与速度表。
- 等作者自测仓库跑出更多 24GB 配置（MTP depth 2/3、视觉、64K+）后追加到 BENCHMARKS §0。
- 补正式质量基准（PPL / GSM8K / BFCL）；目前质量数据主要来自 Unsloth 21 档和 ISTA GSQ-RCO 4 档。
- 验证社区 Ada Basalt 构建在 3090 / 4090 上是否可用（issue #2 只在 4060 Ti 16GB 单机验证过）。
- （已关闭）恢复 `bench_matrix` 数据链：相关脚本已在 2026-12-09 清理，继续直接维护 `decision/data.json`。
- 追踪 Strata 0.2.27+、seppia、oMLX 的版本迭代；数字容易过时。

## 13. 近期更新记录

- 2026-12-06：目录精简为「根目录只有两个 README + 单一 `assets/`」，`.workbuddy/` 不上传；仓库改名全小写；顶部图改 2 倍 PNG，右下角加仓库地址；全景图置顶、旧图移出首页；所有真实设备数据并入原速查表和同一张速度图（按 tok/s 降序），删除 Qwen3-30B 代理数据和 `unified-speed*`。
- 2026-12-06：决策器上线（58 档前的 54 档版本），双口径 A/B；并入 PR #1（@2409324124，矩阵 31→35）。
- 2026-12-07：决策器加 ISTA-DASLab GSQ-RCO 面板（54→58 档 / 8→9 面板）；图表改双层配色区分机构；并入 issue #2（@zefstones，矩阵 35→38）；修正「Basalt 仅 Blackwell」的过时表述（上游 sm_120，社区 Ada 构建存在但 3090/4090 未验证）；为两位贡献者补带真实文件改动的署名提交与 Provenance，并写双语项目总结 / 交接文档。
- 2026-12-08：新增**三层分类实测矩阵**（48 条，L1 硬件/显存 × L2 量化 × L3 引擎技术）：离线筛选页 `matrix3d.html` + 静态总览 + `matrix3d/data.json` 唯一数据源，BENCHMARKS 双语矩阵加「三层标签」列；补入 9 条一手实测（N1–N9），衍生权重标 ⚠️ 单列。
- 2026-12-08：README 顶部与 GitHub About 加入在线[量化选型矩阵 4D](https://models.specul.com/benchmark/matrix4d.html)入口；它是外部站点，本仓不托管其数据 / 代码。
- 2026-12-09：并入社区 [PR #3](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/pull/3)（@luckiday）RTX 4080 SUPER 16GB + 原生 Windows seppia v0.6.3 + DFlash2 实测：12 条短请求三轮中位端到端 100.03 / decode 127.50 tok/s、TTFT P50 219.6 ms，36 条请求计时入 `assets/community/rtx4080super-seppia/`。矩阵 48→49、速查表 + 速度图 + 三层总览同步。
- 2026-12-09：把 PR #1 / #3 都改成**真正的 merge**（对贡献者最尊重）：用 Git Data API 构造 merge commit，贡献者原始 commit 作第二父进 main 历史 —— PR #3 `0d43e326`（第二父 luckiday `c9f8cc39`）、PR #1 `a3f7a450`（第二父 2409324124 `dbed945f`），tree 前后都是 `4d509031`、内容零改动；两笔 PR 均显示紫色 Merged 徽章。此前代写署名提交 `183a8f33` 等被子母关系取代。issue #2（@zefstones）无法 merge，留致谢评论并保留 open。Contributors API 当场显示四人齐全。
- 2026-12-09：修复 `gen_matrix3d.py` 的列偏移 bug——BENCHMARKS 加「三层标签」列后变成 11 列，脚本仍按 9 列取 `cells[1:10]`，把标签串写进 `source`、`sourceUrl` 留空；改为 11 列时取 `cells[10]` 作来源。修复后重跑与远端原有 48 条零字段差异。
- 2026-12-09：本地目录整理——`.workbuddy/tools/` 从 32 个精简为 8 个活跃生成器，删除 23 个失效 / 过程性脚本（早期 quality / bench_matrix / unsloth_compare / fidelity / est_score / single_metric / model_family 派生链，以及 check_*.js / mockrun_*.js 探索器数据快照、一次性 README 改写脚本）；其数据源目录早已删除，脚本无法再跑。清理 4 个空 `.gitkeep`。`decision/data.json` 为唯一权威源、无上游生成器的口径写入本文档；备份留在系统临时目录，不入库。
- 2026-12-09：收录 **Magnitude v0.3.20 官方开发者自测**（Tom Greenwald 12-08 X 推文 / 官网 `magnitude.dev/benchmarks` 一手核实）：RTX 5090 decode **710** / 3090 277 / DGX Spark 162 / 3 款 Mac 99/96/36 tok/s，NVFP4 44GB SSD 流式 + 64K + 投机解码（DFlash2），数字取整，M2 Pro 为旧版 v0.3.16。⚠️ 「近 3 倍」是对旧版纵向提速（241→710），非引擎横比、非第三方、无质量指标，**不可与驻留显存行混算**。逐项照录表入 `assets/community/magnitude-v0320-nvfp4/`（README + benchmark.csv + Methodology）；BENCHMARKS 双语加 40–46 行、三层矩阵 49→56（补 `Magnitude` 引擎 + `SSD流式` 技术）、README 速查表加 5090/3090 两行，**速度图按特殊口径规则不纳入**；新引擎/新技术的三处生成器修改与官方自测收录规则写入本文档。
- 2026-12-09：**硬件速查重做**。旧 `speed-by-hardware` 速度排行榜降级为归档，首页换成 `assets/decision/hardware-map*.png`（6 显存档位 × 6 引擎族覆盖矩阵 + 6 组同卡换引擎增益），由 `gen_hardware_map.py` 直接读 `matrix3d/data.json` 生成，seppia 峰值 / Magnitude SSD 流式 / 衍生权重标 ⚠ 且不计入格子区间。README 双语速查表改为「档位路线速查 + 明细」（后因补 PR #1 行增至 38 行），生成器 `rework_readme_quickref.py`（已做成幂等，仍建议先备份）。新增离线交互页 `assets/hardware-guide.html`（生成器 `gen_hardware_guide_html.py`），点格子联动 56 条明细。远端文件从 63 增至 72；已推送、树 SHA 字节级校验 72/72 一致（raw 逐文件下载 72 个会卡死，已弃用，见 §7）。
- 2026-12-09：**首页图表精简**。三层分类总览图与硬件速查地图在硬件 × 引擎维度重叠，README 双语顶部撤下 overview 图片引用、改为文字 + `matrix3d.html` 入口，静态总览图移到 BENCHMARKS 双语顶部（文件保留）。首页逻辑链收敛为「选型全景 → 硬件速查地图 → 明细表」。
- 2026-12-09：**社区作者在首页表格署名**。用户指出首页表格看不到贡献者：PR #1（@2409324124）整行此前只在 changelog 未进首页表、issue #2/PR #3 行无作者名与 PR/issue 链接。修复：补入 PR #1 的 RTX 3090 / llama.cpp b13023 行（37→38），三笔来源列统一为 `@作者 · PR/issue · 实测` 三段式，表下加「欢迎提 Issue/PR」引导并点名三人。同步生成器 `rework_readme_quickref.py` 的 note 与中文 alt，重跑两次 diff 为空、幂等通过；38 行列数全对、断链 0。推送 2 个 README，树 SHA 校验 72/72 一致。
- 2026-12-09：**定稿项目总结 / AI 交接文档**（本节与 `PROJECT_SUMMARY`）：修正过时数字（首页明细 38 行、BENCHMARKS 矩阵 56 行、生成器已幂等、raw 校验改树 SHA），与本轮实际状态完全对齐。

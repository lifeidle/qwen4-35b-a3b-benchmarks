# Qwen4-35B-A3B Benchmarks — 项目总结

[English](PROJECT_SUMMARY.en.md) · 简体中文 · [AI 交接文档](HANDOFF.md)

> 一句话：把公开来源和作者自测的 Qwen4-35B-A3B 实测，按「量化档 × 硬件 × 推理引擎」整理成一张能直接查的表。

## 为什么做这个仓库

Qwen4-35B-A3B 于 2026-12-03 开源，35B 总参 / 3B 激活，带 20B n-gram Engram 查表和 2B MTP，原生 1M 上下文。发布后立刻出现大量量化档和引擎适配，但数据散落在 Unsloth 文档、ggml-org 模型卡、Strata / Basalt / TokenSpeed / SGLang 的 PR 和社区实测仓库里，口径不一、难以横向比较。

本仓库只做数据整理与索引，**不重复造轮子、不跨来源混算**：每条数字都保留原始条件和来源链接。

## 现在有什么

| 内容 | 数量 / 说明 |
| --- | --- |
| 公开实测矩阵 | **31 行**，覆盖 RTX 3090 / 4090 / 5090 / 5060 Ti / 5070 Ti / 4070 / 3060 / 2080 Ti / RX 7600 / V100 / Mac M5 / MI355X / B200 |
| 作者自测 | ★ 1 行：RTX 5090 Laptop 24GB，llama.cpp b12973 + UD-IQ4_XS |
| 量化档位 | Unsloth Dynamic v3.1 全 21 档，含体积、驻留、准确率、KLD、Top-1；另有 Strata 三档包、EXL3、W4A16、DFlash2 |
| 推理引擎 | llama.cpp、Unsloth Desktop、Basalt、Strata、FreeToken、TokenSpeed、SGLang、vLLM、MLX、oMLX、inference.rs、seppia 等 12+ |
| 图表 | 17 张（9 张公开来源 + 8 张作者自测），明暗两套；另有明暗 hero 横幅 |
| 文档 | 中英双语 README、BENCHMARKS、项目总结、AI 交接文档；README 新增「按你的硬件找方案」速查表 |
| 工具 | `run-24gb.sh` / `run-24gb.ps1`、实测记录模板、FAQ、`NEW_BENCHMARKS_2026-12-06.md` 候选清单 |

仓库地址：https://github.com/lifeidle/qwen4-35b-a3b-benchmarks

## 关键结论

1. **24GB 消费卡首选 `UD-IQ4_XS`**：权重驻留 20.5 GB，准确率 95.2%（BF16 95.3%），开专家缓存 131–138 tok/s。不要拿 24.7 GB 驻留的 `UD-Q4_K_XL` 当 24GB 默认。
2. **4-bit 是质量拐点**：UD-IQ4_XS 已在 BF16 ±1 点噪声带内；再往上加比特主要改善 KLD/Top-1，主准确率几乎不动。
3. **引擎差异可达 2 倍**：同一张 RTX 3090 上 llama.cpp 基线 109.6 tok/s、FreeToken fused 198.0 tok/s；MTP depth 2 通常是甜点，专家溢出到内存时改回 1。
4. **作者自测（最可信）**：RTX 5090 Laptop 24GB + 63.4 GiB RAM，预填充 2K–30K 稳定 3,391–4,033 tok/s，代码/推理解码 133–157 tok/s（最高 157.3），MTP +22.5%，显存 20,960/24,463 MiB（85.7%），并发 1/2/4 聚合 122.7/146.5/156.3 tok/s。
5. **引擎边界（已更新）**：Strata **0.2.26 起正式支持 Qwen4**（三档包 + 独立 PLE 表），decode 2.3–2.5× llama.cpp 但长 prefill 慢 1.8×，交叉点约 50K token；Basalt 上游仍只支持 Blackwell（sm_120）且 PR #1263 未合并，但社区已有 Ada sm_89 适配构建，RTX 4060 Ti 16GB + UD-Q4_K_XL v3 实测 8K 65.7 / 512K 42.9 / Hybrid MTP JSON 114.3 tok/s（issue #2，单机）；3090/4090 用该构建尚未验证，仍可用 llama.cpp 或换 Strata。
6. **单卡 1M 上下文已可行**：seppia（C++ 裸引擎）+ UD-IQ4_XS + seal2 KV，24GiB 卡装下 1M（4090 23.0 GiB / 3090 22.4 GiB），needle 2/2；⚠️ 公布的 854/598 tok/s 是 HumanEval 短提示 + DFlash2 峰值，不是常规对话速度。
7. **服务端数据**：MI355X TokenSpeed MXFP4 673 tok/s/user、SGLang BF16 EAGLE c1 +41.6%；2×3090 vLLM FP8 202.8 tok/s + 6,903 prefill；2×B200 vLLM 功能验证通过但未公开吞吐。

## 文件地图

- `README.md` / `README.en.md`：首页，顶部「硬件速度速查」表，明暗自适应图表，TL;DR、FAQ、启动示例。
- `BENCHMARKS.md` / `BENCHMARKS.en.md`：完整数据。第 0 节是作者自测，第 1 节是 31 行公开矩阵，之后按引擎细分并列出来源。
- `benchmarks/README.md`：新增实测的表格模板和测量规范。
- `assets/`：明暗横幅、Unsloth 官方图表及其暗色版、作者自测图表及其暗色版。
- `run-24gb.sh` / `run-24gb.ps1`：默认 UD-IQ4_XS 的一键启动脚本。
- `PROJECT_SUMMARY.md` / `HANDOFF.md`：本文件与 AI 交接文档（各有英文版）。

## 数据来源

[Unsloth 官方指南](https://unsloth.ai/docs/models/qwen4)、[ggml-org 官方 GGUF](https://huggingface.co/ggml-org/Qwen4-35B-A3B-GGUF)、[Strata PR #7774](https://github.com/Niko1221/Strata/pull/7774)、[Basalt PR #1263](https://github.com/jesdga95/basalt/pull/1263)、[UnsignedChad/qwen4-freetoken-mtp](https://github.com/UnsignedChad/qwen4-freetoken-mtp)、[Jfish123](https://huggingface.co/Jfish123/Qwen4-35B-A3B-Smart-16GB-GGUF)、[llamaperf](https://llamaperf.com/report/61a14a43-e42d-4358-9f70-664768f3463a)、[TokenSpeed PR #4173](https://github.com/lightseekorg/tokenspeed/pull/4173)、[sgl-amd PR #254](https://github.com/sgl-project/sgl-amd-mono/pull/254)、[Dynamo PR #20058](https://github.com/ai-dynamo/dynamo/pull/20058)，以及作者自测仓库 [Qwen4-35B-A3B-5090-Laptop-24GB](https://github.com/lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB)。

## 状态与下一步

- 当前状态：仓库可用，数据已同步；作者实测已接入；2026-12-06 跨源增补 13 行（含个人仓库真机实测）。
- 待补：Ollama / LiteRT-LM 的公开速度表；更多 24GB 显卡（3090/4090 笔记本）实测；MTP depth 2/3、视觉、64K+ 上下文；正式质量基准（PPL/GSM8K/BFCL）。
- 注意：所有数据集中在 12-04~12-05 发布后 48 小时，引擎迭代很快；跨来源数字不可混算，峰值（短提示 + 块扩散）≠ 常规 decode。
- 注意：本仓库只收录数据，不负责跑分；跑分在作者自测仓库进行。

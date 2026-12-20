# 作者自测档案 · RTX 5090 Laptop 24GB

> 本目录完整并入自 `lifeidle/qwen4-35b-a3b-5090-laptop-24gb`（12-04 创建，12-14 归档），作为本仓的**作者一手自测**原始档案。
> 该仓已改名为 `lifeidle/mistral-5-nano-nemochonk-95b-benchmarks` 并重建为 Mistral 5 Nano 基准仓；Qwen4-35B-A3B 的自测内容以本目录为准。

## 核心结果

| 指标 | 结果 |
|---|---:|
| 最快聚合解码 | **829.5 tok/s**（Basalt 0.7.2 + NVFP4 + DFlash2 spec 6 + 8 并发，5 轮中位） |
| 单请求引擎内 decode | 440.9 tok/s（DFlash2 spec 7） |
| 不换模型最佳 | Strata 0.2.29 + UD-IQ4_XS，代码 265 tok/s |
| 长上下文 | 实测通过 1,048,446 tokens，TTFT 117.6s，decode 113.9 tok/s |
| 配置矩阵 | 并发 1–8 × spec 0–8，共 72 组，每组 5 轮 |

## 目录

- [完整中文首页](README.zh-CN.md) · [Full English home](README.md)
- [四引擎横评](engine-benchmarks.md) · [Basalt 72 组矩阵 + 1M](basalt-matrix.md)
- [生产栈选型 2026-12-14（Swift NVFP4 + Basalt 0.7.3）](production-stack-2026-12-14.md)
- [基准方法](benchmarks.md) · [量化选型](quantization.md) · [引擎历史](engine-selection.md) · [FAQ](faq.md)
- [原始数据 benchmarks/](benchmarks/) · [图表 assets/](assets/)

## 与本仓主表的关系

本档案对应主表记录：`★`（llama.cpp 基线）、`47`（Strata）、`48`（Basalt）、`49`（Magnitude）、`105`（Swift 生产栈，⚠ 衍生底座）、`106`（1M 长测 + 72 组矩阵）。所有数字保持原样，口径警告见各文档。

# 社区一手档案 · 2026-12-20（第五轮，记录 111–114）

| 记录 | 来源 | 硬件 / 引擎 / 量化 | 关键数据 | 备注 |
|---|---|---|---|---|
| 111 | [Megla123/Scream-P100](https://github.com/Megla123/Scream-P100) | 2×Tesla P100 16GB · q4e 自研 · UD-Q4_K_XL | 156.3 单流；代码编辑 300/312；36K 预填 2,239 | 4 并发聚合 220（非单流）；约 3.7× llama.cpp |
| 112 | [kaze985/qwen4-35b-strata-tuning](https://github.com/kaze985/qwen4-35b-strata-tuning) | RX 9070 XT 16GB · Strata 0.1.84 HIP · UD-IQ4_XS abliterated + MTP | 151.0 decode；4,381/4,269 @14.7K prefill | ⚠ 去审查衍生；262K、视觉开启；速度波动 68–263 |
| 113 | [adeism/qwen4-35b-a3b-rtx4090-audit](https://github.com/adeism/qwen4-35b-a3b-rtx4090-audit) | RTX 4090 24GB · Strata 0.1.83 DFlash2 / Basalt-RTX40 v0.3.12 | 263.0 @128K；GSQ-RCO Q4_K_S 242.7 @120K | T1–T6 三引擎审计；Basalt +14.4–19.9% |
| 114 | [appergb/Qwen4-8G-Turbo](https://github.com/appergb/Qwen4-8G-Turbo) | 8GB 游戏本 · Qwen4-8G-Turbo 引擎 · 无审查混合精度 | 峰值 186.67 tok/s；1M；99.80% 前缀缓存 | ⚠ 无审查衍生；峰值口径、无第三方复现 |

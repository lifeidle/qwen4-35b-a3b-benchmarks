# 社区一手档案 · 2026-12-20（记录 107–110）

> 第四轮社区一手实测，逐条照录、不跨来源混算；⚠ 为衍生权重/定制口径。

| 记录 | 来源 | 硬件 / 引擎 / 量化 | 关键数字 | 备注 |
|---|---|---|---|---|
| 107 | [CheneyX2000/qwen4-strata-16gb](https://github.com/CheneyX2000/qwen4-strata-16gb) | RTX 5060 Ti 16GB + 64GB DDR5 · Strata 0.2.33 (engine 0.1.83) · Ultra 专家包（基线） | decode prose 76.5 / code 109.8 / edit 153.8 / JSON 125.6 / thinking 140.1；prefill 2,232–2,431 | 6-run median；同机对照 Hybrid 的基线 |
| 108 | 同上 | RTX 5060 Ti 16GB · Strata 0.2.33 · Hybrid：RadixArk NVFP4 路由专家 + Unsloth Q8 dense 主干 | decode 126.1 / 174.2 / 268.2 / 209.1 / 199.5（1.42–1.74× Ultra）；prefill 3,591–3,837 | 专家槽 4,306 vs 2,483；agent 1/2/4/6 = 24/26/43/66 s |
| 109 | [Drwho9726/qwen4-16gb-512k-steady](https://github.com/Drwho9726/qwen4-16gb-512k-steady) | RTX 4060 Ti 16GB + Ryzen 7 9700X + 32GB DDR5 · PolyStrata v0.2.20-poly.16-rc.3 · dealignai Q4_K_M（去审查）+ Q4 MTP + Q8 engram | 短中代码 99.4–118.8（峰值 120.3）；中文思考 129.2；488K 首答 97.6 / 追问 85.5；prefill 2,017@128K | ⚠ 去审查 Q4_K_M + 定制引擎分支；488K 15/15；峰值 15.45 GiB |
| 110 | [kotowski-app/rpi5-mi50](https://github.com/kotowski-app/rpi5-mi50) | Raspberry Pi 5 8GB + Radeon Instinct MI50 32GB（gfx906）· RustingStrata（Vulkan）· UD-Q4_K_S + Q8 engram | MTP：48.8@0 / 48.0@32K / 46.8@64K / 43.9@128K；无 MTP 32.0→31.3；prefill 346–354@短 | 3-run 均值；MTP 接受率 71.6%；ctx 524,288 |

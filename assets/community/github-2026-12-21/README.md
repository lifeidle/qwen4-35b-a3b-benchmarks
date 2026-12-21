# 社区一手档案 · 2026-12-21（第六轮，记录 115–123）

| 记录 | 来源 | 硬件 / 引擎 / 量化 | 关键数据 | 备注 |
|---|---|---|---|---|
| 115 | [c4pt0r/jade](https://github.com/c4pt0r/jade) | RTX 5090 32GB · jade 自研 C++/CUDA · UD-Q4_K_XL + DFlash2 | reasoning 664 / chat 540 / edits 1,209；无投机 386；预填 24.9K–37.2K | 1M 深度 490–614；同引擎 Muse 257/450 |
| 116 | [spk-c/ninfer-all-rtx4090](https://github.com/spk-c/ninfer-all-rtx4090) | RTX 4090 24GB · NInfer-all · ⚠ Heretic V2 GSQ-RCO IQ3_S + Engram + DFlash2 | 均值 606.0（10K 501 → 200K 618）；对照 stock UD-IQ4_XS 478.6；预填 9,172 | ⚠ 去审查衍生权重；单流 |
| 117 | [Maggus407/Crimson](https://github.com/Maggus407/Crimson) | RX 7900 XTX 24GB · Crimson（Rust + Vulkan） · UD-IQ4_XS | code guide 323.5 @128K / 319.0 @256K；500K 中位 186.3；1M 中位 164.5 | 专家全驻 VRAM；1M 实验性 |
| 118 | [GBMilady/qwen4-hyperopt](https://github.com/GBMilady/qwen4-hyperopt) | A100-SXM4 80GB · llama.cpp 61 补丁 · ⚠ Cyber Q4_K_M + DFlash2 | 0K 峰值 427.31 / 稳态 322.59；8.36M 唯一代码 283.84；33.5M 208.32 共享 / 110.29 无损 | ⚠ 微调权重；5/5 needle；同仓 M3 Pro 82.59 |
| 119 | [sayomiyori/qwen4-35b-a3b-lab](https://github.com/sayomiyori/qwen4-35b-a3b-lab) | 1× RTX 3090 24GB · seppia · UD-IQ4_XS + DFlash2 | short code 691.2；长代码 541.2；132K 246 / 484K 231 / 1M 136；TP3 915.9（峰 953.2） | 预填 7,688 @100K；HumanEval 153/164 |
| 120 | [thefullctx/qwen4-35b-a3b-bare-dgx-spark](https://github.com/thefullctx/qwen4-35b-a3b-bare-dgx-spark) | DGX Spark GB10 · BARE v0.9.1 · RadixArk NVFP4 + DFlash2 | copy/edit 224.5 / JSON 141.4 / code 138.1 / reasoning 103.8 / plain 53.1；预填 3,115 @2K → 2,540 @128K | 100% 无损默认；前缀缓存接受 99.1% |
| 121 | [JLuethe/S16-Qwen4-35B-A3B](https://github.com/JLuethe/S16-Qwen4-35B-A3B) | Snapdragon X2 Elite Extreme 48GB · llama.cpp b13056 ARM64 · UD-IQ4_XS | chat 34.86；重复编辑 60.42（UD-Q4_K_XL）；7K 文档首答 40.99/41.24 s | 四文件代码修复 9/9；Hexagon NPU 预填 + CPU 生成 |
| 122 | [wplyu/1catRT4IBMAC922](https://github.com/wplyu/1catRT4IBMAC922) | IBM AC922（POWER9 + 3×V100 32GB）· 1CatRT TP3+DCP3 · NVFP4 + MTP5 | 单流 521 @512K；聚合 4 流 1,078；预填 10,813 @48K | 双实例 518/520；KV 557,040 token |
| 123 | [wdhash119/aerinfer-ascend](https://github.com/wdhash119/aerinfer-ascend) | 2× Ascend 310P TP2 · aerinfer 自研 C++20 · GGUF UD-Q4_K_XL | C1 32.6（对照 vllm-ascend310p 28.57）；C2 44.48 / C4 92.0 / C8 97.38；TTFT 194.4 ms | 8 slot；HCCL AllReduce；bit-exact 算子校验 |

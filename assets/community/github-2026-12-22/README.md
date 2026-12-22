# 社区一手档案 · 2026-12-22（第七轮，记录 124–130）

| 记录 | 来源 | 硬件 / 引擎 / 量化 | 关键数据 | 备注 |
|---|---|---|---|---|
| 124 | [JakeATX/llamAmpere](https://github.com/JakeATX/llamAmpere) | RTX 3090 24GB · llamAmpere（Ampere 定制内核） · ATX 4.6bpw + DFlash2/MTP | 100K 解码 370.0（1u）/ 413.6（4u）；双卡 4 用户 893.0；预填 6,864 | KLD 0.017 / Top-1 95.6%；4 档 8–24GB 实体卡 |
| 125 | [ursuciprian/qwen4-35b-a3b-rtx-5090](https://github.com/ursuciprian/qwen4-35b-a3b-rtx-5090) | RTX 5090 32GB · TensorFold carbon-v6 · NVFP4 + DFlash2/MTP（FP8 KV） | c=1 峰值 632.3；128K 575.2 Math / 519.1 Code；c=12 聚合 1,343.3；预填 20,408 | 无草稿 193.0；KV 池 5.17–7.56 GiB |
| 126 | [catonooka/nefon](https://github.com/catonooka/nefon) | RTX 3090 Ti / RX 7900 XTX 24GB · nefon · EXL3 4bpw + DFlash2/MTP + KVarN | 单流 291.1（CUDA）/ 265.8（HIP）；8 流 555.2；PHOTON 预填 19,845 @142.6K | 0.31 ms 250K 上下文切换；LoRA 15.62 MiB、0 开销 |
| 127 | [G0ldd1/ruby-gfx906](https://github.com/G0ldd1/ruby-gfx906) | Instinct MI50 32GB · Ruby 2.1.3 · UD-Q4_K_XL（36.2 GB）+ MTP | chat 159 / code 219 / edit 304；plain 127.2、MTP 160.9；预填 1,813 @512 | 7 档量化横评；KLD 0.0164；8 槽聚合 340 |
| 128 | [mxft/lookatmyquant-rdna4](https://github.com/mxft/lookatmyquant-rdna4) | RX 9070 XT 16GB（RDNA4） · LookAtMyQuant RDNA4 fork · 11.8GB 约 3-bit + MTP | greedy MTP 123–137 / 采样 104–113 / plain 81–84；预填 4,974 @100K、3,790 @202K | 较 stock ROCm 预填 9.3×；AIME 95.3% |
| 129 | [rcarmo/qwen4-zhouyi-engine](https://github.com/rcarmo/qwen4-zhouyi-engine) | CIX P1（Zhouyi NPU + Cortex-A720） · Zhouyi Engine · GGUF Q8_0 + MTP1 + N-Gram | 编辑 n-gram+MTP1 13.30–14.03；target-only 10.07–10.18；预填 34.81 @366 | NPU 预填 +22–25%、CPU -16–18%；与 llama.cpp greedy 一致 |
| 130 | [ilukinov/ps5-linux-llm](https://github.com/ilukinov/ps5-linux-llm) | PlayStation 5（Linux + Vulkan，RDNA2） · llama.cpp + n-gram · Swift-Qwen4 / UD-IQ2_XXS | 写作 ~97–100；文件编辑 n-gram 150–200；预填 430–550 | 128K；同机 PS5LM ~30、llama.cpp PS5 Linux 53–68 |

# 社区一手档案 · 2026-12-23（第八轮，记录 131–137）

| 记录 | 来源 | 硬件 / 引擎 / 量化 | 关键数据 | 备注 |
|---|---|---|---|---|
| 131 | [sojufx/Qwen4-35B-A3B-NVFP4-DGX-Spark-Recipe](https://github.com/sojufx/Qwen4-35B-A3B-NVFP4-DGX-Spark-Recipe) | DGX Spark GB10 · TensorFold + lean v3 · RadixArk NVFP4 + DFlash2 | C1 259.1 code / 119.6 prose；C4 684.7 code / 246.8 prose；无损 C1 184.9 | 488 提示评分 315；~3× vLLM+MTP；262K 前缀缓存 |
| 132 | [wezter96/wez-engine](https://github.com/wezter96/wez-engine) | RTX 5090 32GB · PickleEngine · ⚠ NVFP4 Abliterated + DFlash2/MTP | turn1 1,144.6 / turn2 694.7；pp4096+tg256 1,274.4；MTP 765.8；无投机 395.8 | 100% GPU 常驻 MoE 16.88 GiB；⚠ 去审查权重 |
| 133 | [dg1kjd/sglang-sxm2](https://github.com/dg1kjd/sglang-sxm2) | 4× Tesla V100 32GB · SGLang SXM2 · NVFP4 + DFlash2/MTP | 解码 ~177（MTP ~2.9 tok/step）；190K 后续工具回合 0.64–0.82 s 首 token | 1M 上下文；32K 冷首轮 16 s / 190K 110 s |
| 134 | [fischerf/tokenkessel](https://github.com/fischerf/tokenkessel) | RX 7900 XTX 24GB · Tokenkessel（Windows HIP 7） · GGUF MoE 全驻 VRAM | ~150–195 输出；124K 深度仍 ~157 | 21,416 MiB VRAM @128K；约为 llama.cpp 2× |
| 135 | [tcsenpai/polymerase](https://github.com/tcsenpai/polymerase) | Ryzen AI XDNA2 + RTX 40xx 8GB + CPU · Polymerase · Q4 + 21.7 GB mmap Engram | 1K decode 35.4（2.7×）；2K 预填 827（2.8×） | top-1 一致 92–98%；NLL ±0.011 |
| 136 | [afsozer/hexagon-qwen4](https://github.com/afsozer/hexagon-qwen4) | Snapdragon 8 Elite / Honor Magic7 Pro · 裸机 Hexagon v79 HVX · GGUF + MTP | chat decode 11.60（cool）/ 10.06（节流）；2K 预填 58.56；4K/16K needle 100% | 697 KB APK；128K KV 841 MiB |
| 137 | [cantkow/tensorfold-qwen4-ios](https://github.com/cantkow/tensorfold-qwen4-ios) | M5 iPad Pro / iPhone 17 Pro Max · TensorFold Metal 4 NAX · FITQ 2.0 3bpw / EXL3 2.5–2bpw | iPad 文本 21.3 decode / 72.1 prefill；iPhone 文本 13.3 / 44.6（照片 12.0 / 52.2） | 较标量 9.7–12.4× 预填、3.9–4.8× 解码 |

# Qwen4-35B-A3B Benchmarks — Project summary

简体中文 · [English](PROJECT_SUMMARY.en.md) · [AI handoff](HANDOFF.en.md)

> In one line: public measurements, the author's own runs, and community contributions for Qwen4-35B-A3B, organized as a lookup table across quantization tier × hardware × engine, plus an explorer that answers "which one do I pick on 24GB?"

Repo: <https://github.com/lifeidle/qwen4-35b-a3b-benchmarks> · default branch `main` · Apache-2.0

## Why this repo exists

Qwen4-35B-A3B was open-sourced on 2026-12-03: 35B total / 3B active MoE, a 20B n-gram Engram lookup table (PLE), and a 2B MTP head, with native 1M context. Within 48 hours a large number of quantizations and engine ports appeared, but the numbers were scattered across Unsloth docs, ggml-org model cards, Strata / Basalt / TokenSpeed / SGLang PRs and community repos, with incompatible methodologies.

This repo only **organizes, indexes, and builds selection tools**. It does not benchmark and never recalculates across sources. Every number keeps its original conditions (prompt length, KV precision, context, MTP depth, engine version) and a source link; the author's runs are marked ★ and community contributions are attributed individually.

## What is here

| Item | Scope |
| --- | --- |
| Hardware matrix | **56 rows** (38 original + 9 first-hand local runs added 2026-12-08 + ★ + PR #3 RTX 4080 SUPER added 2026-12-09 + 7 Magnitude official self-test rows added 2026-12-09): covering RTX 3060 / 3050 / 3090 / 4090 / 4090D / 5090 / 5060 Ti / 5070 Ti / 5080 / 4070 / 4060 Ti / 2080 Ti / RX 7600 / V100 / MI355X / B200, plus Apple M1/M2/M3/M4/M5, Ryzen AI Max+ PRO 395, R9700, DGX Spark, RTX Spark, ASUS GX10. ⚠️ Rows 40-46 are Magnitude's longitudinal self-test and are never mixed with the other rows |
| Three-layer matrix | Every run tagged on three axes (L1 hardware/VRAM × L2 quantization × L3 engine/technique); offline filter `assets/matrix3d.html` + static overview + `assets/matrix3d/data.json` (single source) |
| Author's own run | ★ RTX 5090 Laptop 24GB, llama.cpp b12973 + UD-IQ4_XS + MTP depth 1 (prefill 3.4-4.0k, decode up to 157.3 tok/s) |
| Community contributions | PR #1 (@2409324124, RTX 3090 128K MTP, 96-request raw CSV), issue #2 (@zefstones, full RTX 4060 Ti 16GB Ada Basalt measurements) and PR #3 (@luckiday, RTX 4080 SUPER 16GB native Windows seppia, three runs + 36 request timings); all three counted as contributors. Both PRs are now **real merges** (contributor's original commit as second parent in main, purple Merged badge); issues cannot be merged, so #2 was thanked and left open |
| Quant tiers | All 21 Unsloth Dynamic v3.1 tiers (size / resident / accuracy / KLD / Top-1); plus ggml-org official tiers, Strata packs, MLX / EXL3 / W4A16 / NVFP4 / MXFP4 |
| Engines | llama.cpp, Unsloth Desktop, Basalt, Strata, FreeToken, TokenSpeed, SGLang, vLLM, MLX / oMLX / Rapid-MLX, inference.rs, seppia, gufo, Infernix, hrx-loom and more |
| Decision explorer | `assets/decision.html`: 58 tiers / 9 publisher panels, two lenses (A task-score retention for verdicts, B Unsloth same-source Top-1 for reference), 24GB line, any-two-tier duel, raw tables |
| Online 4D selector | [Model site Quantization Selection Matrix 4D](https://models.specul.com/benchmark/matrix4d.html): filter 54 tiers by task x model x VRAM tier x quant family/bit width x publisher protocol; cross-protocol results are directional. Linked from README top and GitHub About |
| Top charts | Hero, panorama (size × estimated quality), hardware quick-reference map (6 VRAM tiers × 6 engine families + same-card engine gains); 2x PNG + SVG, zh/en × light/dark (12 PNGs), repo URL and color legend bottom-right. The old `speed-by-hardware*` ranking is kept as an archive and no longer referenced on the homepage |
| Docs | Root has only `README.md` / `README.en.md`; everything else under `assets/`: bilingual BENCHMARKS, project summary, AI handoff, launch scripts, measurement template |

## Key conclusions

1. **For 24GB consumer cards, use `UD-IQ4_XS`**: 20.5 GB resident weights, 95.2% accuracy (BF16 95.3%), 131-138 tok/s with the expert cache on. Do not use the 24.7 GB resident `UD-Q4_K_XL` as the 24GB default - it squeezes KV cache.
2. **4-bit is the quality inflection point**: UD-IQ4_XS is already inside BF16's ±1 point noise band. Higher bit depths mostly improve KLD / Top-1, not headline accuracy.
3. **Engine choice can double speed**: on the same RTX 3090, llama.cpp 109.6 → FreeToken fused 198.0 tok/s. MTP depth 2 is usually the sweet spot; fall back to 1 when experts spill to RAM.
4. **Switching engines on the same hardware matters more**: Strata 0.2.26+ sustains 167.7 tok/s on a 4090D (llama.cpp on the same card: 53-63); 2014 Xeon + RTX 4070 reaches 104 vs llama.cpp's 46.5. **For long prefill / RAG, use llama.cpp instead** - crossover is around 50K tokens.
5. **Author's own run (most trustworthy)**: RTX 5090 Laptop 24GB + 63.4 GiB RAM, prefill 3,391-4,033 tok/s at 2K-30K, code/reasoning decode 133-157 tok/s (peak 157.3), MTP +22.5%, VRAM 20,960 / 24,463 MiB (85.7%).
6. **1M context on a single card is feasible**: seppia (bare C++ engine) + UD-IQ4_XS + seal2 KV fits 1M on a 24 GiB card (4090 23.0 / 3090 22.4 GiB), needle 2/2. ⚠️ Its 854 / 598 tok/s are HumanEval short-prompt + DFlash2 peaks, not regular chat speed.
7. **Server-side numbers**: MI355X TokenSpeed MXFP4 673 tok/s/user, SGLang BF16 EAGLE c1 +41.6%; 2×3090 vLLM FP8 202.8 tok/s + 6,903 prefill; B200 / DGX Spark functionally verified.
8. **Cross-model verdict**: official same-yardstick benchmarks × each publisher's quantization retention - Qwen4's Q4 tier lands at the top of its peer group around 20.5 GB; Flash-Next needs 66 GB+ to reach 90 points, and 27B / Inkling2 Mini start ~22 points lower. This is a **directional estimate**, not a measured absolute score; see the explorer.
9. **seppia on a 16GB card (community PR #3)**: RTX 4080 SUPER 16GB + native Windows seppia v0.6.3 + UD-IQ4_XS + DFlash2, 12 short prompts over three runs, median 100.03 tok/s end-to-end / 127.50 decode, TTFT P50 219.6 ms. ⚠️ Required freeing host memory and a 5,600 MiB host-pinning cap; with normal background processes, both retries failed during load. Inputs were 32–736 tokens — not a long-context or regular-chat throughput claim.
10. **Magnitude's 710 tok/s (⚠️ longitudinal, not cross-engine)**: Magnitude v0.3.20 reports decode 710 / prefill 14,696 tok/s on RTX 5090 32GB + 64GB RAM (3090 277, DGX Spark 162, three Macs 99/96/36); NVFP4 44GB model larger than VRAM with experts streamed from SSD, 64K context + speculative decoding (DFlash2) + default settings, numbers rounded. The "nearly 3x" is v0.3.20 vs its own older version (241→710) — developer self-test, not third-party, no quality metrics. **Do not mix with llama.cpp / Unsloth resident-VRAM data**; not the general speed of Qwen4-35B-A3B on these cards. Verbatim table and Methodology in `assets/community/magnitude-v0320-nvfp4/`.

## File map

- `README.md` / `README.en.md`: homepage. Hero + panorama + hardware map on top; the lookup section starts with a 6-tier route table, then 38 tier-grouped detail rows (⚠ marks special methodologies; the three community rows attribute `@author · PR/issue · run` in the source column so credit is visible at a glance, with a "submit an Issue/PR" note below the table), followed by TL;DR, 24GB tier choice, "find a recipe for your hardware", FAQ, launch examples, changelog.
- `assets/BENCHMARKS.md` / `.en.md`: full data. Top links the three-layer overview; section 0 author's run, section 1 the 56-row matrix (with a "3-layer tags" column), section 2 quantization quality baseline, section 3 by-engine breakdown, section 4 contribution template, section 5 sources.
- `assets/matrix3d.html` + `assets/matrix3d/data.json`: three-layer filter page and its single data source (102 runs x L1/L2/L3 tags); static overview `assets/matrix3d/overview{,-dark}.{svg,png}`.
- `assets/hardware-guide.html`: offline interactive hardware guide with the same 102 runs embedded; filters by tier / engine family / quant family / normal-vs-special / author / derivative, clicking a map cell links to the matching detail rows; same-card engine gains shown separately.
- `assets/decision.html` + `assets/decision/data.json`: decision explorer and its single data source (58 tiers / 9 panels). `meta.providerColors` in `data.json` is the single source of truth for publisher colors.
- `assets/decision/panorama*.{svg,png}`, `hardware-map*.{svg,png}`: top static charts (light/dark, zh/en); `speed-by-hardware*.{svg,png}` is the archived ranking, no longer used on the homepage.
- `assets/author/`: author-run charts (light/dark SVG); `assets/hero-*.{svg,png}`: homepage banner.
- `assets/community/rtx3090-llamacpp-b13023/`, `assets/community/rtx4060ti-16gb-basalt/`, `assets/community/rtx4080super-seppia/`: community raw data, caveats, and provenance notes.
- `assets/community/magnitude-v0320-nvfp4/`: verbatim Magnitude official developer self-test table (README + benchmark.csv, 7 hardware rows), full Methodology and "longitudinal / SSD streaming / not third-party" caveats; ⚠️ not a community submission — entered by the maintainer from the official first-party page.
- `assets/run-24gb.sh` / `.ps1`: one-click UD-IQ4_XS launch scripts; `assets/benchmarks-README.md`: measurement template.
- `assets/PROJECT_SUMMARY*.md` / `HANDOFF*.md`: this file and the AI handoff docs.
- `.workbuddy/tools/`: 11 local generators (decision / panorama / hardware map / interactive guide / speed chart / three-layer matrix / PNG / README rework), **not uploaded to GitHub**; early quality-comparison and explorer scripts were removed with their source data (see the handoff doc).

## Sources

[Unsloth Qwen4 guide](https://unsloth.ai/docs/models/qwen4), [Qwen model card](https://huggingface.co/Qwen/Qwen4-35B-A3B), [ggml-org GGUF](https://huggingface.co/ggml-org/Qwen4-35B-A3B-GGUF), [Strata PR #7774](https://github.com/Niko1221/Strata/pull/7774), [Basalt PR #1263](https://github.com/jesdga95/basalt/pull/1263), [llamaperf](https://llamaperf.com/model/qwen4), [TokenSpeed PR #4173](https://github.com/lightseekorg/tokenspeed/pull/4173), [ISTA-DASLab GSQ-RCO](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF), [author's benchmark repo](https://github.com/lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB), [Magnitude official benchmark](https://magnitude.dev/benchmarks#qwen4) (⚠️ developer self-test, longitudinal + SSD streaming), plus community [PR #1](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/pull/1) / [issue #2](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/issues/2) / [PR #3](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/pull/3). Full per-row links are in BENCHMARKS section 5 and README section 10.

## Status and next steps

- Current state: data, charts, explorer and bilingual docs synced to 2026-12-09 and pushed to the remote; 72 files (70 under assets + 2 root READMEs), minimal root. The hardware rework, homepage chart slimming and contributor attribution are live; tree-SHA byte verification passed 72/72.
- 2026-12-09: hardware lookup redesigned — the old speed ranking became `hardware-map` (6 VRAM tiers x 6 engine families + 6 same-card engine comparisons). seppia peaks / Magnitude SSD streaming / derivative weights are flagged ⚠ and excluded from cell ranges. Both README lookup sections now have a tier route table plus 38 tier-grouped detail rows; the new offline `assets/hardware-guide.html` links map cells to all 56 runs.
- 2026-12-09: community authors attributed in the homepage table — added PR #1 (@2409324124) RTX 3090 row (previously only in the changelog); all three contributions now use an `@author · PR/issue · run` source format; a "submit an Issue/PR" note names the three authors below the table. The `rework_readme_quickref.py` generator is now idempotent (two reruns produce an empty diff), so attribution survives regeneration. Pushed 2 READMEs; tree-SHA verification 72/72.
- Contributors: lifeidle, @2409324124, @zefstones and @luckiday are all registered in the Contributors API and the detail page. PR #1 / #3 are now real merges (merge commits `a3f7a450` / `0d43e326`, each contributor's original commit as second parent, purple Merged badge, zero content change); issue #2 cannot be merged, so it was thanked and left open. List APIs may have a ≤24h cache delay — source of truth is `/contributors` and each commit's `author.login`.
- Still missing: Ollama / LiteRT-LM public speed tables; more 24GB cards (3090/4090 laptop); validation of the community Ada Basalt build on 3090/4090; formal quality benchmarks (PPL / GSM8K / BFCL).
- Caveats: data was collected in the week after 12-04 and engines are moving fast; never mix numbers across sources; peaks (short prompt + block diffusion) are not regular decode. This repo indexes data only - benchmarking happens elsewhere.

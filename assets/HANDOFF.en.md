# AI handoff — qwen4-35b-a3b-benchmarks

[简体中文](HANDOFF.md) · English · [Project summary](PROJECT_SUMMARY.en.md)

For the next AI taking over: goals, current state, file responsibilities, workflow and known traps. After reading this you should not need to ask what this repo is for or where things live. Last updated: 2026-12-09.

## 1. Goal and scope

- Goal: maintain a **quantization × hardware × engine** index of Qwen4-35B-A3B measurements, covering speed and quality, plus an explorer that gives a direct verdict.
- Sources must be public GitHub / Hugging Face repos, official model cards, community reports or the author's own runs. Author runs are marked ★, community contributions are attributed individually.
- **Never recalculate across sources**: numbers with different prompt lengths, KV precision, concurrency, MTP depth or sampling settings cannot be merged into a new number.
- This repo only indexes data; it **does not run benchmarks**. Benchmarking happens in `lifeidle/Qwen4-35B-A3B-5090-Laptop-24GB`.
- Bilingual docs must stay in sync; charts need light and dark variants; top homepage charts must be PNG (WeChat / GitHub static rendering won't run JS, and SVG failed to share).
- The user has explicit homepage preferences: **panorama pinned at top, no pile of old comparison charts, device measurements are the core, all device data merged into the existing speed lookup** (do not open a separate "home devices" section).

## 2. Current repo state

- Name: `lifeidle/qwen4-35b-a3b-benchmarks` (**lowercase**; do not rename again); default branch `main`; public.
- Rename history: `qwen4-35b-a3b-5090-24gb` → `Qwen4-35B-A3B-5090-Laptop-24GB` → current name.
- ⚠️ The old name `Qwen4-35B-A3B-5090-Laptop-24GB` is **now a different repo** (the author's original measurements). Do not confuse the two.
- **Minimal root: only `README.md` and `README.en.md`**; everything else under a single `assets/` (63 remote files, 61 of them under assets). `.workbuddy/` is local-only and **not uploaded**.
- Local workspace: `C:\Users\chenhua\Desktop\qwen4-35b-a3b`.
- Contributors: lifeidle, @2409324124 (PR #1), @zefstones (issue #2) and @luckiday (PR #3) are registered in the API and detail page.

## 3. File responsibilities

| Path | Responsibility |
| --- | --- |
| `README.md` / `README.en.md` | Homepage. Hero / panorama / three-layer overview / speed charts, 34-row hardware lookup sorted by tok/s, TL;DR, 24GB tier choice, "find a recipe for your hardware", FAQ, launch examples, changelog, sources |
| `assets/BENCHMARKS.md` / `.en.md` | Main data. §0 author's run (★), §1 49-row matrix (last column "3-layer tags"), §2 quantization quality baseline, §3 by-engine detail, §4 contribution template, §5 sources |
| `assets/matrix3d.html` | Three-layer filter page (offline). Six tag groups with linked filtering, sortable headers, author/derivative views; data embedded from `matrix3d/data.json` |
| `assets/matrix3d/data.json` | Three-layer matrix **single data source**: 56 runs x L1 (hwTier/platform) / L2 (quantFamily/bits) / L3 (engines/techniques); `derivative=true` marks non-original weights |
| `assets/matrix3d/overview*.{svg,png}` | Static three-layer overview (light/dark), referenced at the top of README |
| `assets/decision.html` | Decision explorer (interactive). Verdict card, dual-lens scatter, 24GB line, any-two-tier duel, raw tables |
| External link | Online [Quantization Selection Matrix 4D](https://models.specul.com/benchmark/matrix4d.html) (model site, 54 estimated tiers) is linked from the README top and GitHub About. It is an external site — this repo does not host its data/code; do not treat it as an offline file to edit |
| `assets/decision/data.json` | Explorer's **single data source**: 58 tiers / 9 panels; `meta.providerColors` is the single source of truth for publisher colors |
| `assets/decision/panorama*.{svg,png}` | Top static panorama (light/dark); color legend and repo URL bottom-right |
| `assets/decision/speed-by-hardware*.{svg,png}` | Speed chart (zh/en × light/dark, 8 files); repo URL bottom-right |
| `assets/author/` | Author-run charts (light/dark SVG); `assets/dark/` only holds the dark qwen4-rtx3090-freetoken image |
| `assets/hero-*.{svg,png}` | Homepage banner |
| `assets/community/rtx3090-llamacpp-b13023/` | PR #1 raw data, 96-request CSV, provenance |
| `assets/community/rtx4060ti-16gb-basalt/` | issue #2 raw data, runs.csv, caveats, provenance |
| `assets/community/rtx4080super-seppia/` | PR #3 raw data, runs.csv, requests.csv (36), short-prompt caveat, provenance |
| `assets/community/magnitude-v0320-nvfp4/` | verbatim Magnitude official self-test table (README + benchmark.csv, 7 hardware), full Methodology + longitudinal/SSD-streaming/not-third-party caveats; ⚠️ entered by maintainer from official page, not a community submission |
| `assets/run-24gb.sh` / `.ps1` | One-click UD-IQ4_XS llama.cpp launchers |
| `assets/benchmarks-README.md` | Measurement template |
| `assets/PROJECT_SUMMARY*.md` / `HANDOFF*.md` | Project summary and this handoff |
| `.workbuddy/tools/*.py` (8 files) | Local generators, **not uploaded**: `gen_decision_html.py`, `gen_panorama_svg.py`, `gen_speed_chart.py`, `svg_to_png.py`, `gen_matrix3d.py`, `gen_matrix3d_html.py`, `gen_matrix3d_overview.py`, `patch_benchmarks_3d.py`. Early quality-comparison / explorer scripts were removed in 2026-12-09 once their source data directories were gone |

## 4. Workflow for adding a row

1. Confirm the source link, extract **raw numbers + conditions** (hardware, VRAM, RAM, driver, engine version, quant, context, KV precision, MTP depth, batch, sampling).
2. Append a row to §1 of `assets/BENCHMARKS.md` / `.en.md`; author runs go in §0 with ★; community contributions also get a directory under `assets/community/<name>/` with raw tables, caveats and attribution.
3. Only if it changes the homepage verdict, update the README lookup and TL;DR; the speed chart must also gain a row (see §6).
4. Update both languages with identical numbers.
5. Push via the API (§7) and verify bytes on readback.

## 5. Light/dark theme and color rules

- Use `<picture>`:
  - `<source media="(prefers-color-scheme: dark)" srcset="assets/...-dark.png">`
  - `<source media="(prefers-color-scheme: light)" srcset="assets/...png">`
  - `<img src="assets/...png" alt="...">`
- **Two-layer colors (since 2026-12-07)**: line color and point outline = model (keeps "color = model" reading); point **fill** = quantizer. This lets Qwen4's Unsloth orange points and GSQ purple points be told apart on the same orange model line.
  - Models: Qwen4 orange `#e8590c`, Flash-Next purple `#7048e8`, 27B blue `#1c7ed6`, Inkling green `#2f9e44`
  - Publishers: Unsloth orange, GSQ-RCO purple `#7048e8`, UD@ISTA light orange, KLX blue, superalesha green, LAMQ teal, QUASAR pink
  - Filled circle / dashed diamond = primary / supplementary panel
- Publisher color map lives in `assets/decision/data.json` → `meta.providerColors`, also written to `quants[].panelColor` and `panels[].color`. **Change colors there first, then regenerate charts.**

## 6. Generator chain (important, one trap)

Local generators live in `.workbuddy/tools/`. Order:

```bash
python .workbuddy/tools/gen_decision_html.py      # data.json → assets/decision.html
python .workbuddy/tools/gen_panorama_svg.py       # data.json → panorama{,-dark}.svg
python .workbuddy/tools/gen_speed_chart.py        # hardcoded rows → speed-by-hardware 4 svgs
python .workbuddy/tools/svg_to_png.py             # 8 SVGs → 2x PNG (Edge headless)
```

The three-layer matrix has its own chain (`gen_matrix3d.py` parses old rows from the BENCHMARKS table + `add()` entries in the script → `data.json`; `patch_benchmarks_3d.py` writes tags/new rows back into BENCHMARKS):

```bash
python .workbuddy/tools/gen_matrix3d.py           # BENCHMARKS.md + add() → assets/matrix3d/data.json
python .workbuddy/tools/gen_matrix3d_html.py      # data.json → assets/matrix3d.html (offline page)
python .workbuddy/tools/gen_matrix3d_overview.py  # data.json → overview{,-dark}.svg
# then render both overview SVGs to 2x PNG via Edge (viewBox 1120x628)
python .workbuddy/tools/patch_benchmarks_3d.py    # idempotent: tag column + N1-N9 rows into BENCHMARKS
```

- **Adding a run to the three-layer matrix**: append an `add(...)` entry in `gen_matrix3d.py` (specify hardware/quantText/engineText/decode etc.; set `derivative=True` for non-original weights), rerun the four scripts. `patch_benchmarks_3d.py` only recognizes ids in its `NEW_ZH` dict — add the new id there first.
- `gen_speed_chart.py` has its data **hardcoded** in a `ROWS` list: add device rows there, not in data.json.
- `svg_to_png.py` uses Edge at `C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe`, `--force-device-scale-factor=2`, screenshot sized to the viewBox.
- ⚠️ **`decision/data.json` is the single authoritative source — there is no upstream generator**: `gen_decision.py`, which derived it from `bench_matrix/data.json`, was removed along with its source directories on 2026-12-09. Edit `data.json` directly to change tiers / colors, then rerun the HTML / panorama / PNG generators above. **Do not try to rebuild the old derivation chain** — all the intermediate directories (quality / bench_matrix / unsloth_compare / fidelity / est_score / single_metric / model_family) are gone, and rebuilding would only overwrite the current 58 tiers.
- ⚠️ `gen_matrix3d.py` must take the source column by **actual column count**: with 11 columns the source is `cells[10]` (column 10 is "3-layer tags"); the old `cells[9]` write put the tag string into `source` with an empty `sourceUrl`. Fixed 2026-12-09; a rerun should have zero field differences against the existing records.
- A new engine needs three edits: the `ENGINES` list in `gen_matrix3d.py`, the `order` + name map in `detect_engine()`, and `detect_techniques()` (for any new technique). Magnitude, for example, added the `Magnitude` engine and `SSD流式` technique on 2026-12-09, otherwise it would fall into "other".
- ⚠️ **Official self-tests / special-methodology data (e.g. Magnitude v0.3.20)**: record verbatim under `assets/community/<name>/` (README + CSV + Methodology + caveats), mark ⚠️ in BENCHMARKS and spell out "longitudinal vs own older version, SSD streaming, not third-party, do not mix"; include in the three-layer matrix (filterable per hardware), but **exclude from `gen_speed_chart.py` ROWS** (special methodology stays out of the regular-chat speed chart) — include in the README lookup table with a chart-note explanation. Always label "nearly 3x" claims as self-test speedup vs an older version, not a cross-engine comparison.
- ⚠️ The HTML output path must be `assets/decision.html` (`gen_decision_html.py`: `path = os.path.join(ROOT, 'assets', 'decision.html')`). It once wrote to root, leaving README pointing at a stale file.
- After each regeneration, check keyword counts: `qwen4-gsq`, `panelColor`, `线色 = 模型`, 58 tiers / 9 panels.

## 7. GitHub operations

- No `gh CLI` in this environment; use the GitHub REST API.
- Token file: `C:\Users\chenhua\.config\gh_api_env\lifeidle.env` (`GH_TOKEN` etc.). **Never print the token.** Parse `key=value` lines in Python and `strip('"')`.
- Push one file:
  ```python
  GET  /repos/{repo}/contents/{path}?ref=main       # get sha (404 means none)
  PUT  /repos/{repo}/contents/{path}
       {'message':..., 'content': base64(bytes), 'sha': sha, 'branch':'main'}
  ```
- **Do not read back large PNGs with the contents API** (`IncompleteRead`): download from `https://raw.githubusercontent.com/lifeidle/qwen4-35b-a3b-benchmarks/main/<path>` and compare bytes / SHA-256. Raw has a CDN cache; add `?cb=<timestamp>` if needed.
- For one commit with many files, use the Git Data API: `git/blobs` → `git/trees` (with `base_tree`) → `git/commits` → `PATCH git/refs/heads/main`.
- Verify: `GET contents/PATH?ref=main` decoded bytes vs local; `GET git/trees/main?recursive=1` for the file count (63 blobs).

## 8. Contributor attribution (learned the hard way)

- **Preferred: a real merge.** For PRs, the best outcome is the contributor's original commit entering main history as the second parent — they get the purple Merged badge, their own commit verbatim in history, and a correct contribution graph. This is the most respectful option. Even when a PR shows `mergeable=dirty` (content already landed another way, slightly different wording), a merge commit can be constructed via Git Data API:
  1. `GET commits/main` for the current tree sha and HEAD sha; `GET pulls/N` for `head.sha`.
  2. `POST /git/commits` with `tree` = current main tree (**zero content change**), `parents` = `[current main HEAD, PR head sha]`, message `Merge pull request #N from <owner>/<branch>`.
  3. `PATCH /git/refs/heads/main` to the new commit. GitHub detects the merge commit containing the PR head on base and auto-marks `merged=true` within ~3s.
  4. **Verified**: PR #3 → `0d43e326` (second parent luckiday `c9f8cc39`), PR #1 → `a3f7a450` (second parent 2409324124 `dbed945f`), tree identical before/after (`4d509031`).
- **Do not click the merge button on a stale base**: it would revert later structure (three-layer tag column, N rows). Constructing the merge commit above does not touch the tree, avoiding this.
- **An Issue cannot be merged** (no branch, no diff). A graceful close = comment "content incorporated + commit + thanks + why issues can't merge", keep it open for follow-ups. @zefstones' issue #2 was handled this way.
- **Fallback (when merge isn't possible)**: create a commit via Git Data API with a real file change, `author`/`committer` set to their noreply email, or add `Co-authored-by:` in the message. GitHub counts contributors **by commit author email, not by whether the source was a PR or an Issue**; PRs/Issues alone do not count.
- GitHub indexing is delayed: `/contributors` and `commits?author=` are separate caches and may show stale values right after a real merge (up to ~24h). **Source of truth is `GET commits/{sha}` → `author.login` plus eventual `/contributors` consistency — do not keep adding commits because a list API hasn't refreshed.** Verified 2026-12-09: after the two real merges, Contributors API showed all four (lifeidle/2409324124/zefstones/luckiday) immediately.

## 9. Known tool limits (avoid these traps)

- `mkdir` in Bash is sometimes blocked by the sandbox; the `Write` tool can usually create directories and files directly.
- Bash / PowerShell cannot invoke `cmd.exe`; PowerShell `Add-Type` is blocked.
- The pip mirror has no `pillow` / `ninja`; use `ffmpeg` or the existing `svg_to_png.py` for image inversion.
- `WebFetch` to Hugging Face once returned 502; use WebSearch with multiple sources, or PowerShell `Invoke-WebRequest` / `curl`.
- `git clone` from GitHub once failed with SSL EOF; use `codeload.github.com/.../tar.gz/refs/heads/main` + `tar -xzf` instead.
- A local `D:\llama.cpp-master\build-nmake` (CUDA 13.3 + MSVC) exists but **was never completed**; do not assume `llama-server.exe` works.

## 10. Local paths

- Workspace: `C:\Users\chenhua\Desktop\qwen4-35b-a3b`
- Model weights: `D:\models\Qwen4-35B-A3B-GGUF\UD-IQ4_XS\` (two shards + optional mmproj)
- llama.cpp source: `D:\llama.cpp-master` (build incomplete)
- GPU: RTX 5090 Laptop 24GB, driver 617.42, CUDA 13.3, 63.4 GiB RAM, Windows 11

## 11. Do not

- Rename the repo again; move content out of `assets/` back to root; upload `.workbuddy/`.
- Merge the README lookup and the BENCHMARKS matrix into one big table; homepage gets the lookup, BENCHMARKS gets the full data.
- Present the author's runs as public data; always mark ★.
- Fabricate speed numbers without a public link; present peaks (short prompt + block diffusion) as regular decode.
- Leave white-background images in dark mode; use SVG for top homepage charts (use PNG).
- Look for / rebuild `gen_decision.py` or any `bench_matrix` derivation script (removed; see §6); edit `decision/data.json` directly instead.
- Rank derivative weights (uncensored / Heretic / custom mixed-precision quants) together with official original weights; in the three-layer matrix set `derivative=true` and mark ⚠️ separately.
- Subtract numbers across layers in the three-layer matrix (changing quant/engine/technique are separate dimensions), or treat second-hand transcriptions (video / aggregators) as author's first-hand runs.

## 12. Possible next work

- Add public size / speed tables for Ollama / LiteRT-LM.
- Append more 24GB configs (MTP depth 2/3, vision, 64K+) from the author's benchmark repo to BENCHMARKS §0.
- Add formal quality baselines (PPL / GSM8K / BFCL); quality data today is mainly Unsloth's 21 tiers and ISTA GSQ-RCO's 4 tiers.
- Validate the community Ada Basalt build on 3090 / 4090 (issue #2 only measured one 4060 Ti 16GB).
- (Closed) Restore the `bench_matrix` data chain: related scripts were removed on 2026-12-09; keep maintaining `decision/data.json` directly.
- Track Strata 0.2.27+, seppia and oMLX versions - their numbers go stale quickly.

## 13. Recent update log

- 2026-12-06: Directory slimmed to "root with only two READMEs + a single `assets/`"; `.workbuddy/` no longer uploaded; repo renamed lowercase; top charts switched to 2x PNG with repo URL bottom-right; panorama pinned to top, old charts removed from homepage; all real device data merged into the existing speed lookup and one speed chart (sorted by tok/s), Qwen3-30B proxy data and `unified-speed*` deleted.
- 2026-12-06: Decision explorer launched (54 tiers before the 58-tier update), dual lens A/B; merged PR #1 (@2409324124, matrix 31→35).
- 2026-12-07: Added the ISTA-DASLab GSQ-RCO panel (54→58 tiers / 8→9 panels); two-layer colors to distinguish publishers; merged issue #2 (@zefstones, matrix 35→38); corrected the stale "Basalt Blackwell-only" claim (upstream sm_120, community Ada build exists but 3090/4090 unvalidated); added real-change authored commits and Provenance for both contributors, and rewrote the bilingual project summary / handoff docs.
- 2026-12-08: Added the **three-layer measurement matrix** (48 runs, L1 hardware/VRAM × L2 quant × L3 engine/technique): offline filter `matrix3d.html` + static overview + `matrix3d/data.json` single source; BENCHMARKS matrix gained a "3-layer tags" column in both languages; 9 first-hand runs added (N1-N9), derivative weights marked ⚠️ separately.
- 2026-12-08: Added the online [Quantization Selection Matrix 4D](https://models.specul.com/benchmark/matrix4d.html) entry to the README top and GitHub About; it is an external site — this repo hosts none of its data/code.
- 2026-12-09: Merged community [PR #3](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks/pull/3) (@luckiday): RTX 4080 SUPER 16GB + native Windows seppia v0.6.3 + DFlash2; 12 short requests over three runs, median 100.03 tok/s end-to-end / 127.50 decode, TTFT P50 219.6 ms, 36 request timings in `assets/community/rtx4080super-seppia/`. Matrix 48→49, lookup + speed chart + three-layer overview synced.
- 2026-12-09: Converted both PR #1 and #3 into **real merges** (most respectful to contributors): built merge commits via Git Data API with each contributor's original commit as second parent — PR #3 `0d43e326` (second parent luckiday `c9f8cc39`), PR #1 `a3f7a450` (second parent 2409324124 `dbed945f`); tree stayed `4d509031` before/after, zero content change. Both PRs now show the purple Merged badge; the earlier authored commit `183a8f33` etc. are superseded. Issue #2 (@zefstones) cannot be merged — left a thank-you comment and kept it open. Contributors API showed all four immediately.
- 2026-12-09: Fixed a column-offset bug in `gen_matrix3d.py` — after BENCHMARKS gained the "3-layer tags" column (11 columns), the script still read `cells[1:10]` and wrote the tag string into `source` with an empty `sourceUrl`; it now takes `cells[10]` as the source when 11 columns are present. After the fix, a rerun matched all 48 existing remote records with zero field differences.
- 2026-12-09: Local directory cleanup — `.workbuddy/tools/` slimmed from 32 to 8 active generators; 23 dead / process-only scripts removed (early quality / bench_matrix / unsloth_compare / fidelity / est_score / single_metric / model_family derivation chain, check_*.js / mockrun_*.js explorer snapshots, one-off README rewriters). Their source data directories were already gone, so they could no longer run. Removed 4 empty `.gitkeep` files. Documented that `decision/data.json` is the sole authoritative source with no upstream generator; a backup sits in the OS temp dir, not in the repo.
- 2026-12-09: Added **Magnitude v0.3.20 official developer self-test** (Tom Greenwald's 12-08 X post / first-party `magnitude.dev/benchmarks` verified): RTX 5090 decode **710** / 3090 277 / DGX Spark 162 / three Macs 99/96/36 tok/s, NVFP4 44GB SSD streaming + 64K + speculative decoding (DFlash2), rounded numbers, M2 Pro on older v0.3.16. ⚠️ "nearly 3x" is speedup vs its own older version (241→710), not cross-engine, not third-party, no quality metrics — **do not mix with resident-VRAM rows**. Verbatim table in `assets/community/magnitude-v0320-nvfp4/` (README + benchmark.csv + Methodology); BENCHMARKS zh/en rows 40-46, three-layer matrix 49→56 (added `Magnitude` engine + `SSD流式` technique), README lookup rows for 5090/3090, **excluded from the speed chart per the special-methodology rule**; the three-place generator edits for a new engine/technique and the official-self-test ingestion rule are documented here.

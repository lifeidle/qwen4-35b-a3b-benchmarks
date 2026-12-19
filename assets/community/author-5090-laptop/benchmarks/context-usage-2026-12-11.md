# Context usage snapshot — 2026-12-11

Scope: local RTX 5090 Laptop Basalt node only. The remote node was unavailable during report generation, so no remote distribution is included.

- Service started: `2026-12-10T08:12:01+00:00`
- Uptime at snapshot: `15.5 h`
- Request lines: `708`
- Completed requests: `697`
- Total input tokens: `91,890,868`
- Newly read input tokens after prefix cache: `13,723,674`
- Prefix cache hit rate: `85.07%`
- Total generated tokens: `875,657`

## Input context distribution

| Percentile | Tokens |
|---|---:|
| p10 | 45,187.8 |
| p25 | 79,992.0 |
| p50 | 137,757.5 |
| p75 | 179,212.0 |
| p90 | 201,271.9 |
| p95 | 209,545.1 |
| p99 | 231,285.1 |
| min | 29.0 |
| max | 237,904.0 |
| mean | 129,789.4 |

| Range | Requests | Share |
|---|---:|---:|
| 0–128 | 27 | 3.8% |
| 128–512 | 0 | 0.0% |
| 512–2,048 | 4 | 0.6% |
| 2,048–8,192 | 0 | 0.0% |
| 8,192–32,768 | 12 | 1.7% |
| 32,768–65,536 | 87 | 12.3% |
| 65,536–131,072 | 196 | 27.7% |
| 131,072–262,144 | 382 | 54.0% |
| 262,144–524,288 | 0 | 0.0% |
| ≥524,288 | 0 | 0.0% |

## Output distribution

| Percentile | Tokens |
|---|---:|
| p10 | 109.6 |
| p25 | 218.0 |
| p50 | 612.0 |
| p75 | 1,090.0 |
| p90 | 3,198.4 |
| p95 | 5,138.4 |
| p99 | 12,048.0 |
| min | 2.0 |
| max | 29,867.0 |
| mean | 1,256.3 |

| Range | Requests | Share |
|---|---:|---:|
| 0–128 | 83 | 11.9% |
| 128–512 | 240 | 34.4% |
| 512–2,048 | 279 | 40.0% |
| 2,048–8,192 | 82 | 11.8% |
| 8,192–32,768 | 13 | 1.9% |
| 32,768–65,536 | 0 | 0.0% |
| 65,536–131,072 | 0 | 0.0% |
| 131,072–262,144 | 0 | 0.0% |
| 262,144–524,288 | 0 | 0.0% |
| ≥524,288 | 0 | 0.0% |

## Notes

- Output token counts include thinking tokens.
- The request-lines log has no per-request wall-clock timestamp, so hourly trend is not included.
- The remote node must be online to add its distribution.

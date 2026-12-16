# Microscope Autopilot

A routed agent stack that writes, tests and flies microscope skills on digital twins, and records which model did which step and what it cost.

- **Workshop:** a skill foundry where many cheap model calls write and repair small
  LLM-free control programs ("skills"); every candidate is statically checked
  (allowed imports only, no file/network/process access, blocked scorer methods)
  and then scored in a sandboxed subprocess on a digital twin.
- **Flight:** the winning skill runs alone against the instrument, behind a
  data-driven safety gate, with **no model in the loop** — fast, repeatable, and
  allowed by challenge rules that forbid model calls at run time.
- **Flight recorder:** every model call and instrument command is one row in an
  append-only JSONL ledger: requested model, **served model**, tokens, latency, cost,
  gate verdict. A single-file replay viewer reads it.

Model calls go through Fireworks Nexus Auto (model id `auto`); the ledger keeps the
model that actually served each call, so the "which model did which step" question is
answered with data, not assumptions.

## Results (all measured, commands and seeds in `docs/RESULTS.md`)

| What | Number |
| --- | --- |
| TEM-view challenge 2, `tem-focus-stig`, seeds 1-10 | foundry submission **94.6** mean (6.9 acquisitions/episode) vs kit baseline 93.6 (9.0 acquisitions) |
| TEM-view challenge 2, `corrector-ronch`, seeds 1-10 and 11-20 | **100** on every seed (41.4 / 51.0 acquisitions); same file, leaderboard **97.3 / 97.2**; held-out training-range seeds 1301-1350: 99.98 |
| TEM-view challenge 5 (sample/instrument/beam), leave-one-out on 30 dev series | macro-F1 **93.5** with thresholds re-fitted per fold (100.0 in-sample), vs 50.2 public-baseline reference |
| Routed-vs-pinned, same task and seeds (WP07) | `auto`: best mean 94.5, 8 model calls, USD 0.1848; pinned rows **not measured** — this plan 403s pinned models |
| Foundry run that produced the TEM winner | 15 model calls, USD 0.3861, served mix deepseek x9 / glm x5 / kimi x1 |

## Run

```
python -m venv .venv
.venv\Scripts\python.exe -m pip install -e ".[dev,llm,science]"
.venv\Scripts\python.exe -m pytest -q
.venv\Scripts\python.exe -m autopilot demo --seed 1
```

(On macOS or Linux use `.venv/bin/python`.)

- `viewer/index.html`: open in a browser, drop `viewer/sample.jsonl` in — timeline by
  step kind, per-model table, flight scores, blocked commands. No network requests.
- Challenge submissions: `submissions/tem_align.py` (challenge 2),
  `submissions/sib_predictions.csv` + `submissions/sib_rules.md` (challenge 5).
- Set `FIREWORKS_API_KEY` in `.env` (never committed) for live model calls; everything
  else runs offline.

## Layout

```
AGENTS.md            operating rules for the coding agent
PROGRESS.md          status, blockers, summary
DECISIONS.md         every unattended choice, with why
config/roles.toml    roles and the model each one uses
config/prices.toml   sourced price table (USD per 1M tokens)
docs/                architecture, build plan, boards, model roster, results, submissions
src/autopilot/       ledger, router, safety gate, flight controller, instruments, foundry, evals
submissions/         challenge submissions and their explanations
viewer/              single-file replay viewer + sample ledger
tests/               offline tests + twin tests, skipped without vendor/
```

## Limits

Simulated instruments only; research and training use. The mock microscope is a toy
for tests, not physics. Mock numbers are never reported as instrument results. A
challenge-5 score on simulator data is not proof a method works on real data. No
score on the hidden test splits is claimed — only what was measured here, with the
command next to it.

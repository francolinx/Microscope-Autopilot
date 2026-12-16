# Results

Every number here comes from a command that was run, with the command and seeds next to it.
Anything not measured says "not measured".

## Mock demo flight (offline toy scope — NOT physics; never report these as TEM results)

Command (WP00, 2026-12-16): `.venv\Scripts\python.exe -m autopilot demo --seed 1`

| Seed | score_before (true error) | score_after | acquisitions |
| --- | --- | --- | --- |
| 1 | 32.36 | 5.69 | 45 |

Ledger: `runs/mock-seed1.jsonl`.

## Challenge 2 baseline (WP02)

Command (repo root, 2026-12-16):

```
.venv\Scripts\python.exe vendor\TEM-view-hackathon-2026\challenges\02-auto-alignment\evaluate.py vendor\TEM-view-hackathon-2026\challenges\02-auto-alignment\baseline_submission.py --seeds 1-3 --out runs\tem-baseline-seeds1-3.json
```

| Task | Seeds | Mean score | Success | Acquisitions used (per seed) | Seconds (per seed) |
| --- | --- | --- | --- | --- | --- |
| tem-focus-stig | 1-3 | 93.7 | 1.00 | 8, 10, 10 | 3.1, 5.1, 4.4 |
| corrector-ronch | 1-3 | 0 | 0.00 | 0, 0, 0 (baseline returns immediately) | 0.3, 0.2, 0.2 |
| leaderboard (mean of both tasks) | 1-3 | 46.9 | | | |

Raw episodes: `runs/tem-baseline-seeds1-3.json`.

## Challenge 2: tem-focus-stig, foundry winner (WP04)

**Foundry run** (board `tem-focus-stig`, seeds 1-10, 3 strategies, 2 candidates per
strategy, 2 repair rounds):

```
.venv\Scripts\python.exe scripts\run_foundry.py --board tem-focus-stig --seeds 1-10 --strategies 3 --candidates 2 --rounds 2 --out-root runs/foundry --ledger runs/foundry/ledger-wp04-tem-v2.jsonl
```

- 14 candidates: 13 scored, 1 rejected before running (empty model response).
- Winner: `r0-5b64e8`, strategy `vectorial-joint-fit`, **mean 94.6** over seeds 1-10
  with **mean 6.9 acquisitions** (foundry scoring). Leaderboard:
  `runs/foundry/tem-focus-stig-20261216-075540-f07a18/leaderboard.json`.
- Model calls in the run: 15 (1 judgement planner + 14 labour writer/fixer), all
  through `Router`; served mix: `deepseek-v4p1-flash-1214-ultrafast` 9 calls,
  `glm-5p3` 5 calls, `kimi-k3p1-pro-ultrafast` 1 call. Prompt tokens 29,500,
  completion tokens 134,804, cost USD 0.3861 (prices from `config/prices.toml`).
  Ledger: `runs/foundry/ledger-wp04-tem-v2.jsonl`.
- An earlier run (`runs/foundry/ledger-wp04-tem.jsonl`) scored only 80.1 because 6 of
  8 writer responses hit the 4096-token cap and returned no code; fixed in the same
  package (cap 16384, `reasoning_effort=low`, truncated-fence extraction, baseline
  included as a reference in the writer prompt).

**Promoted submission** `submissions/tem_align.py` (same code as the winner):

```
.venv\Scripts\python.exe vendor\TEM-view-hackathon-2026\challenges\02-auto-alignment\evaluate.py submissions\tem_align.py --seeds 1-10
```

| Submission | Seeds | Mean score | Per-seed scores | Mean acquisitions | Per-seed acquisitions |
| --- | --- | --- | --- | --- | --- |
| `submissions/tem_align.py` (tem-focus-stig) | 1-10 | 94.6 | 93, 95, 95, 94, 95, 98, 93, 94, 94, 95 | 6.9 | 7, 8, 8, 6, 8, 8, 6, 6, 6, 6 |
| kit `baseline_submission.py` (tem-focus-stig) | 1-10 | 93.6 | 93, 94, 94, 94, 94, 93, 93, 93, 94, 94 | 9.0 | 8, 10, 10, 8, 10, 12, 8, 8, 8, 8 |

`submissions/tem_align.py` on `corrector-ronch` seeds 1-10: mean 0 (not handled yet;
WP05). Raw episodes: `runs/evaluate-tem_align-20261216-080821.json`,
`runs/tem-baseline-seeds1-10.json` (baseline: `runs/tem-baseline-seeds1-10.json`).
Explanation: `submissions/tem_align.md`.

## Challenge 5: sample, instrument or beam? (WP06)

Command (repo root, 2026-12-16):

```
.venv\Scripts\python.exe scripts\sib_cv.py vendor\TEM-view-hackathon-2026\challenges\05-sample-instrument-beam\data submissions\sib_predictions.csv
```

| Evaluation | Macro-F1 (x100) | Contested (gr + bio) |
| --- | --- | --- |
| Leave-one-out, fixed physics thresholds (thresholds designed on all 30 dev cases: in-sample upper bound) | 100.0 | 100.0 |
| Leave-one-out, thresholds re-fitted on the other 29 cases each fold (honest estimate) | 93.5 | 85.7 |

Trained/tuned on the 30 labelled dev series only. Hidden test score: not measured
(organizers hold the labels). Predictions for all 90 cases: `submissions/sib_predictions.csv`.
Rules in plain language: `submissions/sib_rules.md`.

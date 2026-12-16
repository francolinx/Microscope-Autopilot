# Results

Every number here comes from a command that was run, with the command and seeds next to it.
Anything not measured says "not measured".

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

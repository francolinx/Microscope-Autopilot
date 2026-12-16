# Progress

## Summary for Franco

_The agent writes this last: what works, measured results, what is blocked, what to do first._

## Work packages

| WP | Status | Commit | Notes |
| --- | --- | --- | --- |
| Scaffold | done | handoff | 15 offline tests pass; mock demo flies; router not yet run against the live API; TEM adapter untested |
| WP00 | done | WP00: venv + full extras installed | python 3.14.4, node v26.8.1, git 2.55.0; 15 tests pass in 7.4s; demo seed 1: score 32.36 -> 5.69 in 45 acquisitions |
| WP01 | done | WP01: Nexus smoke test + live roster | smoke: auto -> deepseek-v4p1-flash-1214-ultrafast, 37/13 tok, 3313 ms, ledger runs/smoke-nexus.jsonl; 62 model ids recorded; reasoning_effort works; image input on auto works; config/prices.toml from docs.fireworks.ai/serverless/pricing; config.py loads .env |
| WP02 | done | WP02: TEM twin running, adapter verified | vendor/TEM-view @ 54f8bba (kit patch applied); baseline seeds 1-3: tem-focus-stig 93.7, corrector-ronch 0, leaderboard 46.9 (docs/RESULTS.md); tem.py adapter fixed + corrector knobs; 4 twin tests pass (20 total) |
| WP03 | done | WP03: skill foundry (prompts, static check, subprocess runner, tournament) | offline test drives full mock tournament with fake client: good wins (score >80), crash repaired, rule-breaker rejected pre-run; all calls via Router with board+label |
| WP04 | done | WP04: TEM focus+stig foundry winner promoted | foundry seeds 1-10: winner vectorial-joint-fit mean 94.6, 6.9 acq (14 candidates, 15 model calls, $0.386); evaluate.py --seeds 1-10: 94.6 vs baseline 93.6, 6.9 vs 9.0 acq; submissions/tem_align.py + tem_align.md (reviewer) |
| WP05 | todo | | |
| WP06 | done | WP06: challenge 5 explainable rules + predictions | 30 dev cases LOO: fixed thresholds 100.0 macro-F1 (in-sample), refit-per-fold 93.5 (contested 85.7); 8/90 near-threshold cases listed as "not sure" in submissions/sib_rules.md; predictions in submissions/sib_predictions.csv |
| WP07 | todo | | |
| WP08 | done | WP08: replay viewer + ui_builder bake-off | 15 auto trials (pinned ids 403 on this plan): 6 valid HTML, all pass 10/10 static + node --check; winner auto-t7 kept as viewer/index.html; viewer/sample.jsonl from real run; browser check pending Franco (two Chromes connected, needs his choice) |
| WP12 | todo | | |
| WP09 | todo | | |
| WP10 | todo | | |

## Blockers

_None yet._

## Needs Franco

- Open `viewer/index.html` in a browser, drop in `viewer/sample.jsonl`, confirm zero
  console errors at 1280 px and 390 px (two Chrome browsers are connected; the
  extension needs you to pick one, which I cannot do unattended).
- The account's Nexus plan rejects pinned Fireworks open models (403: only
  `auto`/`nexus` and Claude/GPT models). WP07's pinned-small/pinned-large conditions
  were therefore not measured. Options: upgrade the plan, or provide reachable
  Claude/GPT model ids, and the WP07 table can be completed.
- Everything in `docs/SUBMISSION.md` "Only Franco can do these" (keys, screenshots,
  videos, registrations).

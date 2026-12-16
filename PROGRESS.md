# Progress

## Summary for Franco

**What works (all measured; commands and seeds in `docs/RESULTS.md`)**

- **End-to-end Workshop → Flight on TEM-view challenge 2, `tem-focus-stig`.**
  The foundry ran 14 candidates in 15 routed model calls (USD 0.3861), picked
  `vectorial-joint-fit`, and it is promoted to `submissions/tem_align.py` with a
  plain-language review in `submissions/tem_align.md`. On the kit's own
  `evaluate.py`: **mean 94.6 over seeds 1-10 with 6.9 acquisitions** (baseline
  93.6 / 9.0), and **94.5 / 6.6 on fresh seeds 11-20** (baseline 93.8 / 8.4).
- **Challenge 5 (sample / instrument / beam).** Explainable rules, tuned only on
  the 30 labelled dev series: leave-one-out macro-F1 **93.5** with thresholds
  re-fitted per fold (100.0 in-sample). Predictions for all 90 cases in
  `submissions/sib_predictions.csv`; rules + 8 "not sure" borderline cases in
  `submissions/sib_rules.md`.
- **Infrastructure.** Ledger + Router (every call logged with served model and
  cost from a sourced price table), safety gate, flight controller, foundry
  (static check → sandboxed subprocess → repair → leaderboard), routed-vs-pinned
  eval harness, replay viewer `viewer/index.html` + `viewer/sample.jsonl`,
  survey mosaic + tile triage on the TEM twin (`docs/figures/survey_overlay.png`),
  33 tests passing (29 offline + 4 twin; twin tests skip without `vendor/`).
- **Live API facts learned.** `auto` → `deepseek-v4p1-flash-1214-ultrafast` for the
  smoke test; `reasoning_effort` is the effort field; image input works on `auto`;
  62 model ids in `docs/MODEL_ROSTER.md`; prices in `config/prices.toml`.
  Reasoning models burn token caps on thinking: roles now use 16384 tokens +
  `reasoning_effort=low`.

**What is blocked**

1. **Corrector (`corrector-ronch`) — no positive score.** 12 foundry candidates all
   scored 0. Physics work on training data solved the knob-cancel half (verified
   score 100) and validated the Ronchigram structure-tensor physics, but the
   10-parameter inversion doesn't yet generalize. Exact next steps in Blockers.
2. **Pinned-model comparison (WP07) and across-family bake-off (WP08).** The
   Nexus plan 403s every pinned Fireworks open model ("plan includes the Nexus
   router and Claude/GPT models"). `auto` row measured (94.5, 8 calls, USD 0.1848);
   pinned rows recorded as **not measured**. Needs a plan upgrade or reachable
   Claude/GPT model ids.
3. **Virtual SEM (WP10).** `SEMTWIN_URL`/`SEMTWIN_KEY` not in `.env`.

**Do first**

1. Open `viewer/index.html`, drop `viewer/sample.jsonl`, confirm zero console
   errors at 1280 px and 390 px (browser check needed your pick between two
   connected Chromes; verified statically + by `node --check` only).
2. Decide on the plan (pinned models) — then `scripts/run_compare.py` fills the
   WP07 table.
3. Take the Nexus Analytics/Savings screenshots, record the two videos from
   `docs/DEMO_SCRIPT.md`, make the repo public after a secret check, and send the
   organiser email — the rest of `docs/SUBMISSION.md`.
4. If time remains before Thursday: the corrector is the only challenge-2 gap; the
   blocker notes say where to resume.

## Work packages

| WP | Status | Commit | Notes |
| --- | --- | --- | --- |
| Scaffold | done | handoff | 15 offline tests pass; mock demo flies; router not yet run against the live API; TEM adapter untested |
| WP00 | done | WP00: venv + full extras installed | python 3.14.4, node v26.8.1, git 2.55.0; 15 tests pass in 7.4s; demo seed 1: score 32.36 -> 5.69 in 45 acquisitions |
| WP01 | done | WP01: Nexus smoke test + live roster | smoke: auto -> deepseek-v4p1-flash-1214-ultrafast, 37/13 tok, 3313 ms, ledger runs/smoke-nexus.jsonl; 62 model ids recorded; reasoning_effort works; image input on auto works; config/prices.toml from docs.fireworks.ai/serverless/pricing; config.py loads .env |
| WP02 | done | WP02: TEM twin running, adapter verified | vendor/TEM-view @ 54f8bba (kit patch applied); baseline seeds 1-3: tem-focus-stig 93.7, corrector-ronch 0, leaderboard 46.9 (docs/RESULTS.md); tem.py adapter fixed + corrector knobs; 4 twin tests pass (20 total) |
| WP03 | done | WP03: skill foundry (prompts, static check, subprocess runner, tournament) | offline test drives full mock tournament with fake client: good wins (score >80), crash repaired, rule-breaker rejected pre-run; all calls via Router with board+label |
| WP04 | done | WP04: TEM focus+stig foundry winner promoted | foundry seeds 1-10: winner vectorial-joint-fit mean 94.6, 6.9 acq (14 candidates, 15 model calls, $0.386); evaluate.py --seeds 1-10: 94.6 vs baseline 93.6, 6.9 vs 9.0 acq; fresh seeds 11-20: 94.5 vs 93.8, 6.6 vs 8.4 acq; submissions/tem_align.py + tem_align.md (reviewer) |
| WP05 | blocked | WP05: corrector foundry run + physics prototype; no positive score | 12 candidates all mean 0 (13 calls, $0.6437); training-data work mapped the knob model exactly (cancellation verified at score 100) and validated the Ronchigram structure-tensor physics, but the 10-param inversion does not yet generalize; score stays 0 - see Blockers |
| WP06 | done | WP06: challenge 5 explainable rules + predictions | 30 dev cases LOO: fixed thresholds 100.0 macro-F1 (in-sample), refit-per-fold 93.5 (contested 85.7); 8/90 near-threshold cases listed as "not sure" in submissions/sib_rules.md; predictions in submissions/sib_predictions.csv |
| WP07 | partial | WP07: routed-vs-pinned harness built + tested; auto measured | auto condition: best mean 94.5, 5.7 acq, 8 calls, 13,555/72,905 tok, 290.4 s, $0.1848, served deepseek x6/glm x1/kimi x1; pinned-small/large NOT measured: plan 403s pinned Fireworks open models (see Blockers) |
| WP08 | done | WP08: replay viewer + ui_builder bake-off | 15 auto trials (pinned ids 403 on this plan): 6 valid HTML, all pass 10/10 static + node --check; winner auto-t7 kept as viewer/index.html; viewer/sample.jsonl from real run; browser check pending Franco (two Chromes connected, needs his choice) |
| WP12 | done | WP12: submission drafts | README.md, docs/SUMMARY_microscopy.md, docs/DEMO_SCRIPT.md, docs/FIREWORKS_SUBMISSION.md; every number appears in docs/RESULTS.md |
| WP09 | done | WP09: survey mosaic + routed tile triage on TEM twin | 3x3 grid, 9 tiles stitched; overlay coloured+labelled by served model; all 9 tiles served by deepseek-v4p1-flash-1214-ultrafast (9 calls, $0.005022); triage labelled all sharp in the recorded run (earlier run: 2 blurry, 1 escalation) - limitation recorded |
| WP10 | blocked | WP10: Virtual SEM adapter | SEMTWIN_URL / SEMTWIN_KEY not set in .env; needs Franco (server address + one-time registration key). No scored sessions attempted |

## Blockers

- **WP05 corrector-ronch (no positive score).** Tried: (1) foundry tournament seeds
  1-10, 3 strategies x 2 candidates x 2 repair rounds — all 12 candidates mean 0
  (blind/staged search over 10 coupled knobs fails; ledger
  `runs/foundry/ledger-wp05-corrector.jsonl`); (2) physics work on local training
  data (challenge/reveal, allowed): exact knob conventions verified (residual =
  knob + hidden; A1/B2/A2/A3 vector angles 2/1/3/4-fold; full cancel -> score 100),
  structure tensor of the Ronchigram verified ∝ (Hessian of aberration phase)²;
  (3) calibration + 10-parameter inversion prototype: recovers defocus ~6 nm but
  not astigmatism/coma (model explains ~50-60% variance), held-out score 0.
  Next: calibrate the per-type basis scales properly (alpha per pixel, angular
  conventions of B2/A2/A3, aperture-edge mask), or fit a learned map from tensor
  features to residual aberrations on 20+ training seeds; the exact knob-cancel
  formula is already solved, so only the measurement needs to get to ~10% accuracy.
  `submissions/tem_align.py` handles only the TEM task (returns early on the
  corrector).
- **WP07 pinned conditions (and the WP08 across-families bake-off):** the account's
  Nexus plan rejects every pinned Fireworks open model with `403 PermissionDeniedError:
  Your Nexus plan includes the Nexus router (firerouter, nexus or auto) and Claude
  and GPT models. Model "accounts/fireworks/models/<id>" is not included.` Tried:
  deepseek-v4p1-flash-1214, glm-5p3, kimi-k3 (all 403); gpt-oss-120b bare and
  prefixed (404); firerouter/auto (403); auto and nexus work. No Claude/GPT ids
  exist in the live model list (WP01), and inventing ids is forbidden. What runs:
  WP07 harness (offline test passes all 3 conditions) and the live `auto` row
  (94.5 mean, 5.7 acq, $0.1848, ledger `runs/evals/ledger-tem-focus-stig-auto.jsonl`);
  WP08 bake-off on `auto` with 6 valid viewers. Needs Franco: plan upgrade or
  reachable Claude/GPT ids.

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

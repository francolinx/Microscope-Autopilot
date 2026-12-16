# Decisions

One line per choice made without asking: date and time, what, why.

- 2026-12-16 handoff: every role starts on model `auto`; pinning needs a recorded bake-off. Why: the roster should be evidence, not assumption.
- 2026-12-16 handoff: skills make no model calls at run time. Why: challenge 2 forbids it and the Virtual SEM score falls with wall-clock time.
- 2026-12-16 handoff: cost is reported only from a sourced price table. Why: no price was verified at handoff.
- 2026-12-16 WP01: `config.py` now loads `.env` into `os.environ` at import (stdlib, values never printed). Why: keys live in `.env` per AGENTS.md and nothing loaded it before.
- 2026-12-16 WP01: prices written from the Fireworks serverless pricing docs (Standard tier) into `config/prices.toml`; no price for `auto`, so cost is computed on the served model. Why: docs list per-model prices with a source URL.
- 2026-12-16 WP01: price lookup strips an `accounts/fireworks/.../` prefix from served ids. Why: pinned ids carry the prefix, response ids may not.
- 2026-12-16 WP02: `TemViewScope` exposes corrector knobs (`b2_*`, `a2_*`, `a3_*`, `cs_um`) already in WP02, ahead of WP04's note. Why: the adapter is rewritten once against the real twin and the corrector board needs them.
- 2026-12-16 WP02: twin tests skip via `vendor/TEM-view/js/sim.js` existence check. Why: `vendor/` is git-ignored, so CI/clean checkouts must skip cleanly.
- 2026-12-16 WP03: static check allows `math` in addition to the challenge's five libraries. Why: the kit's own baseline_submission.py imports math; it is pure stdlib and harmless.
- 2026-12-16 WP03: rejected (rule-breaking) candidates are dropped, not repaired; only candidates that ran and crashed or scored below the current best go to skill_fixer. Why: a rule-breaker should never reach the runner and repairing one wastes calls.
- 2026-12-16 WP03: mock board score is `max(0, 100 - true_error)` (higher is better, matching the TEM board convention). Why: tournament ranking is a single convention across boards.

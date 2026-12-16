# Decisions

One line per choice made without asking: date and time, what, why.

- 2026-12-16 handoff: every role starts on model `auto`; pinning needs a recorded bake-off. Why: the roster should be evidence, not assumption.
- 2026-12-16 handoff: skills make no model calls at run time. Why: challenge 2 forbids it and the Virtual SEM score falls with wall-clock time.
- 2026-12-16 handoff: cost is reported only from a sourced price table. Why: no price was verified at handoff.
- 2026-12-16 WP01: `config.py` now loads `.env` into `os.environ` at import (stdlib, values never printed). Why: keys live in `.env` per AGENTS.md and nothing loaded it before.
- 2026-12-16 WP01: prices written from the Fireworks serverless pricing docs (Standard tier) into `config/prices.toml`; no price for `auto`, so cost is computed on the served model. Why: docs list per-model prices with a source URL.
- 2026-12-16 WP01: price lookup strips an `accounts/fireworks/.../` prefix from served ids. Why: pinned ids carry the prefix, response ids may not.

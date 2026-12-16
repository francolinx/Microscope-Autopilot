# Microscope Autopilot

A routed agent stack that writes, tests and flies microscope skills on digital twins, and records which model did which step.

- **Workshop:** many model calls write and repair small control programs ("skills"), scored on a digital twin.
- **Flight:** the winning skill runs alone against the instrument, behind a safety gate, with no model in the loop.
- **Flight recorder:** every model call and instrument command is one row in a JSONL ledger.

Model calls go through Fireworks Nexus Auto (model id `auto`); the ledger keeps the model that actually served each call.

## Status

Scaffold. What runs today:

- Ledger, router client, safety gate, flight controller, a mock microscope and a baseline focus skill.
- 15 offline tests.

Not yet done: the router has not been run against the live API, the TEM-view adapter is untested, and there are no results on any real twin. See `PROGRESS.md`.

## Run

```
python -m venv .venv
.venv\Scripts\python.exe -m pip install -e ".[dev]"
.venv\Scripts\python.exe -m pytest -q
.venv\Scripts\python.exe -m autopilot demo --seed 1
```

(On macOS or Linux use `.venv/bin/python`.)

## Layout

```
AGENTS.md            operating rules for the coding agent
KICKOFF_PROMPT.md    prompt that starts the unattended build
config/roles.toml    roles and the model each one uses
docs/                architecture, build plan, boards, model roster, submission rules
src/autopilot/       ledger, router, safety gate, flight controller, instruments, skills
tests/               offline tests
```

## Limits

Simulated instruments only. Research and training use. The mock microscope is a toy for tests, not physics.

# Model roster

## Principle

Different model families are good at different work. This project does not assume which; it **measures** and records it. Each role in `config/roles.toml` starts on `auto` (Nexus Auto chooses). A role is pinned to a specific model only when a bake-off below shows that model wins for that role.

Nothing in this file may name a model id that did not come from the live model list (WP01). The families available through the account are unknown until that list is read.

## Roles

| Role | Kind | What it does | How a winner is judged |
| --- | --- | --- | --- |
| `skill_writer` | labour | Writes candidate skill code | Share of candidates that run and score above baseline, per 1,000 output tokens |
| `skill_fixer` | labour | Repairs code from errors or weak scores | Share of repairs that raise the score |
| `physics_planner` | judgement | Chooses the alignment strategy | Best final score reached by strategies it proposed |
| `reviewer` | judgement | Checks rules and writes the explanation | Rule violations caught in a seeded test set |
| `triage` | labour | Labels tiles or series fast | Agreement with labelled development data |
| `vision_judge` | judgement | Looks at an image when numbers are not enough | Agreement with known truth on twin images |
| `ui_builder` | labour | Builds the replay viewer | Viewer checklist below |
| `writer` | judgement | Drafts README and summaries | Franco's edit |

## Bake-off procedure

1. Pick the role and a fixed task with a numeric check.
2. Run the same prompt through `Router.call(role, messages, model=<id>)` for `auto` and for at least three ids from **different families** in the live list. Three trials each.
3. Record a table here: model, trials, pass rate or score, tokens, latency. The ledger file name goes next to the table.
4. Pin the role only if one model is clearly better; otherwise leave `auto`.

## Viewer checklist (for the `ui_builder` bake-off)

Each candidate is one self-contained HTML file that loads a ledger `.jsonl`. One point each:

1. Loads the sample ledger with no console errors.
2. Timeline of steps, coloured by step kind.
3. Per-model table: calls, tokens, latency, cost when present.
4. Score before and after for each flight.
5. Blocked commands are visible with their reason.
6. Readable at 1280 px and at 390 px width.
7. No external network requests.
8. Colour is not the only signal (labels or shapes too).

Check items 1, 6 and 7 by script where possible; record the rest by reading the file.

## Live roster

_To be filled by WP01: the model ids returned by the API, the date and time read, whether image input worked, and the name of the effort setting._

## Bake-off results

_To be filled as bake-offs run._

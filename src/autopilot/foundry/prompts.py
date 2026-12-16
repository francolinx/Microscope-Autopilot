"""Prompts for the skill foundry. Board briefs are read from docs/BOARDS.md at run time,
so the briefs never drift from the source the rules came from."""

from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
BOARDS_DOC = REPO / "docs" / "BOARDS.md"

RULES = (
    "RULES (violations are rejected before running):\n"
    "- One self-contained Python file defining `align(tem, task)`.\n"
    "- Imports allowed ONLY: numpy, scipy, skimage (scikit-image), torch, jax, math.\n"
    "- No file, network or process access; no eval/exec/getattr tricks; no dunder access.\n"
    "- Never call tem.score, tem.reveal, tem.challenge or tem.end_challenge.\n"
    "- Every tem.acquire() and tem.analyze() costs budget. Stay far below the budget.\n"
    "- The skill must be LLM-free at run time: plain numerical code only.\n"
    "- Return the whole file inside ONE ```python code block, nothing else."
)


def _doc() -> str:
    return BOARDS_DOC.read_text(encoding="utf-8")


def _section(doc: str, heading: str) -> str:
    """The text of one `###`/`##` section of docs/BOARDS.md, up to the next same-or-higher heading."""
    m = re.search(rf"(?m)^{re.escape(heading)}\s*\n", doc)
    if not m:
        return ""
    rest = doc[m.end():]
    stop = re.search(r"(?m)^#{1,3} ", rest)
    return (heading + "\n" + rest[: stop.start() if stop else len(rest)]).strip()


def board_brief(board: str) -> str:
    """The rules text for one board, quoted from docs/BOARDS.md."""
    doc = _doc()
    if board in ("tem-focus-stig", "corrector-ronch"):
        base = _section(doc, "### Challenge 2: automatic alignment (P0)")
        row = re.search(rf"(?m)^\| `{board}`.*$", base)
        return f"{base.split('Submit')[0].strip()}\n\nThis task's row:\n{row.group(0) if row else ''}"
    if board == "mock":
        return _section(doc, "## Mock (offline)")
    raise KeyError(f"no brief for board {board!r}")


def task_brief(board: str) -> str:
    """What the candidate must achieve, in one paragraph."""
    briefs = {
        "mock": (
            "Board 'mock' (offline toy, for testing only). `tem` has knobs defocus_nm, stig_x, stig_y "
            "(all floats, roughly +-100). tem.acquire() returns an object whose .image is a 2-D numpy "
            "array; tem.state() returns the knob readings; tem.aberrations(**v) is accepted as a no-op. "
            "The instrument is blurred by a hidden defocus and astigmatism; cancel them: maximize image "
            "sharpness. Budget 60 acquisitions. task['id'] is 'mock'."
        ),
        "tem-focus-stig": (
            "Task 'tem-focus-stig' (TEM, 200 kV, gold on carbon). Bring defocus to Scherzer focus "
            "(task['target']['df_true_nm']) and cancel two-fold astigmatism (15-50 nm hidden) using "
            "tem.set(defocus_nm=...) and tem.aberrations(A1=(nm, deg)). Budget 60 acquisitions or "
            "analyses; 2 minutes. tem.analyze('fit_ctf')['result'] gives defocus_nm, astigmatism_nm, "
            "astigmatism_deg, fit score. The public baseline scores ~94 with 8-10 acquisitions: aim for "
            "that or better with fewer."
        ),
        "corrector-ronch": (
            "Task 'corrector-ronch' (probe corrector, Ronchigram of amorphous carbon). Hidden C1, A1, B2, "
            "A2, C3, A3 of a drifted corrector. Make the Ronchigram's flat centre as large and round as "
            "possible using tem.set(defocus_nm=...), tem.aberrations(A1=, B2=, A2=, A3=, Cs_um=). Budget "
            "150; 5 minutes. The public baseline scores 0: any reliable positive score is progress. "
            "tem.acquire() in this mode returns the Ronchigram as .image."
        ),
    }
    return briefs[board]


def strategy_messages(board: str, n: int = 3) -> list[dict]:
    return [
        {"role": "system", "content": "You are a microscopy alignment expert planning robust algorithms."},
        {"role": "user", "content": (
            f"{board_brief(board)}\n\n{task_brief(board)}\n\nPropose {n} DISTINCT strategies for a "
            "self-contained `align(tem, task)` implementation. Think about physical order of corrections, "
            "measurement vs blind search, acquisitions needed, and robustness across seeds.\n"
            'Return ONLY a JSON array like [{"name": "short-name", "idea": "2-3 sentences"}].'
        )},
    ]


def writer_messages(board: str, strategy: dict) -> list[dict]:
    return [
        {"role": "system", "content": "You write small, self-contained, LLM-free Python alignment skills."},
        {"role": "user", "content": (
            f"{board_brief(board)}\n\n{task_brief(board)}\n\n{RULES}\n\nSTRATEGY to implement: "
            f"{strategy.get('name', 'unnamed')} — {strategy.get('idea', '')}\n\nWrite the complete file now."
        )},
    ]


def fixer_messages(board: str, code: str, feedback: str) -> list[dict]:
    return [
        {"role": "system", "content": "You repair Python alignment skills from test failures."},
        {"role": "user", "content": (
            f"{board_brief(board)}\n\n{task_brief(board)}\n\n{RULES}\n\nCURRENT CODE:\n```python\n{code}\n```\n\n"
            f"WHAT WENT WRONG:\n{feedback}\n\nReturn the complete repaired file in one ```python block."
        )},
    ]

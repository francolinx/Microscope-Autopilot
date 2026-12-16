"""Roles and settings. A role names a kind of work; the roster maps it to a model id.

The default model id for every role is "auto" (Nexus Auto picks). A role may pin a
specific model only after a bake-off recorded in docs/MODEL_ROSTER.md shows it wins.
"""

from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_BASE_URL = "https://api.fireworks.ai/inference/v1"
ROLES_FILE = Path(__file__).resolve().parents[2] / "config" / "roles.toml"


@dataclass(frozen=True)
class Role:
    name: str
    kind: str                      # "labour" or "judgement"
    model: str = "auto"
    max_tokens: int = 2048
    temperature: float | None = None
    extra: dict = field(default_factory=dict)   # passed through as extra_body (effort etc.)
    notes: str = ""


def load_roles(path: str | Path | None = None) -> dict[str, Role]:
    path = Path(path) if path else ROLES_FILE
    with path.open("rb") as fh:
        raw = tomllib.load(fh)
    roles = {}
    for name, spec in raw.get("roles", {}).items():
        if spec.get("kind") not in ("labour", "judgement"):
            raise ValueError(f"role {name}: kind must be 'labour' or 'judgement'")
        roles[name] = Role(name=name, **spec)
    return roles


def load_prices(path: str | Path | None = None) -> dict[str, dict]:
    """Optional price table: {model_id: {"input": usd_per_1M, "output": usd_per_1M}}.

    Returns {} when the file is absent. Prices are never guessed in code.
    """
    path = Path(path) if path else ROLES_FILE.with_name("prices.toml")
    if not path.exists():
        return {}
    with path.open("rb") as fh:
        return tomllib.load(fh).get("prices", {})


def base_url() -> str:
    return os.environ.get("NEXUS_BASE_URL", DEFAULT_BASE_URL)


def api_key() -> str:
    key = os.environ.get("FIREWORKS_API_KEY")
    if not key:
        raise RuntimeError("FIREWORKS_API_KEY is not set. Put it in .env (never commit it).")
    return key

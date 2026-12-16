"""Adapter for the TEM-view digital twin (challenge 2 knobs).

STATUS: UNTESTED. Written from the kit's README, not run against the simulator.
Work package WP02 must run it, fix `_image`, and delete this notice.

Knobs exposed:
    defocus_nm          -> tem.set(defocus_nm=...)
    a1_nm, a1_deg       -> tem.aberrations(A1=(nm, deg))
Corrector knobs (B2, A2, A3, Cs_um) are added in WP04.
"""

from __future__ import annotations

from typing import Any

import numpy as np


def _image(acq: Any) -> np.ndarray:
    """Pull the 2-D image out of an acquisition. Verify the real layout in WP02."""
    if isinstance(acq, np.ndarray):
        return acq.astype(float)
    candidates = []
    if isinstance(acq, dict):
        candidates = list(acq.values())
    else:
        candidates = [getattr(acq, n) for n in dir(acq) if not n.startswith("_")]
    for value in candidates:
        if isinstance(value, np.ndarray) and value.ndim == 2:
            return value.astype(float)
    raise TypeError("no 2-D array found in acquisition; inspect it and fix _image()")


class TemViewScope:
    name = "tem-view"

    def __init__(self, tem: Any):
        self.tem = tem
        self._knobs = {"defocus_nm": 0.0, "a1_nm": 0.0, "a1_deg": 0.0}

    def set(self, **knobs: float) -> None:
        for name in knobs:
            if name not in self._knobs:
                raise KeyError(f"TemViewScope has no knob {name!r}")
        self._knobs.update({k: float(v) for k, v in knobs.items()})
        if "defocus_nm" in knobs:
            self.tem.set(defocus_nm=self._knobs["defocus_nm"])
        if "a1_nm" in knobs or "a1_deg" in knobs:
            self.tem.aberrations(A1=(self._knobs["a1_nm"], self._knobs["a1_deg"]))

    def acquire(self) -> np.ndarray:
        return _image(self.tem.acquire())

    def state(self) -> dict[str, float]:
        return dict(self._knobs)

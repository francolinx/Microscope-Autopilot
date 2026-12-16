"""Vectorial joint-fit alignment for TEM focus and two-fold astigmatism."""

import math
import numpy as np

GOOD_FIT = 0.4
DF_TOL = 3.0       # nm
ASTIG_TOL = 0.5    # nm
DF_STEP = 80.0     # nm perturbation for Jacobian
A_STEP = 20.0      # nm astigmatism-vector perturbation


def _state_vec(tem):
    st = tem.state()
    ab = st["aberrations"]
    a = float(ab["A1"])
    ang = float(ab["A1a"])
    th = math.radians(2.0 * ang)
    return np.array(
        [float(st["defocus_nm"]),
         a * math.cos(th),
         a * math.sin(th)],
        dtype=float,
    )


def _set_vec(tem, v):
    df = float(v[0])
    ax = float(v[1])
    ay = float(v[2])
    a = math.hypot(ax, ay)
    if a < 1e-9:
        ang = 0.0
    else:
        ang = (math.degrees(math.atan2(ay, ax)) / 2.0) % 180.0
    tem.set(defocus_nm=df)
    tem.aberrations(A1=(a, ang))


def _measure(tem):
    try:
        r = tem.analyze("fit_ctf")["result"]
        df = float(r["defocus_nm"])
        a = float(r["astigmatism_nm"])
        ang = float(r["astigmatism_deg"])
        score = float(r["score"])
    except Exception:
        return None, -1.0
    th = math.radians(2.0 * ang)
    m = np.array(
        [df, a * math.cos(th), a * math.sin(th)],
        dtype=float,
    )
    return m, score


def _good(m, score):
    if m is None:
        return False
    return score >= GOOD_FIT and abs(m[0]) > 25.0


def _find_good(tem):
    v0 = _state_vec(tem)
    m, sc = _measure(tem)
    if _good(m, sc):
        return v0, m

    base_df = v0[0]
    offsets = (-80.0, 80.0, -160.0, 160.0, -240.0, 240.0,
               -400.0, 400.0, -600.0, 600.0)
    for off in offsets:
        v = v0.copy()
        v[0] = base_df + off
        _set_vec(tem, v)
        m, sc = _measure(tem)
        if _good(m, sc):
            return v, m

    _set_vec(tem, v0)
    return None, None


def _col(tem, v0, m0, idx, step):
    # Forward perturbation.
    vp = v0.copy()
    vp[idx] += step
    _set_vec(tem, vp)
    mp, sp = _measure(tem)
    if _good(mp, sp):
        return (mp - m0) / step

    # Backward perturbation.
    vm = v0.copy()
    vm[idx] -= step
    _set_vec(tem, vm)
    mm, sm = _measure(tem)
    if _good(mm, sm):
        return (m0 - mm) / step

    # Smaller forward perturbation.
    small = step / 3.0
    vp2 = v0.copy()
    vp2[idx] += small
    _set_vec(tem, vp2)
    mp2, sp2 = _measure(tem)
    if _good(mp2, sp2):
        return (mp2 - m0) / small

    # Smaller backward perturbation.
    vm2 = v0.copy()
    vm2[idx] -= small
    _set_vec(tem, vm2)
    mm2, sm2 = _measure(tem)
    if _good(mm2, sm2):
        return (m0 - mm2) / small

    return None


def align(tem, task):
    if task["id"] != "tem-focus-stig":
        return
    target = float(task["target"]["df_true_nm"])

    v0, m0 = _find_good(tem)
    if v0 is None:
        return

    # Estimate the 3x3 response Jacobian d(measured)/d(knob) with
    # three single-axis perturbations.
    cols = []
    for idx, step in ((0, DF_STEP), (1, A_STEP), (2, A_STEP)):
        c = _col(tem, v0, m0, idx, step)
        if c is None:
            _set_vec(tem, v0)
            return
        cols.append(c)

    J = np.column_stack(cols)

    # fit_ctf defocus may have the opposite sign to the knob convention.
    sdf = 1.0 if J[0, 0] >= 0.0 else -1.0
    m_target = np.array([sdf * target, 0.0, 0.0], dtype=float)

    def solve(delta_m):
        try:
            return np.linalg.solve(J, delta_m)
        except np.linalg.LinAlgError:
            return np.linalg.lstsq(J, delta_m, rcond=None)[0]

    # Single joint correction.
    delta = solve(m_target - m0)
    v = v0 + delta
    _set_vec(tem, v)
    m, sc = _measure(tem)

    # If the first step landed in a poor-fit region, damp it once.
    if not _good(m, sc):
        v = v0 + 0.5 * delta
        _set_vec(tem, v)
        m, sc = _measure(tem)

    # Polish with the same linear model (at most two extra measurements).
    for _ in range(2):
        if not _good(m, sc):
            break
        r = m_target - m
        if abs(r[0]) <= DF_TOL and math.hypot(m[1], m[2]) <= ASTIG_TOL:
            break
        delta = solve(r)
        v = v + delta
        _set_vec(tem, v)
        m, sc = _measure(tem)
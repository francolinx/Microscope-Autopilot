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


# ---------------------------------------------------------------- corrector-ronch
# Measure the Hessian H of the aberration function from the Ronchigram and cancel
# all six aberrations together, in a damped closed loop.
#
# Physics: the Ronchigram is a shadow image of the specimen; the local magnification
# at angle theta is H(theta) = d2 chi / d theta2 (geometric part, Angstrom). For an
# isotropic specimen the structure tensor G = <grad I grad I^T> = s H^2. A defocus
# probe +-d adds d*I to H, so G(+d) - G(-d) = 4 s d H exactly: linear in H, signs
# included. H is linear in the 10 aberration components, so one least-squares fit
# gives C1, A1, B2, A2, C3, A3 from two acquisitions.
# The raw fit is biased by the finite specimen (speckle statistics, flat-region
# blow-up); an affine map raw -> residual was fitted on 600 known states from
# training seeds 1001-1300 (tem.challenge + tem.reveal, local only); its offset was then
# refined twice from the loop's fixed point on training seeds 1351-1366. Weights embedded here;
# scripts/wp05_corrector.py reproduces them. Held-out check: seeds 1301-1350.

from scipy.ndimage import uniform_filter

_PROBE_NM = 20.0          # defocus probe +-d
_WIN = 21                 # structure-tensor window, px
_STEP, _RMIN, _RMAX = 3, 6, 90   # sample grid on the Ronchigram, px from centre
_S = 4.0e-8               # structure-tensor scale (absorbed by the calibration)
_GAIN = 0.6               # damped correction: robust when the first estimates are poor
_QUIET = 1.0              # stop when the summed correction is below this (pi/4 units at 30 mrad)
_UNIT = np.array([10, 10, 10, 10, 10, 10, 10, 1e4, 1e4, 1e4], float)   # knob unit -> Angstrom
# phase at 30 mrad per knob unit, in pi/4 (C1, A1 nm; B2, A2 nm; C3, A3 um)
_PHASE = np.array([1.43, 1.43, 1.43, 0.086, 0.086, 0.029, 0.029, 0.645, 0.645, 0.645])
_CAL_A = np.array([
    [0.60585, -0.022384, 0.0072756, -1.1984, -0.63535, 0.91315, 0.13934, 0.14704, 0.0019888, 0.030075],
    [-0.06794, 0.74885, 0.051016, -0.050451, 0.2203, -0.48207, -0.57897, 0.020186, -0.010008, 0.056303],
    [-0.030615, 0.038062, 0.79747, 0.22487, -0.10753, 0.52303, 0.70624, 0.00068182, 0.029057, 0.01581],
    [0.003604, 0.0027073, 0.00063176, 0.61389, -0.067783, -0.0080793, 0.043495, -0.0054655, 0.0013662, 0.002407],
    [0.0047514, 0.00068484, -0.00030627, 0.0091745, 0.68417, -0.01718, 0.021804, -0.0036561, -0.0011868, 0.0021476],
    [0.00090945, 0.00051399, 0.0012401, -0.027041, 0.036635, 0.91836, 0.037353, -0.00023346, 8.7844e-05, -5.5798e-05],
    [0.0010515, -0.00022981, 0.00035054, -0.002415, 0.0050213, 0.041081, 0.9182, 0.00091131, -0.00013466, 0.00017614],
    [-0.017677, -0.02466, -0.0080355, 0.015806, 0.057131, 0.70962, 0.7323, 0.82263, -0.041958, 0.018942],
    [-0.14008, -0.0041794, 0.031595, 0.63735, -0.31867, 0.17067, -0.53612, 0.013176, 0.95024, 0.035155],
    [-0.015672, 0.037053, -0.013298, 0.22919, 0.42701, -0.099984, 0.30888, 0.057535, -0.025476, 0.98649],
])
_CAL_B = np.array([0.4263, -0.6492, 0.3141, -6.162, -26.66, 19.13, -2.646, 0.05992, 0.03718, -0.0655])


def _hess_basis(x, y):
    o, z = np.ones_like(x), np.zeros_like(x)
    cols = [
        (o, z, o),                                  # C1
        (o, z, -o), (z, o, z),                      # A1x, A1y
        (6 * x, 2 * y, 2 * x), (2 * y, 2 * x, 6 * y),   # B2x, B2y
        (2 * x, -2 * y, -2 * x), (2 * y, 2 * x, -2 * y),  # A2x, A2y
        (3 * x * x + y * y, 2 * x * y, x * x + 3 * y * y),  # C3
        (3 * x * x - 3 * y * y, -6 * x * y, -3 * x * x + 3 * y * y),  # A3x
        (6 * x * y, 3 * x * x - 3 * y * y, -6 * x * y),  # A3y
    ]
    return np.stack([np.concatenate(c) for c in cols], 1) * _UNIT


def _tensor(p):
    gy, gx = np.gradient(p)
    return np.concatenate([uniform_filter(gx * gx, _WIN), uniform_filter(gx * gy, _WIN),
                           uniform_filter(gy * gy, _WIN)])


def _to_knob(x, y, n):
    mag = math.hypot(x, y)
    if mag < 1e-12:
        return (0.0, 0.0)
    return (mag, (math.degrees(math.atan2(y, x)) / n) % (360.0 / n))


def _apply(tem, k):
    tem.set(defocus_nm=float(k[0]))
    tem.aberrations(A1=_to_knob(k[1], k[2], 2), B2=_to_knob(k[3], k[4], 1),
                    A2=_to_knob(k[5], k[6], 3), A3=_to_knob(k[8], k[9], 4), Cs_um=float(k[7]))


def _knobs_now(tem):
    st = tem.state()
    ab = st.get("aberrations", {})

    def v(name, n):
        mag, ang = float(ab.get(name, 0.0)), float(ab.get(name + "a", 0.0))
        t = math.radians(ang * n)
        return mag * math.cos(t), mag * math.sin(t)

    a1, b2, a2, a3 = v("A1", 2), v("B2", 1), v("A2", 3), v("A3", 4)
    # Cs knob starts at 0 in this task; state() does not report it
    return np.array([float(st.get("defocus_nm", 0.0)), *a1, *b2, *a2, 0.0, *a3])


def _correct_ronch(tem, task):
    # ponytail: no wall-clock guard; the loop is bounded by the 150-acquisition budget (~10 s measured)
    budget = int(task.get("budget", 150))
    k = _knobs_now(tem)
    acq = 0

    def grab(kk):
        nonlocal acq
        _apply(tem, kk)
        acq += 1
        return np.asarray(tem.acquire().image, float)

    # angular calibration from the aperture disk (radius = aperture_mrad)
    kp = k.copy(); kp[0] += _PROBE_NM
    first = grab(kp)
    ys, xs = np.nonzero(first > 0)
    cy, cx = ys.mean(), xs.mean()
    rad_px = (float(task.get("target", {}).get("aperture_mrad", 45.0)) * 1e-3) / math.sqrt(len(ys) / math.pi)
    gy, gx = np.mgrid[0:first.shape[0]:_STEP, 0:first.shape[1]:_STEP]
    dx, dy = gx - cx, gy - cy
    r = np.hypot(dx, dy)
    m = (r >= _RMIN) & (r <= _RMAX)
    py, px = gy[m], gx[m]
    B = _hess_basis(dx[m] * rad_px, dy[m] * rad_px)

    def sample(p):
        return _tensor(p).reshape(3, *p.shape)[:, py, px].ravel()

    quiet = 0
    gp = sample(first)
    while acq + 2 <= budget:
        if gp is None:
            kp = k.copy(); kp[0] += _PROBE_NM
            gp = sample(grab(kp))
        km = k.copy(); km[0] -= _PROBE_NM
        gm = sample(grab(km))
        raw = np.linalg.lstsq(B, (gp - gm) / (4 * _S * _PROBE_NM * 10), rcond=None)[0]
        gp = None
        est = raw @ _CAL_A + _CAL_B          # measured residual, knob units
        k = k - _GAIN * est
        _apply(tem, k)
        # stop when the remaining correction is below ~pi/4 at 30 mrad, three times in a row
        quiet = quiet + 1 if float(np.abs(est * _PHASE).sum()) < _QUIET else 0
        if quiet >= 3:
            break
    return k


def align(tem, task):
    if task["id"] == "corrector-ronch":
        _correct_ronch(tem, task)
        return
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
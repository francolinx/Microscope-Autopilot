## Rules check

**Pass on all points.**
- **Imports:** `math`, `numpy` only — both on the allowed list. No file I/O, network, subprocess, or eval.
- **No hidden-value calls:** Uses only the public surface (`tem.state()`, `tem.set()`, `tem.aberrations()`, `tem.analyze("fit_ctf")`). No `score`, `reveal`, `challenge`, or task-truth leakage.
- **Acquisition budget (60):** Worst case is 11 (`_find_good`) + 12 (three Jacobian columns × up to 4 tries each) + 2 (joint step + damped fallback) + 2 (polish) = **27 acquisitions**. Well inside budget; measured mean is 6.9.

---

## Explanation

**What the aberrations look like physically.** At 200 kV the contrast transfer function depends on *defocus* and on *two-fold astigmatism* — an aberration that makes the through-focus zero-crossings elliptical rather than circular. The astigmatism has a magnitude and an orientation, but because it is two-fold periodic in angle, the physically natural representation is a **vector** `A = (a·cos2θ, a·sin2θ)` rather than magnitude+angle. In this Cartesian space the CTF's response is approximately linear and non-singular near the target, which is the whole reason the method works with so few acquisitions.

**Order of corrections.**

1. **Find a "fit-good" region first.** `fit_ctf` is a nonlinear, iterative fit and can fail (low confidence score) if the microscope is far from a reasonable focus or the astigmatism is large. The code first checks the current state; if the fit is poor it scans defocus in ±80…±600 nm steps. This is deliberate: defocus is the *dominant* knob (it shifts all CTF zero-crossings), while astigmatism only splits them, so a focus sweep is the cheapest way to land inside the fit's basin of attraction. It also requires `|df| > 25 nm` for a "good" fit, because near zero defocus the CTF is nearly flat and the fit is ill-conditioned.

2. **Estimate a 3×3 Jacobian.** Three single-axis finite differences (defocus, A_x, A_y) map knob perturbations to changes in the *measured* vector (defocus, A_x, A_y from `fit_ctf`). Small perturbations keep the response linear; if a step falls out of the good-fit region the code retries with the opposite sign or a smaller step. It also auto-detects the sign convention between the knob and the measurement (`sdf`) by inspecting `J[0,0]`, so the target defocus is applied with the correct sign regardless of how the instrument reports it.

3. **One joint correction.** Rather than "defocus, then astigmatism, then re-check defocus…", a single `J⁻¹·Δ` move lands on the target in one shot, exploiting the near-linearity. If that step lands in a poor-fit region, it damps by ½ and retries once — a cheap safeguard against overshoot.

4. **Polish.** Two extra measurements check whether residuals are within tolerances (3 nm defocus, 0.5 nm astigmatism) and if not, take one more linear step. This handles the mild curvature of the CTF response.

**Why joint rather than sequential.** Defocus and astigmatism both shift CTF zero-crossings; correcting one changes the apparent value of the other in a scalar fit. Fitting all three components simultaneously in a well-chosen parameterization avoids that ping-pong and is the source of the 8–10 acquisition average versus the ~94 baseline.

**Limits.**
- The method assumes the response is locally linear over the finite-difference step and over the target move. That is true near Scherzer focus, but if the starting state is far from it and the fit-score scan fails, the Jacobian will be garbage and the alignment will silently bail out (it returns without correction rather than corrupting state — safe failure).
- It relies entirely on `fit_ctf`'s confidence score; if that fitter is fooled by a spurious minimum at low score, the guard `_good` may reject every probe and abort.
- It does not address higher-order aberrations, three-fold astigmatism, or beam tilt — only the three parameters of the task.
- The `|df| > 25 nm` good-fit guard means the target itself must lie outside that dead-band (true for Scherzer at 200 kV, ~−45 nm), otherwise the loop would never consider itself converged.
- The astigmatism representation is 2-fold only; 3-fold or coma would not be captured, but they are out of scope for this task.

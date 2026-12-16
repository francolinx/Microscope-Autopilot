One file, both challenge-2 tasks: `align(tem, task)` dispatches on `task["id"]`.
Measured (evaluate.py, docs/RESULTS.md): tem-focus-stig 94.6 / 94.5 on seeds 1-10 / 11-20;
corrector-ronch 100 / 100; leaderboard 97.3 / 97.2.

## Rules check

**Pass on all points.**
- **Imports:** `math`, `numpy`, `scipy.ndimage.uniform_filter` — all on the allowed list. No file I/O, network, subprocess, or eval. The corrector calibration (a 10×10 matrix and a 10-vector) is embedded as literals.
- **No hidden-value calls:** Uses only the public surface (`tem.state()`, `tem.set()`, `tem.aberrations()`, `tem.acquire()`, `tem.analyze("fit_ctf")`). No `score`, `reveal`, `challenge`, or task-truth leakage. The calibration was learned offline from `tem.challenge` + `tem.reveal` on training seeds 1001-1300 and 1351-1366 (allowed by the challenge README); seeds 1-20 were never used for fitting or tuning, and 1301-1350 were held out.
- **Acquisition budget (TEM 60):** Worst case is 11 (`_find_good`) + 12 (three Jacobian columns × up to 4 tries each) + 2 (joint step + damped fallback) + 2 (polish) = **27 acquisitions**. Well inside budget; measured mean is 6.9.
- **Acquisition budget (corrector 150):** the loop checks `acq + 2 <= budget` before every measurement, so it can never exceed the budget; measured 22-120, mean 41.4 / 51.0 on seeds 1-10 / 11-20. Wall time 3.4-17.6 s per episode (limit 300 s).

---

## Corrector (`corrector-ronch`): explanation

**What is measured.** A Ronchigram of amorphous carbon is a shadow image of the specimen. At detector angle θ the local magnification is the Hessian H(θ) of the geometric aberration function χ (Å). A random, isotropic specimen therefore gives a structure tensor G = ⟨∇I ∇Iᵀ⟩ ≈ s·H² — big, fine speckle where aberrations are strong, a smooth flat patch where they cancel. H² alone loses signs, so the code takes two Ronchigrams at defocus +d and −d (d = 20 nm): the probe adds ±d·𝟙 to H, and G(+d) − G(−d) = 4·s·d·H **exactly**, linear in H, with signs. H is linear in the ten aberration components (C1, A1x/y, B2x/y, A2x/y, C3, A3x/y), so one least-squares fit over ~2,800 sample points inside 34 mrad returns all of them from two acquisitions. The angular scale comes from the aperture disk in the image (radius = the 45 mrad aperture), not from a hard-coded constant.

**Why a learned calibration.** The specimen is finite, so G is a noisy, slightly anisotropic estimate of s·H², and in the flat region the speckle grows larger than the averaging window. That gives a gain error (raw estimates up to ~60 % too large) and a fixed offset (about −27 nm B2 and +19 nm A2 at perfect alignment, the same on every seed). An affine map residual = A·raw + b was fitted on 600 states with known residuals from training seeds, and b was refined from where the loop settles on training seeds. Without any calibration the loop settled at a score of about 41 on every training seed tried (8 seeds, 1001-1008); with it, 100.

**Order of corrections.** Microscopists tune order by order — C1 and A1 first, then B2 and A2, then C3 and A3 — because with a scalar "how round / how big is the flat patch" judgement, the low orders dominate the whole pattern and hide the rest. This measurement does not need that ordering: the H-field fit separates the orders by their angular and radial signatures (constant, linear, quadratic in θ), so every loop iteration estimates and corrects all six at once. The ordering still emerges: the damped loop (gain 0.6) removes C1 and A1 within a few iterations because their estimates are the most accurate, B2 and A2 follow as the pattern clears, and C3/A3 are last to settle. Joint correction avoids the ping-pong between C1 and C3 (they balance each other at the edge of the cone), which is why it reaches 100 in 11-60 iterations.

**Stopping.** The loop stops when the summed correction, converted to phase at 30 mrad, is below ~π/4 three times in a row, or when the next measurement would exceed the budget.

**Limits.**
- The calibration is specific to this specimen (amorphous carbon), 200 kV and the 45 mrad Ronchigram aperture; on a real microscope it would be re-learned on a calibration specimen, which is how real corrector software works.
- The ±20 nm probe assumes the defocus knob is linear; it is in the twin.
- Accuracy at the end is set by the calibration offset; residual phase error on held-out seeds is 0.13-1.21 × π/4 (all within the 100-score band).

---

## TEM focus and stigmation (`tem-focus-stig`)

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

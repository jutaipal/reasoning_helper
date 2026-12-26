# Information-Theoretic Theory of Feature-Injection Overhead

> **Core question:** Shannon's inequality says conditioning an unbounded Bayes-optimal learner on *any* true feature $\phi$ cannot increase uncertainty: $H(Y \mid X, \phi) \le H(Y \mid X)$. Yet in real neural networks and scientific modelling, injecting a 100%-true abstraction (e.g., linguistic `SVO`/POS tags, or hand-wired biological categories) frequently **hurts** predictive performance, whereas injecting Newton-like physical laws helps dramatically. **Why—and what is the exact information-theoretic cost of modifying a system we do not understand?**

This note solves the information-theoretic and statistical-estimation part of **feature-injection overhead**, directly connecting [`research/power-levers`](https://github.com/jutaipal/reasoning_helper/tree/research/power-levers) (`levers/README.md`, `levers/ACCESS.md`) to Sutton's *Bitter Lesson*, `self-abstracting-networks`, and `TFin3D`.

---

## Status and Prior-Art Honesty

Following the standard of `levers/PRIOR_ART.md`, we separate established mathematics from our synthesis and from what remains genuinely open:

| Piece | Status |
|---|---|
| Gaussian rate–distortion bound $\kappa \le 1 - 2^{-2R/d}$ | Known (Shannon 1959; Cover & Thomas) |
| Data-Processing Inequality / fibre collapse loss $I(X; Y \mid \phi(X))$ | Known (Shannon 1948; Blackwell 1953) |
| Exact finite-sample OLS/Wishart excess risk $\sigma^2 \frac{p}{N - p - 1}$ and MDL degrees-of-freedom tax $\frac{p}{2}\log N$ | Known (Mallows 1973; Akaike 1974; Rissanen 1978; Breiman & Friedman 1983) |
| Unified 3-law accounting of **feature-injection overhead** linking blind-write collateral damage (`power-levers`), DPI bottleneck loss, and finite-sample wiring/calibration overhead—plus constructive zero-collateral recipe | Derived and formalised here (11 pure Lean 4.37.1 theorems in [FeatureInjection.lean](FeatureInjection.lean) + executable verification in [pilot.py](pilot.py)); synthesis/application, not claimed as new pure math |
| Non-convex SGD **gradient-capture / representation lock-in** (how a fast-learning coarse feature alters deep nonlinear optimisation trajectories even when $p_{\text{cal}}$ is small) | **Open CS problem** (not solved by equilibrium information theory alone) |

---

## The Three Information-Theoretic Laws of Feature-Injection Overhead

When an external engineer injects a true abstraction $\phi$ into a learner with $d$-dimensional internal representation $z \in \mathbb{R}^d$ and $N$ training samples, the modification incurs up to **three distinct costs** against its genuine non-redundant predictive gain:

$$\Delta\text{Risk}(\text{inject } \phi) = \underbrace{\Delta_{\text{blind-write}}(R, d, \lambda_{\text{bg}})}_{\text{Law 1: modifying unknown internals}} + \underbrace{L_{\text{DPI}}(\phi)}_{\text{Law 2: hard bottleneck}} + \underbrace{\Delta_{\text{wiring}}(p_{\text{adapt}}, d, N)}_{\text{Law 3: finite-sample interface cost}} - \underbrace{\Delta B^2_{\text{non-red}}(\phi \mid \hat{f}_N)}_{\text{genuine signal saved}}$$

### Law 1 — Blind Modification of an Unknown System (Direct Parallel to `research/power-levers`)

Suppose the true internal direction $u^\star \in \mathbb{R}^d$ ($\mathbb{E}\|u^\star\|^2 = S$) of the feature inside the learner's hidden space is unknown to the engineer, who possesses only **$R$ bits** of mutual information about $u^\star$ ($I(u^\star; \hat{u}) \le R$).

1. **Rate–distortion alignment ceiling:** By the Gaussian rate–distortion theorem, the squared alignment $\kappa = \mathbb{E}[\langle \hat{u}, u^\star\rangle^2] / (S\,\mathbb{E}\|\hat{u}\|^2)$ satisfies
   $$\kappa(R, d) \;\le\; 1 - 2^{-2R/d},$$
   so any internal write spills at least $1 - \kappa \ge 2^{-2R/d}$ of its energy orthogonally into untouched internal circuits. If human understanding of the network is fixed ($R = O(1)$ bits), then as model width $d$ scales, $\kappa \approx \frac{2\ln 2 \cdot R}{d} \to 0$.
2. **Forced blind write strictly hurts below $\kappa = 1/4$ (even with zero background penalty):** Writing a 100%-true feature at full amplitude $\Delta = \sqrt{S}\,\tilde{u}$ yields error $2S(1 - \sqrt{\kappa})$, which **strictly worsens error relative to doing nothing ($S$)** whenever $\kappa < 1/4$, i.e.
   $$R \;<\; \frac{d}{2}\log_2\!\left(\frac{4}{3}\right) \approx 0.2075\,d \text{ bits}$$
   (Lean 4: `forced_blind_write_hurts_below_quarter`).
3. **Collateral-damage law (exact structural match to `levers/README.md`):** If the learner already holds existing capabilities in the orthogonal $(d-1)$-dimensional subspace weighted by $\lambda_{\text{bg}} \ge 0$, total loss of a write $\Delta = \alpha\,\tilde{u}$ is
   $$L(\alpha) = \|u^\star - \alpha\tilde{u}\|^2 + \lambda_{\text{bg}}\,\alpha^2(1 - \kappa) = (\sqrt{S} - \alpha\sqrt{\kappa})^2 + \lambda_{\text{tot}}\,\alpha^2(1 - \kappa), \qquad \lambda_{\text{tot}} = 1 + \lambda_{\text{bg}}.$$
   - For equal weight on background knowledge ($\lambda_{\text{bg}} = 1$), forced injection strictly worsens total loss whenever $\kappa < 4 - 2\sqrt{3} \approx 0.5359$, i.e. $R < 0.554\,d$ bits (Lean 4: `forced_write_hurts_with_background_eq_one`).
   - Minimising over $\alpha$ gives the exact Bayes-damped write $\alpha^\star = \frac{\sqrt{\kappa}}{\kappa + \lambda_{\text{tot}}(1-\kappa)}\sqrt{S}$ and optimal loss
     $$L(\alpha^\star) = S \cdot \frac{\lambda_{\text{tot}}(1 - \kappa)}{\kappa + \lambda_{\text{tot}}(1 - \kappa)} = S\left(1 - \frac{\kappa}{\kappa + \lambda_{\text{tot}}(1 - \kappa)}\right)$$
     (Lean 4: `damped_write_global_optimality_identity`, `damped_write_is_optimal_lower_bound`, `achieved_fraction_decreases_with_background_weight`).
   - **Consequence:** Just as in `levers/ACCESS.md`, the more capable the model being modified ($\lambda_{\text{bg}}$ large, $d$ large), the smaller the safe edit fraction $\frac{\kappa}{\kappa + \lambda_{\text{tot}}(1-\kappa)} \approx \frac{2\ln 2 \cdot R}{\lambda_{\text{tot}} d} \to 0$ at fixed knowledge $R$—unless you force the edit anyway and wreck existing capabilities (paying collateral damage $\lambda_{\text{bg}} S \cdot 2^{-2R/d}$).

### Law 2 — Hard-Bottleneck Replacement Loss (Data-Processing Inequality Tax)

If you instead wire $\phi(X)$ as a mandatory representation bottleneck $X \to \phi(X) \to \hat{Y}$:
- Irreducible information loss is $L_{\text{DPI}}(\phi) = I(X; Y \mid \phi(X)) = I(X; Y) - I(\phi(X); Y) \ge 0$.
- Whenever $\phi(x_1) = \phi(x_2)$ for two states with $y(x_1) \neq y(x_2)$, **no** downstream predictor can recover both (Lean 4: `hard_bottleneck_loses_true_distinctions`).
- At tiny sample sizes, a hard bottleneck can look helpful by suppressing estimation variance on the other coordinates—then gets permanently trapped at its DPI floor as $N$ scales (**Sutton's Bitter Lesson**; demonstrated in Exp 3 below).

### Law 3 — Bypassable Side-Channel Wiring / Calibration Overhead (Finite-Sample MDL Tax)

Even if you **avoid Law 1** (never overwrite unknown internal weights) and **avoid Law 2** (append $\phi$ as a bypassable side-channel $[X, \phi]$ alongside raw $X$), attaching $\phi$ through an unknown $p_{\text{adapt}}$-parameter coupling/calibration interface incurs an irreducible estimation variance tax from $N$ samples:
- **Asymptotic MDL / Gauss–Markov threshold:** A bypassable side-channel with $p_{\text{adapt}}$ coupling parameters at noise $\sigma^2$ strictly **hurts** whenever non-redundant bias reduction $\Delta B^2_{\text{non-red}}$ satisfies
  $$\Delta B^2_{\text{non-red}}(\phi \mid \hat{f}_N) \;<\; \frac{p_{\text{adapt}}\,\sigma^2}{N}$$
  (Lean 4: `side_channel_hurts_below_threshold`, `side_channel_helps_above_threshold`).
- **Superlinear finite-sample collateral destabilisation (exact Wishart/OLS law):** In a linear-Gaussian learner that already estimates $d$ base parameters, appending $p$ unregularised side-channel parameters raises expected out-of-sample excess risk from $\sigma^2_{\text{base}}\frac{d}{N - d - 1}$ to $\sigma^2_{\text{new}}\frac{d+p}{N - d - p - 1}$. Even at a bypassable input interface, unregularised adapter width $p$ **multiplies the estimation variance of all $d$ existing parameters** by $\frac{N - d - 1}{N - d - p - 1}$! And in a width-$m$ neural network, appending $p$ input features adds $p \cdot m$ uncalibrated first-layer weights.
- **Deterministic vs. external physical features:** If $\phi = g(X)$ is a deterministic function of $X$ (e.g., linguistic `SVO` tags parsed from text), $I(\phi(X); Y \mid X) = 0$ identically (Lean 4: `deterministic_feature_adds_no_asymptotic_capacity`): its only possible value is finite-sample discovery savings, which shrink as the base learner scales. By contrast, an **external physical prior** $\phi_{\text{ext}}$ (e.g. `TFin3D` in vitro SELEX / 3D PDB structures injected into cellular expression models) carries genuinely non-zero new bits $I(\phi_{\text{ext}}; Y \mid X_{\text{train}}) > 0$—and wins whenever those external bits exceed its calibration interface cost $p_{\text{cal}}\sigma^2 / N$.

---

## Constructive Design Law (Why Self-Abstractors Beat External Feature Injection)

Putting Laws 1–3 together yields an exact architectural recipe—and explains why **self-abstracting circuits** operating *from inside* differ fundamentally from blind external injection:

1. **Eliminate Law 1 (zero blind-write collateral damage):** Never overwrite unknown internal weights with $R \ll d$ bits. Either attach priors at a known bypassable interface, or perform internal rewrites *from inside* where gradient/activation read access supplies $R = \Theta(d)$ bits so orthogonal/residual edits preserve untouched circuits ($\kappa \to 1$).
2. **Eliminate Law 2 (zero DPI floor):** Keep the raw input path bypassable and retain residuals down to the empirical reproducibility ceiling (`P2`).
3. **Minimise Law 3 (minimum calibration interface $p_{\text{cal}}$):** Use a **zero-initialised, low-rank / scalar-calibrated residual side-channel** (`y_hat = f_base(X) + g_cal(phi)` with $p_{\text{cal}} \ll p_{\text{wide}}$), rather than concatenating uncalibrated wide feature expansions into hidden layers. Above a finite sample size $N_0$, any zero-collateral calibrated interface strictly beats even the Bayes-optimal damped blind internal write (Lean 4: `bypassable_calibrated_beats_optimal_blind_write_above_N0`).

---

## Verification: Lean 4 Proofs & Executable Pilot (`pilot.py`)

### 1. Compiler-verified Lean 4.37.1 proofs (`FeatureInjection.lean`)
All **11 theorems** compile cleanly in pure Lean 4.37.1 (`lean feature_injection/FeatureInjection.lean`, zero `sorry`, zero warnings, zero external dependencies).

### 2. Executable Python verification (`python3 feature_injection/pilot.py` → `results.json`)

- **Experiment 1 (Law 1 — Blind Internal Write, $d = 32$, 30 seeds, do-nothing loss = `1.000`):**
  | $\lambda_{\text{bg}}$ | $R$ (bits) | $\kappa_{\text{th}}$ | Forced emp (theory) | Damped emp (theory) |
  |---:|---:|---:|---:|---:|
  | 0 | 0.00 | 0.000 | 1.986 (2.000) | 1.013 (1.000) |
  | 0 | 6.64 | 0.250 | 1.097 (1.000) | 0.825 (0.750) |
  | 0 | 32.00 | 0.750 | 0.270 (0.268) | 0.256 (0.250) |
  | 1 | 6.64 | 0.250 | 1.780 (1.750) | 0.881 (0.857) |
  | 1 | 17.70 | 0.535 | 1.020 (1.001) | 0.649 (0.634) |
  | 5 | 32.00 | 0.750 | 1.454 (1.518) | 0.666 (0.667) |
  | 5 | 64.00 | 0.938 | 0.365 (0.376) | 0.284 (0.286) |

- **Experiment 2 (Law 2 & Law 3 — Newton vs. Linguistics, 30 seeds, $\sigma^2 = 1$, $d_{\text{base}} = 6$):**
  - Linguistics (`100%-true` feature, $\Delta B^2 = 0.05$, $p_{\text{adapt}} = 16$): **hurts** at $N=40$ (`+1.174` vs. exact finite-$N$ theory `+1.053`), $N=80$ (`+0.253` vs. exact `+0.250`), $N=160$ (`+0.087` vs. exact `+0.069`), only crossing over at $N=400$ (`-0.0101` vs. `-0.0077`). Hard bottleneck fails catastrophically (`3.33–5.10` MSE vs. `1.07–1.30` base).
  - Newton (`100%-true` feature, $\Delta B^2 = 0.90$, $p_{\text{cal}} = 1$): **wins dramatically at every $N$** (`-1.032` at $N=40$ vs. exact `-1.027`; `-0.913` at $N=400$ vs. exact `-0.911`).
  - Shuffled null control ($\Delta B^2 = 0$, $p = 1$): exact positive tax (`+0.079` at $N=40$ down to `+0.0054` at $N=400$).

- **Experiment 3 (Nonlinear 2-layer MLP SGD Bitter-Lesson Crossover, 6 seeds, $y = 1.5\,\text{sign}(x_0) + 1.5\,x_1 x_2 + \varepsilon$, DPI floor = `2.34`, noise floor = `0.09`):**
  | Architecture | $N = 80$ Test MSE | $N = 400$ Test MSE | Mechanism demonstrated |
  |---|---:|---:|---|
  | Pure End-to-End MLP | `2.301 ± 0.151` | `0.354 ± 0.014` | Scales past DPI floor |
  | Hard Bottleneck (`phi` only) | `2.347 ± 0.105` | `2.285 ± 0.154` | **Law 2:** permanently trapped at `2.34` DPI floor (`6.5×` worse at $N=400$) |
  | Blind Internal Overwrite | `2.309 ± 0.184` | `0.490 ± 0.072` | **Law 1:** collateral damage degrades learned circuit (`+39%` at $N=400$) |
  | Wide Uncalibrated Side-Channel | `4.484 ± 0.333` | `4.143 ± 0.576` | **Law 3:** $p \cdot m$ uncalibrated weights wreck generalisation (`11.7×` worse at $N=400$) |
  | **Zero-Init Calibrated Residual ($p_{\text{cal}}=1$)** | **`1.382 ± 0.199`** | **`0.182 ± 0.013`** | **Constructive recipe:** beats E2E by ~`2×` at both scales with zero DPI ceiling |

---

## Explicit Boundaries & Falsifiers

1. **What is NOT yet solved here (the remaining deep CS problem):** In deep non-convex SGD, even a $p_{\text{cal}} = 1$ bypassable side-channel can still trigger **gradient capture / shortcut lock-in** if the injected coarse feature dominates early gradients and steers the main trunk into a poorer local minimum before subtle interactions are learned. Notice that in Experiment 3 above, `zero_init_calibrated_res` did *not* suffer shortcut lock-in (it beat E2E 2×), because the residual was additive (`y_hat = MLP(X) + alpha * phi`); testing coupled/multiplicative non-convex shortcut lock-in on larger architectures (`PWM500`, `DREAM`) is an explicit next step in `self-abstracting-networks`.
2. **Falsifier:** If injecting a low-rank, zero-initialised, calibrated external physical prior (`TFin3D`) with genuinely non-redundant out-of-sample bits $I(\phi_{\text{ext}}; Y \mid \hat{f}_N) \gg p_{\text{cal}}/(2N)$ consistently underperforms pure end-to-end baselines at matched compute, then non-convex SGD lock-in dominates the equilibrium information-theoretic terms derived here.

## Reproduce

```bash
lean feature_injection/FeatureInjection.lean
python3 feature_injection/pilot.py
```

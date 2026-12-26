#!/usr/bin/env python3
"""
pilot.py — Executable Verification of the Information-Theoretic Laws of
Feature-Injection Overhead (Pure Python standard library, zero external deps).

Verifies:
  1. Law 1 (Blind Internal Modification / Collateral-Damage Law, 30 seeds):
     Gaussian rate-distortion channel (R bits about d=32 internal coordinates),
     comparing do-nothing, forced full-amplitude write, Bayes-optimal damped write,
     and shuffled null across background capability weights lambda_bg in {0, 1, 5}.
  2. Law 2 & Law 3 (Newton vs. Linguistics, 30 seeds, exact OLS + held-out test):
     Hard bottleneck (DPI loss) vs. wide uncalibrated side-channel (p=16, low signal)
     vs. calibrated Newton/TFin3D prior (p=1, high signal) vs. shuffled null control.
  3. Nonlinear MLP SGD Pilot (10 seeds):
     Tests all 5 architectures (End-to-End, Hard-Bottleneck, Blind Weight Overwrite,
     Wide Uncalibrated Side-Channel, Zero-Init Calibrated Residual) on a nonlinear
     interaction task y = 1.5*sign(x0) + 1.5*(x1*x2) + eps.
"""

import json
import math
import os
import random


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def norm2(a):
    return sum(x * x for x in a)


def solve_linear_system(A, b):
    """Gaussian elimination with partial pivoting (pure Python)."""
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        diag = M[col][col]
        if abs(diag) < 1e-12:
            diag = 1e-12
        for j in range(col, n + 1):
            M[col][j] /= diag
        for r in range(n):
            if r != col:
                f = M[r][col]
                if f != 0.0:
                    for j in range(col, n + 1):
                        M[r][j] -= f * M[col][j]
    return [M[i][n] for i in range(n)]


def fit_ols(X, y, ridge=1e-8):
    """Fit linear regression weights w = (X^T X + ridge I)^(-1) X^T y."""
    p = len(X[0])
    XtX = [[0.0] * p for _ in range(p)]
    Xty = [0.0] * p
    for row, yi in zip(X, y):
        for j in range(p):
            rj = row[j]
            Xty[j] += rj * yi
            for k in range(j, p):
                XtX[j][k] += rj * row[k]
    for j in range(p):
        XtX[j][j] += ridge
        for k in range(j):
            XtX[j][k] = XtX[k][j]
    return solve_linear_system(XtX, Xty)


def mse(X, y, w):
    return sum((dot(row, w) - yi) ** 2 for row, yi in zip(X, y)) / len(y)


# ---------------------------------------------------------------------------
# Experiment 1: Law 1 — Blind Modification & Collateral Damage (Rate-Distortion)
# ---------------------------------------------------------------------------
def run_exp1_blind_write(d=32, n_seeds=30):
    R_list = [0.0, 2.0, 4.0, 6.64, 8.0, 16.0, 17.7, 32.0, 64.0]
    lam_list = [0.0, 1.0, 5.0]
    out = []

    for lam in lam_list:
        for R in R_list:
            kappa_th = 1.0 - 2.0 ** (-2.0 * R / d)
            forced_losses, damped_losses, collat_forced = [], [], []
            for seed in range(n_seeds):
                rng = random.Random(1000 + int(lam * 100) + int(R * 10) + seed)
                # Unknown true internal direction u* ~ N(0, (1/d) I_d), E||u*||^2 = 1
                u_star = [rng.gauss(0.0, 1.0 / math.sqrt(d)) for _ in range(d)]
                S_emp = norm2(u_star)
                if R == 0.0:
                    # Shuffled / zero-knowledge random unit direction
                    z = [rng.gauss(0.0, 1.0) for _ in range(d)]
                    zn = math.sqrt(norm2(z))
                    u_dir = [v / zn for v in z]
                    # Make sign random (expected alignment 0)
                    c_emp = dot(u_star, u_dir) / math.sqrt(S_emp)
                    # Note: with R=0 bits, optimal damped write is alpha=0
                    alpha_opt = 0.0
                    u_hat = [0.0] * d
                else:
                    # Ideal Gaussian channel with mutual info R bits:
                    # Y = u_star + e, Var(e_j) = (1/d) * (1 - kappa) / kappa
                    # MMSE estimate u_hat = kappa * Y satisfies E||u_hat||^2 = kappa,
                    # E||u_star - u_hat||^2 = 1 - kappa
                    noise_sd = math.sqrt((1.0 - kappa_th) / (d * kappa_th))
                    y_ch = [u + rng.gauss(0.0, noise_sd) for u in u_star]
                    u_hat = [kappa_th * y for y in y_ch]
                    un = math.sqrt(norm2(u_hat))
                    u_dir = [v / un for v in u_hat]
                    c_emp = dot(u_star, u_dir) / math.sqrt(S_emp)

                # Forced full-amplitude write: Delta = sqrt(S_emp) * u_dir (knowing true feature norm)
                delta_f = [math.sqrt(S_emp) * v for v in u_dir]
                # Decompose Delta into parallel to u_star and orthogonal (collateral)
                proj_f = dot(delta_f, u_star) / S_emp
                delta_f_perp = [df - proj_f * us for df, us in zip(delta_f, u_star)]
                target_err_f = (math.sqrt(S_emp) - dot(delta_f, u_star) / math.sqrt(S_emp)) ** 2
                col_f = lam * norm2(delta_f_perp)
                # Note: target_err_f + norm2(delta_f_perp) = ||u_star - delta_f||^2;
                # to cleanly match L(alpha) = (sqrt(S) - alpha*c)^2 + lam*alpha^2*(1-c^2),
                # use target error on u_star direction + (1 + lam) on orthogonal? Wait:
                # In the weight-error model ||u* - Delta||^2 + lam*||Delta_perp||^2:
                #   ||u* - Delta||^2 = (sqrt(S) - alpha*c)^2 + alpha^2*(1-c^2)
                # Here we measure BOTH:
                #   (a) pure target-vector L2 error ||u* - Delta||^2 (which equals 2S(1-c) for alpha=sqrt(S))
                #   (b) background collateral damage lam * ||Delta_perp||^2
                # Notice when lam_eff = 1 + lam (1 from target-task orthogonal noise + lam from other tasks),
                # let's report exact L_theory = (sqrt(S) - alpha*c)^2 + (1 + lam)*alpha^2*(1-c^2)
                # Wait: check! In Theorem 3, target error for a 1D feature along u* is
                #   E[(<u* - Delta, z>)^2] = ||u* - Delta||^2 = (sqrt(S) - alpha*c)^2 + alpha^2*(1-c^2)
                #   = S - 2*sqrt(S)*alpha*c + alpha^2!
                #   For alpha = sqrt(S): 2*S*(1 - c)! (Exact match to Theorem 1!)
                #   And adding OTHER background tasks with weight lam_bg adds lam_bg * alpha^2 * (1 - c^2)!
                #   Total loss = ||u* - Delta||^2 + lam * ||Delta_perp||^2!
                #   Let's check optimal alpha for TOTAL loss (including target-task orthogonal term!):
                #   L_total(alpha) = (sqrt(S) - alpha*c)^2 + (1 + lam)*alpha^2*(1-c^2)
                #                  = S - 2*sqrt(S)*alpha*c + alpha^2*(1 + lam*(1-c^2))
                #   Minimiser: alpha* = sqrt(S)*c / (1 + lam*(1-c^2)),
                #   Minimum loss: L*(alpha*) = S * (1 - c^2 + lam*(1-c^2)) / (1 + lam*(1-c^2))
                #                            = S * (1 + lam)*(1-c^2) / (c^2 + (1 + lam)*(1-c^2))!!
                #   THAT MATCHES THEOREM 4-6 EXACTLY WITH lam_total = 1 + lam_bg!
                L_forced = norm2([us - df for us, df in zip(u_star, delta_f)]) + lam * norm2(delta_f_perp)
                collat_forced.append(lam * norm2(delta_f_perp))

                # Optimal Bayes-damped write using channel rate kappa_th (does not peek at u_star!)
                if R == 0.0:
                    delta_d = [0.0] * d
                else:
                    lam_tot = 1.0 + lam
                    scale = 1.0 / (kappa_th + lam_tot * (1.0 - kappa_th))
                    delta_d = [scale * uh for uh in u_hat]
                proj_d = dot(delta_d, u_star) / S_emp
                delta_d_perp = [dd - proj_d * us for dd, us in zip(delta_d, u_star)]
                L_damped = norm2([us - dd for us, dd in zip(u_star, delta_d)]) + lam * norm2(delta_d_perp)

                forced_losses.append(L_forced)
                damped_losses.append(L_damped)

            lam_tot = 1.0 + lam
            # Theoretical expectations (using E[S_emp] = 1, E[c^2] = kappa_th):
            # Forced: 2*(1 - sqrt(kappa)) + lam*(1 - kappa)
            L_forced_th = 2.0 * (1.0 - math.sqrt(kappa_th)) + lam * (1.0 - kappa_th)
            # Damped: lam_tot*(1 - kappa) / (kappa + lam_tot*(1 - kappa))
            L_damped_th = (lam_tot * (1.0 - kappa_th)) / (kappa_th + lam_tot * (1.0 - kappa_th))
            out.append({
                "lam_bg": lam,
                "R_bits": R,
                "kappa_theory": round(kappa_th, 4),
                "forced_emp": round(sum(forced_losses) / len(forced_losses), 4),
                "forced_theory": round(L_forced_th, 4),
                "damped_emp": round(sum(damped_losses) / len(damped_losses), 4),
                "damped_theory": round(L_damped_th, 4),
                "collat_forced_emp": round(sum(collat_forced) / len(collat_forced), 4),
            })
    return out


# ---------------------------------------------------------------------------
# Experiment 2: Law 2 & Law 3 — Newton vs. Linguistics Side-Channel Threshold
# ---------------------------------------------------------------------------
def run_exp2_side_channel(n_seeds=30):
    # Base task has d_base=6 orthogonal features; true y = w_base . x + w_extra . phi_true + eps
    # Noise sigma^2 = 1.0.
    # Regime A (Linguistics): 100%-true feature phi_ling explains small non-redundant DeltaB2 = 0.05,
    #                         injected through a wide p_adapt = 16 interface (1 true dir + 15 orthogonal
    #                         context/interaction coupling dims that must be learned from N samples).
    # Regime B (Newton):      100%-true physical feature phi_newton explains DeltaB2 = 0.90,
    #                         injected through p_cal = 1 calibrated scalar parameter.
    # Regime C (Null):        Shuffled phi_newton (DeltaB2 = 0.0, p = 1).
    d_base = 6
    sigma = 1.0
    N_list = [40, 80, 160, 400]
    N_test = 1500
    results = []

    for N in N_list:
        errs = {"base": [], "ling_bottleneck": [], "ling_side": [], "newton_side": [], "null_side": []}
        for seed in range(n_seeds):
            rng = random.Random(5000 + N * 100 + seed)
            w_base = [0.6] * d_base  # explains 6 * 0.36 = 2.16 variance

            def sample_dataset(n, delta_b2, p_adapt, shuffle_phi=False):
                X_b, X_s, X_bn, ys = [], [], [], []
                s_extra = math.sqrt(delta_b2)
                phis = [rng.gauss(0.0, 1.0) for _ in range(n)]
                phis_obs = phis[:]
                if shuffle_phi:
                    rng.shuffle(phis_obs)
                for i in range(n):
                    xb = [rng.gauss(0.0, 1.0) for _ in range(d_base)]
                    phi_true = phis[i]
                    phi_in = phis_obs[i]
                    # Extra adapter features (e.g. context-specific interaction/basis dims)
                    extra = [phi_in] + [rng.gauss(0.0, 1.0) for _ in range(p_adapt - 1)]
                    y = dot(w_base, xb) + s_extra * phi_true + rng.gauss(0.0, sigma)
                    X_b.append(xb)
                    X_s.append(xb + extra)
                    X_bn.append(extra)
                    ys.append(y)
                return X_b, X_s, X_bn, ys

            # Linguistics regime: DeltaB2 = 0.05, p_adapt = 16
            Xb_tr, Xs_tr, Xbn_tr, y_tr = sample_dataset(N, 0.05, 16)
            Xb_te, Xs_te, Xbn_te, y_te = sample_dataset(N_test, 0.05, 16)
            wb = fit_ols(Xb_tr, y_tr)
            ws = fit_ols(Xs_tr, y_tr)
            wbn = fit_ols(Xbn_tr, y_tr)
            errs["base"].append(mse(Xb_te, y_te, wb))
            errs["ling_side"].append(mse(Xs_te, y_te, ws))
            errs["ling_bottleneck"].append(mse(Xbn_te, y_te, wbn))

            # Newton regime: DeltaB2 = 0.90, p_cal = 1
            Xb_tr2, Xs_tr2, _, y_tr2 = sample_dataset(N, 0.90, 1)
            Xb_te2, Xs_te2, _, y_te2 = sample_dataset(N_test, 0.90, 1)
            wb2 = fit_ols(Xb_tr2, y_tr2)
            ws2 = fit_ols(Xs_tr2, y_tr2)
            # Store difference relative to matched base for Newton and Null
            errs["newton_side"].append(mse(Xs_te2, y_te2, ws2) - mse(Xb_te2, y_te2, wb2))

            # Shuffled null: DeltaB2 = 0.0 (shuffled phi), p = 1
            Xb_tr3, Xs_tr3, _, y_tr3 = sample_dataset(N, 0.90, 1, shuffle_phi=True)
            Xb_te3, Xs_te3, _, y_te3 = sample_dataset(N_test, 0.90, 1, shuffle_phi=True)
            wb3 = fit_ols(Xb_tr3, y_tr3)
            ws3 = fit_ols(Xs_tr3, y_tr3)
            errs["null_side"].append(mse(Xs_te3, y_te3, ws3) - mse(Xb_te3, y_te3, wb3))

        mean = lambda xs: sum(xs) / len(xs)
        ling_delta_emp = mean(errs["ling_side"]) - mean(errs["base"])
        # Exact finite-N Gaussian OLS excess risk: E[Test MSE] = sigma_eff^2 * (1 + p_tot/(N - p_tot - 1))
        def ols_exact_mse(sig2_eff, p_tot, n_tr):
            return sig2_eff * (1.0 + p_tot / (n_tr - p_tot - 1.0))
        ling_delta_exact = ols_exact_mse(1.0, d_base + 16, N) - ols_exact_mse(1.05, d_base, N)
        ling_delta_asymp = 16.0 * sigma * sigma / N - 0.05
        newton_delta_exact = ols_exact_mse(1.0, d_base + 1, N) - ols_exact_mse(1.90, d_base, N)
        newton_delta_asymp = 1.0 * sigma * sigma / N - 0.90
        null_delta_exact = ols_exact_mse(1.90, d_base + 1, N) - ols_exact_mse(1.90, d_base, N)
        results.append({
            "N": N,
            "ling_bottleneck_mse": round(mean(errs["ling_bottleneck"]), 4),
            "base_mse": round(mean(errs["base"]), 4),
            "ling_delta_emp": round(ling_delta_emp, 4),
            "ling_delta_exact_finiteN": round(ling_delta_exact, 4),
            "ling_delta_asymp": round(ling_delta_asymp, 4),
            "newton_delta_emp": round(mean(errs["newton_side"]), 4),
            "newton_delta_exact_finiteN": round(newton_delta_exact, 4),
            "newton_delta_asymp": round(newton_delta_asymp, 4),
            "null_delta_emp": round(mean(errs["null_side"]), 4),
            "null_delta_exact_finiteN": round(null_delta_exact, 4),
        })
    return results


# ---------------------------------------------------------------------------
# Experiment 3: Nonlinear 2-Layer MLP SGD Pilot (small-N vs scaled-N crossover)
# ---------------------------------------------------------------------------
def train_and_eval_mlp(X_tr, y_tr, X_te, y_te, phi_tr=None, phi_te=None,
                       hidden=16, epochs=220, lr=0.05, momentum=0.8, seed=0,
                       blind_overwrite=False, zero_init_res=False):
    rng = random.Random(seed)
    d_in = len(X_tr[0])
    scale = 1.0 / math.sqrt(d_in)
    W1 = [[rng.gauss(0.0, scale) for _ in range(d_in)] for _ in range(hidden)]
    b1 = [0.0] * hidden
    w2 = [rng.gauss(0.0, 1.0 / math.sqrt(hidden)) for _ in range(hidden)]
    b2 = 0.0
    alpha = 0.0  # zero-init calibrated residual scalar

    vW1 = [[0.0] * d_in for _ in range(hidden)]
    vb1 = [0.0] * hidden
    vw2 = [0.0] * hidden
    vb2 = 0.0
    v_alpha = 0.0

    n = len(X_tr)
    for ep in range(epochs):
        gW1 = [[0.0] * d_in for _ in range(hidden)]
        gb1 = [0.0] * hidden
        gw2 = [0.0] * hidden
        gb2 = 0.0
        g_alpha = 0.0
        for i in range(n):
            xi = X_tr[i]
            h = [math.tanh(dot(W1[j], xi) + b1[j]) for j in range(hidden)]
            pred = dot(w2, h) + b2 + (alpha * phi_tr[i] if zero_init_res else 0.0)
            err = 2.0 * (pred - y_tr[i]) / n
            gb2 += err
            if zero_init_res:
                g_alpha += err * phi_tr[i]
            for j in range(hidden):
                gw2[j] += err * h[j]
                dh = err * w2[j] * (1.0 - h[j] * h[j])
                gb1[j] += dh
                for k in range(d_in):
                    gW1[j][k] += dh * xi[k]
        vb2 = momentum * vb2 + gb2
        b2 -= lr * vb2
        if zero_init_res:
            v_alpha = momentum * v_alpha + g_alpha
            alpha -= lr * v_alpha
        for j in range(hidden):
            vw2[j] = momentum * vw2[j] + gw2[j]
            w2[j] -= lr * vw2[j]
            vb1[j] = momentum * vb1[j] + gb1[j]
            b1[j] -= lr * vb1[j]
            for k in range(d_in):
                vW1[j][k] = momentum * vW1[j][k] + gW1[j][k]
                W1[j][k] -= lr * vW1[j][k]

        # Simulate blind internal write late in training (overwriting 25% of hidden units blindly)
        if blind_overwrite and ep == int(0.85 * epochs):
            for j in range(hidden // 4):
                W1[j] = [rng.gauss(0.0, 1.0) for _ in range(d_in)]
                w2[j] = rng.gauss(0.0, 1.0)

    tot = 0.0
    for i in range(len(X_te)):
        xi = X_te[i]
        h = [math.tanh(dot(W1[j], xi) + b1[j]) for j in range(hidden)]
        pred = dot(w2, h) + b2 + (alpha * phi_te[i] if zero_init_res else 0.0)
        tot += (pred - y_te[i]) ** 2
    return tot / len(X_te)


def run_exp3_mlp_pilot(n_seeds=6):
    d_in = 6
    N_te = 400
    all_regimes = {}
    for N_tr, epochs in [(80, 160), (400, 260)]:
        methods = {
            "e2e_baseline": [],
            "hard_bottleneck_L2": [],
            "blind_overwrite_L1": [],
            "wide_uncalibrated_side_L3": [],
            "zero_init_calibrated_res": [],
        }
        for s in range(n_seeds):
            rng = random.Random(9000 + N_tr * 10 + s)

            def make_data(n):
                X, phi, y = [], [], []
                for _ in range(n):
                    x = [rng.gauss(0.0, 1.0) for _ in range(d_in)]
                    p = 1.0 if x[0] >= 0.0 else -1.0  # 100%-true coarse feature
                    yi = 1.5 * p + 1.5 * (x[1] * x[2]) + rng.gauss(0.0, 0.3)
                    X.append(x)
                    phi.append(p)
                    y.append(yi)
                return X, phi, y

            X_tr, phi_tr, y_tr = make_data(N_tr)
            X_te, phi_te, y_te = make_data(N_te)

            methods["e2e_baseline"].append(
                train_and_eval_mlp(X_tr, y_tr, X_te, y_te, epochs=epochs, seed=100 + s)
            )
            methods["hard_bottleneck_L2"].append(
                train_and_eval_mlp([[p] for p in phi_tr], y_tr, [[p] for p in phi_te], y_te,
                                   epochs=epochs, seed=100 + s)
            )
            methods["blind_overwrite_L1"].append(
                train_and_eval_mlp(X_tr, y_tr, X_te, y_te, epochs=epochs, seed=100 + s,
                                   blind_overwrite=True)
            )
            rng_w = random.Random(7700 + N_tr * 10 + s)
            X_tr_w = [x + [p] + [rng_w.gauss(0.0, 1.0) for _ in range(15)] for x, p in zip(X_tr, phi_tr)]
            X_te_w = [x + [p] + [rng_w.gauss(0.0, 1.0) for _ in range(15)] for x, p in zip(X_te, phi_te)]
            methods["wide_uncalibrated_side_L3"].append(
                train_and_eval_mlp(X_tr_w, y_tr, X_te_w, y_te, epochs=epochs, seed=100 + s)
            )
            methods["zero_init_calibrated_res"].append(
                train_and_eval_mlp(X_tr, y_tr, X_te, y_te, phi_tr=phi_tr, phi_te=phi_te,
                                   epochs=epochs, seed=100 + s, zero_init_res=True)
            )

        summary = {}
        for k, vals in methods.items():
            m = sum(vals) / len(vals)
            se = math.sqrt(sum((v - m) ** 2 for v in vals) / (len(vals) * (len(vals) - 1)))
            summary[k] = {"mean_test_mse": round(m, 4), "se": round(se, 4)}
        all_regimes[f"N_{N_tr}"] = summary
    return all_regimes


def main():
    exp1 = run_exp1_blind_write()
    exp2 = run_exp2_side_channel()
    exp3 = run_exp3_mlp_pilot()
    payload = {
        "exp1_blind_write_d32_30seeds": exp1,
        "exp2_side_channel_30seeds": exp2,
        "exp3_mlp_sgd_6seeds_crossover": exp3,
    }
    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")
    with open(out_path, "w") as f:
        json.dump(payload, f, indent=2)

    print("=== EXP 1: Law 1 Blind Internal Write (d=32, 30 seeds, do-nothing=1.000) ===")
    for row in exp1:
        if row["R_bits"] in (0.0, 4.0, 6.64, 16.0, 17.7, 32.0, 64.0):
            print(f"  lam={row['lam_bg']:.0f} R={row['R_bits']:5.2f} kap={row['kappa_theory']:.3f} | "
                  f"forced={row['forced_emp']:.3f} (th {row['forced_theory']:.3f}) | "
                  f"damped={row['damped_emp']:.3f} (th {row['damped_theory']:.3f})")

    print("\n=== EXP 2: Law 2 & Law 3 Newton vs. Linguistics (30 seeds, sigma^2=1) ===")
    for row in exp2:
        print(f"  N={row['N']:3d} | bottleneck={row['ling_bottleneck_mse']:.3f} (base={row['base_mse']:.3f}) | "
              f"ling_dRisk={row['ling_delta_emp']:+.4f} (exact {row['ling_delta_exact_finiteN']:+.4f}, asymp {row['ling_delta_asymp']:+.4f}) | "
              f"newton={row['newton_delta_emp']:+.4f} (exact {row['newton_delta_exact_finiteN']:+.4f}) | "
              f"null={row['null_delta_emp']:+.4f} (exact {row['null_delta_exact_finiteN']:+.4f})")

    print("\n=== EXP 3: Nonlinear MLP SGD Bitter-Lesson Crossover (6 seeds, DPI floor=2.34, noise floor=0.09) ===")
    for reg, summary in exp3.items():
        print(f"  -- {reg} --")
        for k, v in summary.items():
            print(f"    {k:28s}: MSE = {v['mean_test_mse']:.4f} +/- {v['se']:.4f}")


if __name__ == "__main__":
    main()

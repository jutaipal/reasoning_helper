#!/usr/bin/env python3
"""
Toy demonstration of Optimal Active Learning ("Wide -> Think -> Wide")
on a compressible X-dimensional system (X = 20, k = 3) with interactions,
plus the R-cycle budget-vs-time table showing:
  1. When R = 4 cycles is better than R = 2 (tighter budget for target N).
  2. Why an unbalanced wedge is NEVER optimal for any R.

Pure Python standard library (zero external dependencies).
"""

import math
import random
from itertools import product


def true_mechanism(x: list[int]) -> int:
    """
    Compressible nonlinear mechanism in X = 20 dimensions depending ONLY on
    k = 3 variables (indices 2, 7, 15) purely through interactions:
        f(x) = x[2]*x[7] + x[7]*x[15] + x[2]*x[15] - 2*x[2]*x[7]*x[15]
    Note: At the baseline x = 0 and at EVERY 1-variable (OFAT) perturbation,
    f(x) = 0!
    """
    a, b, c = x[2], x[7], x[15]
    return a * b + b * c + a * c - 2 * a * b * c


def run_compressible_demo(X: int = 20, k: int = 3, B1: int = 128, n_seeds: int = 100) -> None:
    true_active = sorted([2, 7, 15])

    print("=" * 72)
    print(f"PART A: Compressible system (ambient X = {X}, intrinsic k = {k})")
    print("=" * 72)

    # 1. 1-cycle "do all"
    do_all_budget = 2 ** X
    print(f"1) 1-cycle 'Do All':")
    print(f"   Cycles = 1 | Budget = {do_all_budget:,} experiments (impractical)\n")

    # 2. Narrow OFAT / concept wedge around baseline 0
    ofat_inputs = [[0] * X] + [[1 if j == i else 0 for j in range(X)] for i in range(X)]
    ofat_outputs = [true_mechanism(x) for x in ofat_inputs]
    ofat_nonzero = sum(1 for y in ofat_outputs if y != 0)
    print(f"2) Narrow OFAT / concept wedge (1 variable at a time):")
    print(f"   Cycles = {len(ofat_inputs)} | Budget = {len(ofat_inputs)} experiments")
    print(f"   Nonzero responses observed = {ofat_nonzero}/{len(ofat_outputs)} -> 0% interaction recovery!\n")

    # 3. 2-cycle Optimal Active Learning ("Wide -> Think -> Wide") across n_seeds
    exact_recoveries = 0
    total_acc = 0.0
    for seed in range(n_seeds):
        rng = random.Random(seed)
        c1_inputs = [[rng.randint(0, 1) for _ in range(X)] for _ in range(B1)]
        c1_outputs = [true_mechanism(x) for x in c1_inputs]

        # Think: score each variable by |E[y | x_j = 1] - E[y | x_j = 0]|
        scores = []
        for j in range(X):
            y1 = [y for x, y in zip(c1_inputs, c1_outputs) if x[j] == 1]
            y0 = [y for x, y in zip(c1_inputs, c1_outputs) if x[j] == 0]
            mean1 = sum(y1) / len(y1) if y1 else 0.0
            mean0 = sum(y0) / len(y0) if y0 else 0.0
            scores.append((abs(mean1 - mean0), j))
        scores.sort(reverse=True)
        discovered = sorted(j for _, j in scores[:k])
        if discovered == true_active:
            exact_recoveries += 1

        # Cycle 2: full-width exhaustive mapping of the compressed k-dim subspace (2^k = 8)
        lookup = {}
        for bits in product([0, 1], repeat=k):
            x = [0] * X
            for idx, val in zip(discovered, bits):
                x[idx] = val
            lookup[bits] = true_mechanism(x)

        # Evaluate exact predictive accuracy on 1,000 unseen random states in {0,1}^X
        n_test = 1_000
        correct = sum(
            1
            for _ in range(n_test)
            for x in [[rng.randint(0, 1) for _ in range(X)]]
            if lookup[tuple(x[idx] for idx in discovered)] == true_mechanism(x)
        )
        total_acc += correct / n_test

    total_budget = B1 + (2 ** k)
    print(f"3) 2-cycle Optimal Active Learning (Wide -> Think -> Wide, {n_seeds} seeds):")
    print(f"   Cycle 1: {B1} full-width random perturbations across all {X} dims")
    print(f"   Cycle 2: {2 ** k} parallel experiments on discovered {k}-dim subspace")
    print(f"   Cycles = 2 | Total Budget = {total_budget} experiments ({do_all_budget / total_budget:,.0f}x cheaper than Do All)")
    print(f"   Exact active-set recovery = {exact_recoveries}/{n_seeds} ({100.0 * exact_recoveries / n_seeds:.0f}%)")
    print(f"   Mean out-of-sample predictive accuracy = {100.0 * total_acc / n_seeds:.2f}%\n")


def balanced_capacity(B: int, R: int) -> tuple[list[int], int]:
    """Balanced full-width split of budget B across R cycles and its product prod(w_t + 1)."""
    q, rem = divmod(B, R)
    widths = [q + 1] * rem + [q] * (R - rem)
    cap = math.prod(w + 1 for w in widths)
    return widths, cap


def run_rcycle_and_wedge_demo(B: int = 20) -> None:
    print("=" * 72)
    print(f"PART B: Choosing R (e.g. R = 2 vs R = 4) and why a wedge is NEVER optimal (B = {B})")
    print("=" * 72)
    print("Optimal balanced capacity prod(w_t + 1) across cycle counts R:")
    for R in [1, 2, 3, 4, 5, 10, 20]:
        widths, cap = balanced_capacity(B, R)
        print(f"   R = {R:2d} cycles | widths = {str(widths):<26s} | max solvable N = {cap:>10,}")

    print("\nHow to tell R = 2 vs R = 4 (at B = 20):")
    print("   - If target space N = 100   -> R = 2 (capacity 121) is cycle-optimal.")
    print("   - If target space N = 1,000 -> R = 2 fails (max 121); R = 4 (capacity 1,296) is cycle-optimal!\n")

    print(f"Comparing R = 4 schedules at the EXACT same budget B = {B} and cycles R = 4:")
    schedules = [
        ("Balanced full-width", [5, 5, 5, 5]),
        ("Mild wedge",          [2, 4, 6, 8]),
        ("Growing wedge",       [1, 3, 6, 10]),
        ("Steep Popper wedge",  [1, 1, 2, 16]),
    ]
    for name, w in schedules:
        assert sum(w) == B and len(w) == 4
        cap = math.prod(x + 1 for x in w)
        print(f"   {name:<22s} {str(w):<16s} -> capacity = {cap:>5,}")


if __name__ == "__main__":
    run_compressible_demo()
    run_rcycle_and_wedge_demo()

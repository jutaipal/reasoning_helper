"""Check every answer in logic.tsv by listing all possibilities."""
from itertools import product

n = 4
A, B, C, D = range(n)


def follows(rule, goal):
    """True if goal holds in every love relation on 4 people that satisfies the rule and has Anne love Beth."""
    for bits in product((0, 1), repeat=n * n):
        r = [bits[i * n:i * n + n] for i in range(n)]
        if r[A][B] and rule(r) and not goal(r):
            return False
    return True


P = range(n)
print("L1, L2", follows(lambda r: all(r[x][y] for y in P if any(r[y]) for x in P), lambda r: r[C][D]))
print("L3", follows(lambda r: all(r[x][y] for y in P if any(r[z][y] for z in P) for x in P), lambda r: r[C][D]))
print("L4", follows(lambda r: not any(r[x][y] for y in P if any(r[y]) for x in P), lambda r: not r[C][D]))
print("L5 values of ace", {a for k, a in product((0, 1), repeat=2) if ((not k) or a) + (k or a) == 1})
print("L6 values of ace", {a for k, a, q, j, t in product((0, 1), repeat=5) if (k or a) + (q or a) + (j or t) == 1})
print("L7", all((1 and not m) or (m and not 0) for m in (0, 1)))
print("L8 (June, Kate)", {(j, k) for j, c, k in product((0, 1), repeat=3) if j != c and c != k})

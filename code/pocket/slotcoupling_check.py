"""Sanity checks for PROOF-SLOTCOUPLING.md (2026-12-20). NOT part of the proof; controls only.

S-a  Path check: simulate the slot coupling (Chen-Sakai Lemma 4 slots + our matched filling) for random
     inputs/starts/draws; count positions where the two output strings differ; must be <= d(s,s') always.
     Also check each copy's composition update equals the grabbag rule z + e_x - e_y.
S-b  Exact information check: K = 2, M = 2, 3, n = 1..7, inputs i.i.d. uniform and a Markov input law;
     compute I(X^n;Y^n | S0 = s) exactly (floats, small n) for every start; check
     max_s I - min_s I <= max_{s,s'} d(s,s') * log2(1 + n(K-1)).
S-c  Negative control: the same check with feedback-dependent inputs is NOT claimed; we show the path
     bound can fail for a feedback encoder (inputs copy the last output), so the lemma's no-feedback
     hypothesis is load-bearing.
"""
import random, itertools, math

def compositions(M, K):
    if K == 1:
        yield (M,); return
    for i in range(M + 1):
        for rest in compositions(M - i, K - 1):
            yield (i,) + rest

def dist(s, t):
    return sum(abs(a - b) for a, b in zip(s, t)) // 2

def fill(s, t, K):
    """slot contents for the two copies: matched colours first, then the leftovers."""
    m = [min(a, b) for a, b in zip(s, t)]
    A = [c for c in range(K) for _ in range(m[c])]
    B = list(A)
    A += [c for c in range(K) for _ in range(s[c] - m[c])]
    B += [c for c in range(K) for _ in range(t[c] - m[c])]
    return A, B

def comp(slots, K):
    z = [0] * K
    for c in slots: z[c] += 1
    return tuple(z)

def run_pair(s, t, K, M, xs, kappas, feedback=False):
    A, B = fill(s, t, K)
    ya, yb = [], []
    za, zb = comp(A, K), comp(B, K)
    for i, k in enumerate(kappas):
        xa = xs[i] if not feedback or i == 0 else ya[-1]
        xb = xs[i] if not feedback or i == 0 else yb[-1]
        for slots, x, ys in ((A, xa, ya), (B, xb, yb)):
            if k == 0:
                ys.append(x)
            else:
                ys.append(slots[k - 1]); slots[k - 1] = x
        # composition rule check
        for slots, z, x, ys in ((A, za, xa, ya), (B, zb, xb, yb)):
            zz = list(z); zz[x] += 1; zz[ys[-1]] -= 1
            assert tuple(zz) == comp(slots, K)
        za, zb = comp(A, K), comp(B, K)
    return sum(a != b for a, b in zip(ya, yb))

def s_a(trials=200000, seed=1):
    rng = random.Random(seed)
    worst = 0
    for _ in range(trials):
        K = rng.randint(2, 4); M = rng.randint(1, 6); n = rng.randint(1, 40)
        S = list(compositions(M, K))
        s, t = rng.choice(S), rng.choice(S)
        xs = [rng.randrange(K) for _ in range(n)]
        ks = [rng.randrange(M + 1) for _ in range(n)]
        diff = run_pair(s, t, K, M, xs, ks)
        assert diff <= dist(s, t), (s, t, diff)
        worst = max(worst, diff - dist(s, t))
    print(f"S-a {trials} random coupled paths (K 2..4, M 1..6, n 1..40): diff <= d(s,s') always; "
          f"max(diff - d) = {worst}; composition rule PASS")

def chan_prob(M, K, s, xs, ys):
    z = list(s); p = 1.0
    for x, y in zip(xs, ys):
        w = (z[y] + (1 if x == y else 0)) / (M + 1)
        if w == 0: return 0.0
        p *= w; z[x] += 1; z[y] -= 1
    return p

def info(M, K, s, n, px):
    xs_all = list(itertools.product(range(K), repeat=n))
    py = {}
    I = 0.0
    rows = []
    for xs in xs_all:
        q = px(xs)
        if q == 0: continue
        row = {}
        for ys in xs_all:
            p = chan_prob(M, K, s, xs, ys)
            if p > 0:
                row[ys] = p; py[ys] = py.get(ys, 0.0) + q * p
        rows.append((q, row))
    for q, row in rows:
        for ys, p in row.items():
            I += q * p * math.log2(p / py[ys])
    return I

def s_b():
    K = 2
    def iid(xs): return 0.5 ** len(xs)
    def markov(xs):  # flip prob 3/14 (the M=2 headline source shape), start uniform
        p = 0.5
        for a, b in zip(xs, xs[1:]): p *= (3/14 if a != b else 11/14)
        return p
    for M in (2, 3):
        S = list(compositions(M, K)); D = max(dist(a, b) for a in S for b in S)
        for name, px in (("iid", iid), ("markov3/14", markov)):
            for n in range(1, 8):
                Is = [info(M, K, s, n, px) for s in S]
                spread = max(Is) - min(Is); bound = D * math.log2(1 + n * (K - 1))
                assert spread <= bound + 1e-12
                if n in (1, 4, 7):
                    print(f"S-b M={M} {name:10s} n={n}: I by start {['%.5f' % v for v in Is]}  "
                          f"spread {spread:.5f} <= bound {bound:.4f}")
    print("S-b PASS (all M in {2,3}, both laws, n = 1..7)")

def s_c():
    # feedback encoder: x_t = y_{t-1}; look for a path with diff > d
    rng = random.Random(7); K = 2; M = 2
    S = list(compositions(M, K)); found = None
    for _ in range(20000):
        s, t = rng.choice(S), rng.choice(S); n = 12
        xs = [rng.randrange(K) for _ in range(n)]; ks = [rng.randrange(M + 1) for _ in range(n)]
        diff = run_pair(s, t, K, M, xs, ks, feedback=True)
        if diff > dist(s, t): found = (s, t, diff); break
    print(f"S-c feedback negative control: path with diff > d(s,s') found: {found}")
    assert found is not None

if __name__ == "__main__":
    s_a(); s_b(); s_c(); print("ALL SANITY CHECKS PASS")

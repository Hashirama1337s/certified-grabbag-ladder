# check_pocket_v2.py - exact checks of the Pocket Lemma (v2, per REFEREE-POCKET.md item 6).
# No bare asserts: every check counts failures and the script exits 1 on any failure.
# A: law equality (Q, Y^n), composite vs (M+1)-bag, J=3 messages, random feedback encoders.
# B: the derandomised codes C_u built literally (encoder sees Y', recomputes Y = G_u(Y')),
#    mixed over U ~ Ber(1/(M+2))^n, joint law (Q,Y^n) and error identity
#    E_U Pe_M(s;C_U) = Pe_{M+1}(s+e_h0) with a random decoder.
# NEG: three negative controls that MUST be detected in every case:
#    coin 1/(M+1); wrong target state s+e_{h'} (h' != h0); encoder fed raw Y' with no G_u.
# C: timing-only identity: Y'^n is a function of (Y^n, U^n, final pocket h_n).
import itertools, random, sys
from fractions import Fraction as F

FAILS = []
def check(cond, msg):
    if not cond:
        FAILS.append(msg)

def states(M, K):
    return [s for s in itertools.product(range(M + 1), repeat=K) if sum(s) == M]

def bag_law(M, K, s0, enc, n, J):
    """exact joint law of (q, y^n) on the M-bag, Q uniform on J, enc(q,t,y^{t-1})"""
    out = {}
    for q in range(J):
        stack = [(tuple(s0), (), F(1, J))]
        while stack:
            s, ys, p = stack.pop()
            t = len(ys)
            if t == n:
                out[(q, ys)] = out.get((q, ys), 0) + p; continue
            z = list(s); z[enc(q, t, ys)] += 1
            for i in range(K):
                if z[i]:
                    z2 = list(z); z2[i] -= 1
                    stack.append((tuple(z2), ys + (i,), p * F(z[i], M + 1)))
    return out

def G(u, yp, h0):
    """pocket post-processor: coins u, raw outputs yp -> (y, final pocket)"""
    h, y = h0, []
    for b, v in zip(u, yp):
        if b: y.append(h); h = v
        else: y.append(v)
    return tuple(y), h

def composite_law(M, K, s0, h0, enc, n, J, c):
    """coins random with P(heads)=c, encoder sees post-processed Y"""
    out = {}
    for q in range(J):
        stack = [(tuple(s0), h0, (), F(1, J))]
        while stack:
            s, h, ys, p = stack.pop()
            t = len(ys)
            if t == n:
                out[(q, ys)] = out.get((q, ys), 0) + p; continue
            z = list(s); z[enc(q, t, ys)] += 1
            for yp in range(K):
                if z[yp]:
                    z2 = list(z); z2[yp] -= 1
                    w = p * F(z[yp], M + 1)
                    stack.append((tuple(z2), h, ys + (yp,), w * (1 - c)))
                    stack.append((tuple(z2), yp, ys + (h,), w * c))
    return out

def derand_law(M, K, s0, h0, enc, n, J, raw=False):
    """mix over u of: exact law of (Q, Y'^n) under code C_u on the M-bag, pushed through G_u.
    raw=True: encoder fed Y' itself (negative control)."""
    c = F(1, M + 2); out = {}
    for u in itertools.product((0, 1), repeat=n):
        wu = F(1)
        for b in u: wu *= c if b else (1 - c)
        encu = (lambda q, t, yp, u=u: enc(q, t, yp)) if raw else \
               (lambda q, t, yp, u=u: enc(q, t, G(u[:t], yp, h0)[0]))
        lawp = bag_law(M, K, s0, encu, n, J)
        for (q, yp), p in lawp.items():
            y = G(u, yp, h0)[0]
            out[(q, y)] = out.get((q, y), 0) + wu * p
    return out

def same(a, b):
    return all(a.get(k, 0) == b.get(k, 0) for k in set(a) | set(b))

def make_enc(K, rng):
    table = {}
    def enc(q, t, ys):
        key = (q, t, ys)
        if key not in table: table[key] = rng.randrange(K)
        return table[key]
    return enc

rng = random.Random(20261219)
J = 3
nA = nB = nNEG = 0
negdet = {"coin": 0, "state": 0, "raw": 0}

# ---- A: law equality, M = 0..3 (M = 0 is outside the paper's definition; kept as a remark case)
for K in (2, 3):
    for M in (0, 1, 2, 3):
        n = 5 if K == 2 else 4
        for trial in range(3):
            enc = make_enc(K, rng)
            for s0 in states(M, K):
                for h0 in range(K):
                    s1 = list(s0); s1[h0] += 1
                    a = bag_law(M + 1, K, s1, enc, n, J)
                    b = composite_law(M, K, s0, h0, enc, n, J, F(1, M + 2))
                    check(abs(sum(a.values()) - 1) == 0, f"A norm K={K} M={M}")
                    check(same(a, b), f"A law K={K} M={M} s0={s0} h0={h0}")
                    nA += 1

# ---- B + NEG: derandomised codes C_u, n = 4, M = 1, 2
for K in (2, 3):
    for M in (1, 2):
        n = 4
        enc = make_enc(K, rng)
        dec = {y: rng.randrange(J) for y in itertools.product(range(K), repeat=n)}
        for s0 in states(M, K):
            h0 = 0
            s1 = list(s0); s1[h0] += 1
            target = bag_law(M + 1, K, s1, enc, n, J)
            mix = derand_law(M, K, s0, h0, enc, n, J)
            check(same(target, mix), f"B law K={K} M={M} s0={s0}")
            pe_t = sum(p for (q, y), p in target.items() if dec[y] != q)
            pe_m = sum(p for (q, y), p in mix.items() if dec[y] != q)
            check(pe_t == pe_m, f"B error identity K={K} M={M} s0={s0}")
            nB += 1
            # NEG coin 1/(M+1)
            bad = composite_law(M, K, s0, h0, enc, n, J, F(1, M + 1))
            if not same(target, bad): negdet["coin"] += 1
            # NEG wrong target state s+e_{h'}
            s2 = list(s0); s2[1] += 1
            wrong = bag_law(M + 1, K, s2, enc, n, J)
            if not same(wrong, mix): negdet["state"] += 1
            # NEG encoder fed raw Y'
            rawmix = derand_law(M, K, s0, h0, enc, n, J, raw=True)
            if not same(target, rawmix): negdet["raw"] += 1
            nNEG += 1
for k, v in negdet.items():
    check(v == nNEG, f"NEG {k} detected only {v}/{nNEG}")

# ---- C: timing-only identity on random paths
nC = 0
for trial in range(20000):
    K = rng.choice((2, 3)); n = rng.randrange(1, 12); h0 = rng.randrange(K)
    yp = tuple(rng.randrange(K) for _ in range(n)); u = tuple(rng.randrange(2) for _ in range(n))
    y, hn = G(u, yp, h0)
    # reconstruct Y' from (Y, U, h_n): at heads t, Y'_t = output at next heads time, or h_n if none
    rec = []
    for t in range(n):
        if not u[t]: rec.append(y[t]); continue
        nxt = [r for r in range(t + 1, n) if u[r]]
        rec.append(y[nxt[0]] if nxt else hn)
    check(tuple(rec) == yp, f"C timing identity trial {trial}")
    nC += 1

print(f"A law equality (composite vs (M+1)-bag, J={J}, feedback): {nA} cases")
print(f"B derandomised codes C_u (law + error identity): {nB} cases")
print(f"NEG detected: {negdet} of {nNEG} each")
print(f"C timing-only identity (Y' from Y, U, h_n): {nC} paths")
if FAILS:
    print("FAIL", len(FAILS)); [print(" ", f) for f in FAILS[:20]]
    sys.exit(1)
print("ALL PASS")
sys.exit(0)

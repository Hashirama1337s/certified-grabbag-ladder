"""Zero-error structure of the grabbag channel (support only).

Bag of M retained balls, K colours. Use t: insert x_t, then any ball of the M+1 can leave (support of
uniform removal = every ball). State = composition s in S_{M,K}.

Criteria derived in ZERO-ERROR-2026-12-19.md and checked here against brute force:
  y possible from (x, s)  <=>  O(t) <= s + I(t) componentwise for every t      (I,O = prefix count vectors)
  x ~ x' (known s, same s both)   <=>  for all t: 0.5*||I(t)-I'(t)||_1 <= M      (independent of s)
  x ~ x' (unknown s, s')          <=>  exists s,s': for all t: sum_c min(s_c+I_c(t), s'_c+I'_c(t)) >= t
  K=2 unknown:  x ~ x'  <=>  range_t of D(t) (incl. D(0)=0) <= 2M, D = #1s(x[:t]) - #1s(x'[:t])
"""
import itertools


def states(M, K):
    out = []
    for c in itertools.combinations_with_replacement(range(K), M):
        s = [0] * K
        for i in c:
            s[i] += 1
        out.append(tuple(s))
    return sorted(set(out))


def outputs(x, s):
    """All output strings possible from input x and initial composition s (DFS on support)."""
    res = set()
    K = len(s)

    def rec(t, bag, y):
        if t == len(x):
            res.add(tuple(y))
            return
        b = list(bag)
        b[x[t]] += 1
        for c in range(K):
            if b[c] > 0:
                b2 = list(b)
                b2[c] -= 1
                y.append(c)
                rec(t + 1, tuple(b2), y)
                y.pop()

    rec(0, tuple(s), [])
    return res


def prefix_counts(x, K):
    I = [0] * K
    out = [tuple(I)]
    for c in x:
        I[c] += 1
        out.append(tuple(I))
    return out


def conf_known(x, xp, M, K):
    P, Q = prefix_counts(x, K), prefix_counts(xp, K)
    for a, b in zip(P, Q):
        if sum(abs(u - v) for u, v in zip(a, b)) > 2 * M:
            return False
    return True


def conf_unknown(x, xp, M, K, S=None):
    if S is None:
        S = states(M, K)
    P, Q = prefix_counts(x, K), prefix_counts(xp, K)
    for s in S:
        for sp in S:
            ok = True
            for t, (a, b) in enumerate(zip(P, Q)):
                if sum(min(s[c] + a[c], sp[c] + b[c]) for c in range(K)) < t:
                    ok = False
                    break
            if ok:
                return True
    return False


def conf_unknown_k2(x, xp, M):
    D = 0
    lo = hi = 0
    for a, b in zip(x, xp):
        D += a - b
        lo = min(lo, D)
        hi = max(hi, D)
    return hi - lo <= 2 * M

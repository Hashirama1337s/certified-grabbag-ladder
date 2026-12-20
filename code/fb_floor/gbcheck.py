"""Seat C independent checker for lattice-snapped-belief floor schemes of the K=2 grabbag channel.

Written from SPEC.md and Chen-Sakai arXiv 2611.24700 eq. (12) (txt l.395-403, Example 2 l.463-465) only.

Channel: state s in 0..M, W(y=1|x,s) = (s+x)/(M+1), s' = s + x - y.
Policy: u_v(s) = num[v][s] / D   (layout: num[i] is a list of M+1 numerators, index s).
Everything is scaled by Q = R*D*(M+1) so that all transition weights are exact integers:

  p_s = R v_s, n_s = num.
  B1[s'] = (s'+1) * ( p_{s'} n_{s'} + p_{s'+1} (D - n_{s'+1}) )          (y=1; x=1 keeps s, x=0 drops s+1 -> s)
  B0[s'] = (M+1-s') * ( p_{s'-1} n_{s'-1} + p_{s'} (D - n_{s'}) )        (y=0; x=1 lifts s-1 -> s, x=0 keeps s)
  T_y = sum B_y = Q * P(Y=y|v);  beta_y = B_y / T_y.

Snapping: Freudenthal/Kuhn triangulation of {x >= 0, sum x = R} in cumulative coordinates.
  Convention A: c_j = x_0 + ... + x_j (j = 0..M-1).  Convention B: same on the reversed vector.
  With c = R*beta, base = floor(c), f = frac(c) sorted decreasing (pi), vertex k = base + sum_{i<k} e_{pi(i)},
  lambda_0 = 1 - f_pi(1), lambda_k = f_pi(k) - f_pi(k+1), lambda_M = f_pi(M).
Marginalising the s'-dependent vertex draw lambda_i v_i(s')/beta(s') over s' (sum_s' v_i(s') = 1) gives
  P(v -> v_i) = sum_y P(y|v) lambda_i(beta_y) = sum_y Delta_i^{(y)} / Q   (integer numerators Delta over Q).

Reward (bits): r(v) = h2(T_1/Q) - sum_s v_s [u_s h2((s+1)/(M+1)) + (1-u_s) h2(s/(M+1))]
             = h2(T_1/Q) - (1/(R D)) sum_k C_k a_k,   a_k = h2(k/(M+1)),
               C_k = p_k (D - n_k) + p_{k-1} n_{k-1}.
Poisson value g(v) = r(v) + (1/Q) sum_w W(v,w) h(w) - h(v), floats h converted exactly to dyadic integers.
"""
import json, sys, time, math
import numpy as np
from fractions import Fraction
from flint import arb, fmpq, fmpz, ctx

ctx.prec = 160
ctx.cap = 20  # no series used; set per doctrine

INT64_SAFE = 2 ** 62


def reject(reasons, msg, limit=20):
    if len(reasons) < limit:
        reasons.append(msg)
    else:
        reasons.append(None)  # count marker


def load(path):
    with open(path) as fh:
        return json.load(fh)


def validate(d):
    """Structural checks. Returns (reasons, arrays) - reasons empty when structure is OK."""
    reasons = []
    for k in ("M", "R", "D", "points", "num"):
        if k not in d:
            reasons.append("missing key %s" % k)
    if reasons:
        return reasons, None
    M, R, D = d["M"], d["R"], d["D"]
    if not (isinstance(M, int) and isinstance(R, int) and isinstance(D, int) and M >= 1 and R >= 1 and D >= 1):
        return ["bad scalars M,R,D = %r,%r,%r" % (M, R, D)], None
    pts, num = d["points"], d["num"]
    n = len(pts)
    if len(num) != n:
        reasons.append("len(num)=%d != len(points)=%d" % (len(num), n))
    h = d.get("h")
    if h is not None and len(h) != n:
        reasons.append("len(h)=%d != len(points)=%d" % (len(h), n))
    if reasons:
        return reasons, None
    bad = []
    for i, p in enumerate(pts):
        if not (isinstance(p, list) and len(p) == M + 1 and all(isinstance(a, int) and not isinstance(a, bool) for a in p)):
            bad.append("point %d malformed: %r" % (i, p))
        elif min(p) < 0 or sum(p) != R:
            bad.append("off-simplex point %d: %r (sum %d, R=%d)" % (i, p, sum(p), R))
        if len(bad) > 20:
            break
    for i, q in enumerate(num):
        if not (isinstance(q, list) and len(q) == M + 1 and all(isinstance(a, int) and not isinstance(a, bool) for a in q)):
            bad.append("num %d malformed: %r" % (i, q))
        elif min(q) < 0 or max(q) > D:
            bad.append("numerator out of [0,D] at point %d %r: num=%r" % (i, pts[i], q))
        if len(bad) > 40:
            break
    if h is not None:
        for i, x in enumerate(h):
            if not (isinstance(x, (int, float)) and math.isfinite(x)):
                bad.append("h[%d] not a finite number: %r" % (i, x))
                if len(bad) > 40:
                    break
    if bad:
        return bad, None
    P = np.array(pts, dtype=np.int64)
    N = np.array(num, dtype=np.int64)
    base = R + 1
    if base ** (M + 1) >= INT64_SAFE:
        return ["key encoding overflow"], None
    pw = np.array([base ** s for s in range(M + 1)], dtype=np.int64)
    keys = P @ pw
    order = np.argsort(keys, kind="stable")
    sk = keys[order]
    dup = np.nonzero(sk[1:] == sk[:-1])[0]
    if len(dup):
        return ["duplicate point %r (indices %d,%d)" % (pts[order[dup[0]]], order[dup[0]], order[dup[0] + 1])], None
    Q = R * D * (M + 1)
    if R * Q >= INT64_SAFE:
        return ["int64 headroom insufficient: R*Q = %d" % (R * Q)], None
    return [], dict(M=M, R=R, D=D, n=n, P=P, N=N, pw=pw, sk=sk, sorder=order, Q=Q, h=h)


def filter_weights(A):
    M, D, P, N = A["M"], A["D"], A["P"], A["N"]
    n = A["n"]
    B1 = np.zeros((n, M + 1), dtype=np.int64)
    B0 = np.zeros((n, M + 1), dtype=np.int64)
    for s in range(M + 1):
        t = P[:, s] * N[:, s]
        if s < M:
            t = t + P[:, s + 1] * (D - N[:, s + 1])
        B1[:, s] = (s + 1) * t
        t = P[:, s] * (D - N[:, s])
        if s >= 1:
            t = t + P[:, s - 1] * N[:, s - 1]
        B0[:, s] = (M + 1 - s) * t
    return B0, B1


def snap(A, B, conv):
    """Return (Delta (n, M+1) int64, vertices (n, M+1, M+1) int64) for weight vector B (n, M+1)."""
    M, R = A["M"], A["R"]
    if conv == "B":
        B = B[:, ::-1]
    T = B.sum(axis=1)
    Ts = np.where(T > 0, T, 1)
    C = R * np.cumsum(B[:, :M], axis=1)
    base = C // Ts[:, None]
    f = C - base * Ts[:, None]
    order = np.argsort(-f, axis=1, kind="stable")
    fs = np.take_along_axis(f, order, axis=1)
    rank = np.argsort(order, axis=1, kind="stable")
    Delta = np.empty((B.shape[0], M + 1), dtype=np.int64)
    Delta[:, 0] = Ts - fs[:, 0]
    for k in range(1, M):
        Delta[:, k] = fs[:, k - 1] - fs[:, k]
    Delta[:, M] = fs[:, M - 1]
    Delta[T == 0] = 0
    V = np.empty((B.shape[0], M + 1, M + 1), dtype=np.int64)
    for k in range(M + 1):
        ck = base + (rank < k)
        x = np.empty((B.shape[0], M + 1), dtype=np.int64)
        x[:, 0] = ck[:, 0]
        x[:, 1:M] = ck[:, 1:] - ck[:, :-1]
        x[:, M] = R - ck[:, M - 1]
        if conv == "B":
            x = x[:, ::-1]
        V[:, k, :] = x
    return Delta, V, T


def lookup(A, keys):
    sk, so = A["sk"], A["sorder"]
    pos = np.searchsorted(sk, keys)
    pos = np.minimum(pos, len(sk) - 1)
    found = sk[pos] == keys
    return np.where(found, so[pos], -1), found


def build_chain(A, conv, max_report=10):
    """Edges (src, dst, w) with weights over Q; closure failures listed."""
    B0, B1 = filter_weights(A)
    Q = A["Q"]
    T0 = B0.sum(axis=1)
    T1 = B1.sum(axis=1)
    # independent check of T1 = sum_s p_s (s D + n_s)
    M, D, P, N = A["M"], A["D"], A["P"], A["N"]
    T1b = (P * (np.arange(M + 1, dtype=np.int64)[None, :] * D + N)).sum(axis=1)
    fails = []
    if not np.array_equal(T1, T1b):
        fails.append("internal: T1 mismatch")
    if not np.all(T0 + T1 == Q):
        fails.append("output probabilities do not sum to 1 at %d points" % int(np.sum(T0 + T1 != Q)))
    srcs, dsts, ws = [], [], []
    nfail = 0
    rowsum = np.zeros(A["n"], dtype=np.int64)
    idx = np.arange(A["n"], dtype=np.int64)
    for y, B in ((0, B0), (1, B1)):
        Delta, V, T = snap(A, B, conv)
        if np.any(Delta < 0):
            fails.append("internal: negative barycentric weight")
        if not np.array_equal(Delta.sum(axis=1), T):
            fails.append("internal: barycentric weights do not sum to T_y")
        # barycentre identity check: sum_k Delta_k * V_k == R * B  (exact)
        bc = np.einsum("nk,nks->ns", Delta, V)
        if not np.array_equal(bc, A["R"] * B):
            fails.append("internal: barycentre identity fails (y=%d)" % y)
        rowsum += Delta.sum(axis=1)
        for k in range(A["M"] + 1):
            m = Delta[:, k] > 0
            if not np.any(m):
                continue
            x = V[m, k, :]
            if np.any(x < 0):
                fails.append("snapped vertex off simplex")
            keys = x @ A["pw"]
            j, found = lookup(A, keys)
            if not np.all(found):
                bad = np.nonzero(~found)[0]
                nfail += len(bad)
                for b in bad[:max_report]:
                    if len([f for f in fails if f.startswith("closure")]) < max_report:
                        i = int(idx[m][b])
                        fails.append("closure failure: point %d %s, y=%d, vertex %s (lambda=%d/%d) not in list"
                                     % (i, A["P"][i].tolist(), y, x[b].tolist(), int(Delta[i, k]), int(T[i])))
            srcs.append(idx[m][found]); dsts.append(j[found]); ws.append(Delta[m, k][found])
    if not np.all(rowsum == Q):
        fails.append("transition probabilities do not sum to 1 at %d points" % int(np.sum(rowsum != Q)))
    src = np.concatenate(srcs); dst = np.concatenate(dsts); w = np.concatenate(ws)
    o = np.argsort(src, kind="stable")
    return dict(src=src[o], dst=dst[o], w=w[o], T1=T1, nclosurefail=nfail, fails=fails)


def reachable(n, src, dst, starts):
    indptr = np.zeros(n + 1, dtype=np.int64)
    np.add.at(indptr, src + 1, 1)
    indptr = np.cumsum(indptr)
    seen = np.zeros(n, dtype=bool)
    front = np.array(sorted(set(starts)), dtype=np.int64)
    seen[front] = True
    while len(front):
        nb = np.concatenate([dst[indptr[i]:indptr[i + 1]] for i in front]) if len(front) < 64 else \
            dst[np.concatenate([np.arange(indptr[i], indptr[i + 1]) for i in front])]
        nb = np.unique(nb)
        nb = nb[~seen[nb]]
        seen[nb] = True
        front = nb
    return seen


def h2_bits_arb(num, den):
    if num == 0 or num == den:
        return arb(0)
    p = arb(fmpq(num, den))
    q = arb(fmpq(den - num, den))
    return -(p * p.log() + q * q.log()) / arb(2).log()


def poisson_values(A, ch, prog=None):
    """Return list of arb g(v), and float approximations."""
    M, R, D, Q, n = A["M"], A["R"], A["D"], A["Q"], A["n"]
    P, N = A["P"], A["N"]
    h = A["h"]
    # exact dyadic h: H_i = h_i * 2^E integer
    if h is None:
        hfr = [Fraction(0)] * n
    else:
        hfr = [Fraction(x) for x in h]  # exact (floats are dyadic)
    E = max([x.denominator.bit_length() - 1 for x in hfr] + [0])
    H = [int(x * (1 << E)) for x in hfr]
    for x, Hi in zip(hfr[:1000], H[:1000]):
        if Fraction(Hi, 1 << E) != x:
            raise RuntimeError("dyadic conversion failed")
    a = [h2_bits_arb(k, M + 1) for k in range(M + 2)]  # a_0 = a_{M+1} = 0
    # C_k = p_k (D - n_k) + p_{k-1} n_{k-1}, k = 0..M+1
    Ck = np.zeros((n, M + 2), dtype=np.int64)
    Ck[:, :M + 1] += P * (D - N)
    Ck[:, 1:] += P * N
    src, dst, w = ch["src"], ch["dst"], ch["w"]
    indptr = np.zeros(n + 1, dtype=np.int64)
    np.add.at(indptr, src + 1, 1)
    indptr = np.cumsum(indptr)
    T1 = ch["T1"]
    RD = fmpz(R * D)
    QE = fmpz(Q) * (fmpz(1) << E) if E else fmpz(Q)
    g = [None] * n
    gf = np.empty(n)
    t0 = time.time()
    dl = dst.tolist(); wl = w.tolist(); ip = indptr.tolist(); T1l = T1.tolist(); Ckl = Ck.tolist()
    for i in range(n):
        acc = 0
        for e in range(ip[i], ip[i + 1]):
            acc += wl[e] * H[dl[e]]
        acc -= Q * H[i]
        cl = Ckl[i]
        cterm = arb(0)
        for k in range(1, M + 1):
            if cl[k]:
                cterm += cl[k] * a[k]
        gi = h2_bits_arb(T1l[i], Q) - cterm / RD + arb(fmpq(acc, QE))
        g[i] = gi
        gf[i] = float(gi.mid())
        if prog and i and i % 100000 == 0:
            print("  poisson %d/%d %.0fs" % (i, n, time.time() - t0), flush=True)
    return g, gf


def floor12(x):
    """Round the lower endpoint of arb x DOWN to 12 decimals; return string."""
    lo = x.lower()
    m, e = lo.man_exp()
    fr = Fraction(int(m)) * (Fraction(2) ** int(e))
    k = math.floor(fr * 10 ** 12)
    s = "-" if k < 0 else ""
    k = abs(k)
    return "%s%d.%012d" % (s, k // 10 ** 12, k % 10 ** 12)


def ceil12(x):
    hi = x.upper()
    m, e = hi.man_exp()
    fr = Fraction(int(m)) * (Fraction(2) ** int(e))
    k = math.ceil(fr * 10 ** 12)
    s = "-" if k < 0 else ""
    k = abs(k)
    return "%s%d.%012d" % (s, k // 10 ** 12, k % 10 ** 12)


def min_over(g, mask):
    idx = np.nonzero(mask)[0]
    best = None
    for i in idx:
        lo = g[i].lower()
        if best is None or lo < best[1]:
            best = (int(i), lo)
    return best[0]


def check(path, convs=("A", "B"), prog=True, want_values=True):
    t0 = time.time()
    d = load(path)
    out = {"file": path}
    reasons, A = validate(d)
    if reasons:
        out.update(verdict="REJECT", reasons=reasons, points=len(d.get("points", [])))
        return out
    out.update(M=A["M"], R=A["R"], D=A["D"], points=A["n"], h_present=A["h"] is not None)
    starts = []
    for s in range(A["M"] + 1):
        e = np.zeros(A["M"] + 1, dtype=np.int64); e[s] = A["R"]
        j, f = lookup(A, np.array([e @ A["pw"]]))
        starts.append(int(j[0]) if f[0] else None)
    out["delta_points_present"] = [x is not None for x in starts]
    conv_res = {}
    chosen = None
    for c in convs:
        ch = build_chain(A, c)
        conv_res[c] = {"closure_failures": ch["nclosurefail"], "fails": ch["fails"]}
        if not ch["fails"] and chosen is None:
            chosen = (c, ch)
    out["conventions"] = conv_res
    if chosen is None:
        out.update(verdict="REJECT", reasons=["no triangulation convention closes: " +
                   "; ".join("%s: %d failures, first: %s" % (c, conv_res[c]["closure_failures"],
                             (conv_res[c]["fails"] or ["-"])[0]) for c in convs)])
        out["runtime_s"] = round(time.time() - t0, 1)
        return out
    c, ch = chosen
    out["convention"] = c
    out["edges"] = int(len(ch["w"]))
    st = [s for s in starts if s is not None]
    reach_all = reachable(A["n"], ch["src"], ch["dst"], st) if st else np.zeros(A["n"], bool)
    reach0 = reachable(A["n"], ch["src"], ch["dst"], [starts[0]]) if starts[0] is not None else np.zeros(A["n"], bool)
    out["reachable_from_all_deltas"] = int(reach_all.sum())
    out["reachable_from_delta0"] = int(reach0.sum())
    out["t_chain_s"] = round(time.time() - t0, 1)
    if not want_values:
        out["verdict"] = "VALID(structure)"
        return out
    g, gf = poisson_values(A, ch, prog=prog)
    res = {}
    for name, mask in (("all_points", np.ones(A["n"], bool)), ("reach_all_deltas", reach_all), ("reach_delta0", reach0)):
        if not mask.any():
            continue
        i = min_over(g, mask)
        # second smallest gap (float, info)
        gm = np.where(mask, gf, np.inf)
        srt = np.sort(gm)[:2]
        res[name] = {"lower_bound_12": floor12(g[i]), "argmin_upper_12": ceil12(g[i]), "argmin_index": i,
                     "argmin_point": A["P"][i].tolist(), "argmin_ball": g[i].str(radius=True, more=False, condense=0),
                     "float_min": float(srt[0]), "float_second": float(srt[1]) if len(srt) > 1 else None}
    out["values"] = res
    out["verdict"] = "VALID"
    out["runtime_s"] = round(time.time() - t0, 1)
    return out



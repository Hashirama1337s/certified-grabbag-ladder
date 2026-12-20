"""GL3A rigorous checker for the Q-graph CEILING on the grabbag feedback capacity (K = 2).
Imports only json, sys, fractions, decimal, numpy (integer arrays only), flint, mpmath.  It does not
import the search code.  Every failed check is an explicit REJECT (no bare asserts).

Certificate JSON:  M; next[c] = [c'(y=0), c'(y=1)] (any deterministic output graph, range-checked);
  pa[c] (int): Q(y=1|c) = pa[c] / 2^QB with 0 < pa < 2^QB;  h[s][c] (int): bias = h / 2^HB;  QB, HB;
  rho (decimal string).
Claim (bound family of BAR-TD2C, seat B): if for every s in 0..M, node c, x in {0,1}
    rho + h(s,c) >= sum_y W(y|x,s) [ log2 W(y|x,s) - log2 Q(y|c) + h(s+x-y, next[c][y]) ],
    W(1|x,s) = (s+x)/(M+1),
then C^fb_M <= rho for every initial state (hence also for Chen-Sakai's worst-state C^fb).
Arithmetic: multiply by (M+1) 2^HB.  n_y = (M+1) W integer.  Every log term is replaced by an integer
UPPER bound in units 2^-HB (ceil of the upper endpoint of an interval ball), so the integer slack
T(s,c,x) = (M+1) h(s,c) - sum_y n_y [LW_y + LQ_y(c) + h(s',c')]  is a LOWER bound of the true slack
(minus (M+1) rho).  rho_needed = max(-T) / ((M+1) 2^HB) is an exact rational; VALID iff rho >= rho_needed.
Two log engines: python-flint arb (prec 192) and mpmath iv (60 digits); each gives its own rho_needed and
both must be <= rho.  Integer work is int64 with an explicit magnitude guard (|h| < 2^52, QB <= 40).
"""
import json
import sys
from fractions import Fraction as Fr
from decimal import Decimal, ROUND_FLOOR, ROUND_CEILING, getcontext
import numpy as np
import flint
import mpmath

flint.ctx.cap = 10
flint.ctx.prec = 192
mpmath.iv.dps = 60
getcontext().prec = 200


class Reject(Exception):
    pass


def need(cond, reason):
    if not cond:
        raise Reject(reason)


def ceil_str(x, d=12):
    x = Fr(x)
    return format((Decimal(x.numerator) / Decimal(x.denominator)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_CEILING), "f")


def floor_str(x, d=12):
    x = Fr(x)
    return format((Decimal(x.numerator) / Decimal(x.denominator)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_FLOOR), "f")


def _fr(me):
    m, e = me
    return Fr(int(m)) * (Fr(2) ** int(e))


def up_arb(num, den, HB):
    """integer ceil(2^HB * upper(-log2(num/den))) via arb."""
    v = -(flint.arb(flint.fmpq(num, den)).log() / flint.arb(2).log())
    u = _fr(v.mid().man_exp()) + _fr(v.rad().man_exp())
    return -((-u * (1 << HB)).__floor__())


def _raw(t):
    sign, man, exp, bc = t
    need(int(man) != 0 or exp == 0, "non-finite interval endpoint")
    v = Fr(int(man)) * (Fr(2) ** int(exp))
    return -v if sign else v


def _iv_neglog2(num, den):
    v = -(mpmath.iv.log(mpmath.iv.mpf(num) / mpmath.iv.mpf(den)) / mpmath.iv.log(mpmath.iv.mpf(2)))
    lo, hi = v._mpi_
    return _raw(lo), _raw(hi)


def up_iv(num, den, HB):
    """integer ceil(2^HB * upper(-log2(num/den))) via mpmath iv."""
    u = _iv_neglog2(num, den)[1]
    return -((-u * (1 << HB)).__floor__())


def parse(cert):
    need(isinstance(cert, dict), "certificate is not an object")
    for key in ("M", "next", "pa", "h", "QB", "HB", "rho"):
        need(key in cert, f"missing field {key}")
    M, QB, HB = cert["M"], cert["QB"], cert["HB"]
    need(all(isinstance(v, int) and not isinstance(v, bool) for v in (M, QB, HB)), "M, QB, HB must be integers")
    need(1 <= M <= 12 and 1 <= QB <= 40 and 8 <= HB <= 48, "M, QB or HB out of range")
    nxt = cert["next"]
    need(isinstance(nxt, list) and len(nxt) >= 1, "next must be a non-empty list")
    C = len(nxt)
    need(all(isinstance(e, list) and len(e) == 2 and all(isinstance(a, int) and not isinstance(a, bool) and 0 <= a < C for a in e)
             for e in nxt), "graph entry out of range or malformed")
    pa = cert["pa"]
    need(isinstance(pa, list) and len(pa) == C, "pa has wrong length")
    need(all(isinstance(a, int) and not isinstance(a, bool) and 0 < a < (1 << QB) for a in pa), "test law must lie strictly in (0,1)")
    h = cert["h"]
    need(isinstance(h, list) and len(h) == M + 1 and all(isinstance(r, list) and len(r) == C for r in h), "h has wrong shape")
    need(all(isinstance(v, int) and not isinstance(v, bool) and -(1 << 52) < v < (1 << 52) for r in h for v in r),
         "h entries must be integers with |h| < 2^52")
    rho = cert["rho"]
    need(isinstance(rho, str), "rho must be a decimal string")
    try:
        rhoq = Fr(Decimal(rho))
    except Exception:
        raise Reject("rho is not a decimal")
    return M, QB, HB, np.array(nxt, dtype=np.int64), np.array(pa, dtype=np.int64), np.array(h, dtype=np.int64), rhoq


def needed(M, QB, HB, nxt, pa, h, engine):
    up = up_arb if engine == "arb" else up_iv
    n1 = M + 1
    D = 1 << QB
    # LQ_y(c) = upper(-log2 Q(y|c)) in units 2^-HB ; tables over distinct values
    vals = sorted(set(pa.tolist()))
    tab1 = {a: up(a, D, HB) for a in vals}
    tab0 = {a: up(D - a, D, HB) for a in vals}
    LQ1 = np.array([tab1[a] for a in pa.tolist()], dtype=np.int64)
    LQ0 = np.array([tab0[a] for a in pa.tolist()], dtype=np.int64)
    worst = None
    where = None
    for s in range(n1):
        for x in (0, 1):
            ny1 = s + x
            ny0 = n1 - ny1
            T = n1 * h[s].copy()
            for y, ny in ((0, ny0), (1, ny1)):
                if ny == 0:
                    continue
                sp = s + x - y
                need(0 <= sp <= M, "internal state out of range")
                lw_up = -lowint(ny, n1, HB, engine)     # integer >= 2^HB log2 W
                lq = LQ1 if y == 1 else LQ0             # integer >= 2^HB (-log2 Q)
                T -= ny * (lw_up + lq + h[sp][nxt[:, y]])
            m = int((-T).max())
            if worst is None or m > worst:
                worst = m
                where = (s, int((-T).argmax()), x)
    return Fr(worst, n1 * (1 << HB)), where


def lowint(num, den, HB, engine):
    """integer floor(2^HB * lower(-log2(num/den)))  (num <= den)."""
    if num == den:
        return 0
    if engine == "arb":
        v = -(flint.arb(flint.fmpq(num, den)).log() / flint.arb(2).log())
        lo = _fr(v.mid().man_exp()) - _fr(v.rad().man_exp())
    else:
        lo = _iv_neglog2(num, den)[0]
    return (lo * (1 << HB)).__floor__()


def check(cert):
    """returns (verdict, info).  verdict in {VALID, REJECT}."""
    try:
        M, QB, HB, nxt, pa, h, rho = parse(cert)
        out = {}
        for eng in ("arb", "iv"):
            r, where = needed(M, QB, HB, nxt, pa, h, eng)
            out[eng] = (r, where)
        r = max(out["arb"][0], out["iv"][0])
        info = dict(M=M, nodes=len(pa), inequalities=2 * (M + 1) * len(pa),
                    rho_needed_arb=ceil_str(out["arb"][0], 15), rho_needed_iv=ceil_str(out["iv"][0], 15),
                    argmax=list(out["arb"][1]), rho_claimed=cert["rho"], certified_upper=ceil_str(r, 12))
        if rho < r:
            info["reason"] = "claimed rho below the rho the inequalities need"
            return "REJECT", info
        return "VALID", info
    except Reject as e:
        return "REJECT", {"reason": str(e)}


def tight(cert):
    """rho the certificate supports: max over engines of rho_needed, as an exact rational (caller rounds UP)."""
    M, QB, HB, nxt, pa, h, _ = parse(dict(cert, rho="0"))
    return max(needed(M, QB, HB, nxt, pa, h, e)[0] for e in ("arb", "iv"))


if __name__ == "__main__":
    cert = json.load(open(sys.argv[1]))
    v, info = check(cert)
    print(v, json.dumps(info))
    sys.exit(0 if v == "VALID" else 1)

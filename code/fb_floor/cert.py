"""GL1 rigorous checker (independent of the search code: imports only fractions, decimal, math, json, flint).

Input: a scheme file {M, R, D, points (integer compositions of R), num (policy numerators over D),
h (finite floats, optional; any values are allowed - they only tighten or loosen the bound)}.

What is checked, exactly (every failed check is an explicit REJECT; no bare asserts):
 (1) every point is a composition of R into M+1 parts; every numerator is an integer in [0, D];
     every h is a finite float; the point-mass beliefs delta_s (s = 0..M) are in the list.
 (2) for every point v and output y with P(y|v) > 0, beta = filter(v, u_v, y) (exact rationals) is
     split into the vertices of its Kuhn simplex of the lattice R with exact barycentric weights;
     weights >= 0, sum 1, barycentre == beta exactly, every positive-weight vertex in the list
     (closure); outgoing probabilities of every point sum to exactly 1.
 (3) reward r(v) = h2(P(Y=1|v)) - sum_s v_s [u h2((s+1)/(M+1)) + (1-u) h2(s/(M+1))] as an arb ball.
 (4) Poisson certificate over the points reachable from the delta_s:
         rho_cert = min_v  lower( r(v) + sum_v' P(v->v') h(v') - h(v) )   (exact rational endpoint).
 (5) optional exact rational stationary law (python-flint fmpq_mat), sum_v pi(v) r(v) as an arb ball.
Printing: every bound is rounded OUTWARD with Decimal (a lower end ROUND_FLOOR, an upper end
ROUND_CEILING). certified_lower is a floor at 12 decimals; nats value = floor(rho * ln 2).
"""
import sys, json, math, itertools
from fractions import Fraction as Fr
from decimal import Decimal, ROUND_FLOOR, ROUND_CEILING, getcontext
import flint

flint.ctx.cap = 10
flint.ctx.prec = 160
getcontext().prec = 200


class Reject(Exception):
    pass


def need(cond, reason):
    if not cond:
        raise Reject(reason)


def dec(x, digits, mode):
    x = Fr(x)
    d = Decimal(x.numerator) / Decimal(x.denominator)
    return str(d.quantize(Decimal(1).scaleb(-digits), rounding=mode))


def floor_str(x, digits):
    return dec(x, digits, ROUND_FLOOR)


def ceil_str(x, digits):
    return dec(x, digits, ROUND_CEILING)


def _fr(me):
    m, e = me
    return Fr(int(m)) * (Fr(2) ** int(e))


def lower_exact(x):
    """exact rational lower endpoint of an arb ball."""
    return _fr(x.mid().man_exp()) - _fr(x.rad().man_exp())


def upper_exact(x):
    return _fr(x.mid().man_exp()) + _fr(x.rad().man_exp())


def A(q):
    q = Fr(q)
    return flint.arb(flint.fmpq(q.numerator, q.denominator))


def H2(p):
    p = Fr(p)
    if p <= 0 or p >= 1:
        return flint.arb(0)
    a = A(p); b = A(1 - p)
    return -(a * a.log() + b * b.log()) / flint.arb(2).log()


def split(beta, R, M):
    """Kuhn simplex of lattice R containing beta (exact): cumulative coords t_i = R*(beta_0+..+beta_i).
    Raises Reject on any failed identity."""
    need(len(beta) == M + 1 and all(b >= 0 for b in beta) and sum(beta) == 1, 'beta not a distribution')
    t = [R * c for c in itertools.accumulate(beta[:-1])]
    fl = [x.numerator // x.denominator for x in t]
    fr = [x - f for x, f in zip(t, fl)]
    order = sorted(range(M), key=lambda i: fr[i], reverse=True)
    cur = list(fl)
    seq = [(list(cur), 1 - (fr[order[0]] if M else 0))]
    for j in range(M):
        cur = list(cur); cur[order[j]] += 1
        seq.append((cur, fr[order[j]] - (fr[order[j + 1]] if j + 1 < M else 0)))
    res = []
    for c, w in seq:
        need(w >= 0, 'negative barycentric weight')
        if w == 0:
            continue
        comp = tuple([c[0]] + [c[i] - c[i - 1] for i in range(1, M)] + [R - c[-1]]) if M else (R,)
        need(min(comp) >= 0 and sum(comp) == R, 'vertex off the simplex')
        res.append((comp, w))
    need(sum(w for _, w in res) == 1, 'weights do not sum to 1')
    for k in range(M + 1):
        need(sum(w * Fr(v[k], R) for v, w in res) == beta[k], 'barycentre identity fails')
    return res


def _certify(sch, exact_pi_limit):
    need(isinstance(sch, dict), 'scheme is not an object')
    for key in ('M', 'R', 'D', 'points', 'num'):
        need(key in sch, f'missing field {key}')
    M, R, D = sch['M'], sch['R'], sch['D']
    need(all(isinstance(z, int) and not isinstance(z, bool) for z in (M, R, D)), 'M, R, D must be integers')
    need(M >= 1 and R >= 1 and D >= 1, 'M, R, D must be positive')
    n = M + 1
    need(isinstance(sch['points'], list) and isinstance(sch['num'], list), 'points/num must be lists')
    pts, num = [], []
    for v in sch['points']:
        need(isinstance(v, list) and all(isinstance(a, int) and not isinstance(a, bool) for a in v), 'non-integer point')
        pts.append(tuple(v))
    for u in sch['num']:
        need(isinstance(u, list) and all(isinstance(a, int) and not isinstance(a, bool) for a in u), 'non-integer numerator')
        num.append(list(u))
    hv = sch.get('h') or [0.0] * len(pts)
    need(isinstance(hv, list), 'h must be a list')
    need(len(pts) == len(num) == len(hv), 'length mismatch')
    for x in hv:
        need(isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x), 'h must be finite numbers')
    for v, u in zip(pts, num):
        need(len(v) == n and min(v) >= 0 and sum(v) == R, f'bad point {list(v)}')
        need(len(u) == n and min(u) >= 0 and max(u) <= D, f'bad policy at {list(v)}')
    idx = {v: i for i, v in enumerate(pts)}
    need(len(idx) == len(pts), 'duplicate points')
    starts = [tuple(R if i == s else 0 for i in range(n)) for s in range(n)]
    for s0 in starts:
        need(s0 in idx, f'start {list(s0)} missing')
    hW1 = [H2(Fr(s + 1, M + 1)) for s in range(n)]
    hW0 = [H2(Fr(s, M + 1)) for s in range(n)]
    trans = {}
    seen = set(idx[s0] for s0 in starts)
    stack = list(seen)
    while stack:
        i = stack.pop()
        v = pts[i]; b = [Fr(a, R) for a in v]; u = [Fr(k, D) for k in num[i]]
        out = []
        for y in (0, 1):
            nb = [Fr(0)] * n
            for s in range(n):
                if b[s] == 0: continue
                for x in (0, 1):
                    px = u[s] if x else 1 - u[s]
                    if px == 0: continue
                    w = Fr(s + x, M + 1); py = w if y else 1 - w
                    if py == 0: continue
                    nb[s + x - y] += b[s] * px * py
            tot = sum(nb)
            if tot == 0: continue
            beta = [z / tot for z in nb]
            for vv, lam in split(beta, R, M):
                need(vv in idx, f'closure fails: {list(vv)} from {list(v)}')
                j = idx[vv]
                out.append((j, tot * lam))
                if j not in seen:
                    seen.add(j); stack.append(j)
        need(sum(p for _, p in out) == 1, f'outgoing probabilities at {list(v)} do not sum to 1')
        trans[i] = out
    reach = sorted(seen)
    rew = {}
    best = None; worst = None
    for i in reach:
        v = pts[i]; b = [Fr(a, R) for a in v]; u = [Fr(k, D) for k in num[i]]
        p1 = sum(b[s] * (s + u[s]) for s in range(n)) / (M + 1)
        c = flint.arb(0)
        for s in range(n):
            if b[s] == 0: continue
            c += A(b[s]) * (A(u[s]) * hW1[s] + A(1 - u[s]) * hW0[s])
        r = H2(p1) - c
        rew[i] = r
        res = r - flint.arb(hv[i])
        for j, p in trans[i]:
            res += A(p) * flint.arb(hv[j])
        lo = lower_exact(res); hi = upper_exact(res)
        if best is None or lo < best[0]:
            best = (lo, i)
        if worst is None or hi > worst[0]:
            worst = (hi, i)
    rho = best[0]
    rho12 = Fr(math.floor(rho * 10 ** 12), 10 ** 12)
    ln2 = flint.arb(2).log()
    nats_lo = lower_exact(A(rho) * ln2)
    out = dict(verdict='VALID', M=M, R=R, D=D, points=len(pts), reachable=len(reach),
               certified_lower=floor_str(rho12, 12), certified_lower_exact=str(rho12),
               certified_lower_nats=floor_str(nats_lo, 12),
               residual_max_upper=ceil_str(worst[0], 15), argmin_point=list(pts[best[1]]))
    if len(reach) <= exact_pi_limit:
        k = len(reach); pos = {i: a for a, i in enumerate(reach)}
        Mx = flint.fmpq_mat(k, k)
        for i in reach:
            a = pos[i]
            for j, p in trans[i]:
                Mx[pos[j], a] = Mx[pos[j], a] + flint.fmpq(p.numerator, p.denominator)
        for a in range(k):
            Mx[a, a] = Mx[a, a] - 1
        for a in range(k):
            Mx[k - 1, a] = 1
        rhs = flint.fmpq_mat(k, 1); rhs[k - 1, 0] = 1
        try:
            pi = Mx.solve(rhs)
        except (ZeroDivisionError, ValueError) as e:      # singular: several recurrent classes
            out['exact_pi'] = dict(ok=False, note=f'not solved: {type(e).__name__}')
            return out
        val = flint.arb(0); ok = True
        for i in reach:
            q = pi[pos[i], 0]
            if q < 0: ok = False
            val += flint.arb(q) * rew[i]
        lo, hi = lower_exact(val), upper_exact(val)
        out['exact_pi'] = dict(ok=ok, rate_lo=floor_str(lo, 15), rate_hi=ceil_str(hi, 15),
                               rate_lo_exact=str(lo), rate_hi_exact=str(hi), consistent=bool(hi >= rho))
    return out


def certify(sch, exact_pi_limit=400):
    try:
        return _certify(sch, exact_pi_limit)
    except Reject as e:
        return dict(verdict='REJECT', reason=str(e))


if __name__ == '__main__':
    try:
        sch = json.load(open(sys.argv[1]))
    except (OSError, ValueError) as e:
        sch = None
    lim = int(sys.argv[2]) if len(sys.argv) > 2 else 400
    v = certify(sch, lim) if sch is not None else dict(verdict='REJECT', reason='unreadable scheme file')
    print(json.dumps(v, indent=1))
    if len(sys.argv) > 3:
        json.dump(v, open(sys.argv[3], 'w'), indent=1)

"""floor_cert.py (gl3b): certified floor L_N - E for the K=2 grabbag channel, any M, from a finite-state input
(order-r Markov theta file, or the published run-length automaton file), at large depth N.
The float kernel, the proven log2 routine log2_rig and the rounding-error bound are IMPORTED UNCHANGED from the
published trapdoor package (code/floor/cert_backward2.py, proof ERROR-LEMMA2.md): that proof needs only
  (i) sub-stochastic matrices A_y >= 0 with sum_y A_y stochastic, at most two non-zeros per row of each A_y,
  (ii) binary outputs (H_m <= m), (iii) positive float coefficients >= amin with amin^N / 2 > 2^-1000.
All three are checked here for the grabbag hidden chain h = u*(M+1) + z (u = input-automaton state, z = #colour-1
balls): from (u, z) draw x ~ p(.|u), output y with W(y|z,x) = (z_y + [x=y])/(M+1) (Chen-Sakai eq. (12)), move to
(nxt[x][u], z + x - y). Row (h, y) has one term per x, so at most two.
Changes against the trapdoor certify(): the rows, an exact pi with an explicit uniqueness check (nonsingular
normalised system, rank n-1 of P - I), and pxs replaced by the exact-upper rational bound EH_up >= E_pi H(W(.|Z,X))
(arb, 256 bits). L_N >= L_comp - E - (EH_up - EH).  Printed endpoint rounded DOWN.
Theorem (seatB_gl2 REPORT Theorem L / PROOF-GL2 Section B, worst initial state via Chen-Sakai eq. (102)):
C_{M,2} >= L_N for the stationary input.
usage: floor_cert.py M INPUTFILE N [--nb NB] [--claim L]
Exit 0 iff every check passes and (if --claim) the certified endpoint >= L exactly."""
import sys, time, math, hashlib
from fractions import Fraction as F
sys.path.insert(0, "<V1-FLOOR>")
import numpy as np
import flint
from flint import fmpq, fmpq_mat, arb
import cert_backward2 as CB            # published, unchanged (sha256 printed below)
from trapcommon import load_input       # published, unchanged

PUBK = "<V1-FLOOR>/cert_backward2.py"
PUBC = "<V1-FLOOR>/trapcommon.py"
flint.ctx.prec = 256
flint.ctx.cap = 64


def sci_up(x):
    """x > 0 (Fraction) as d.ddde-NN, rounded UP (exact; 4 significant digits)."""
    from decimal import Decimal, ROUND_CEILING, getcontext
    getcontext().prec = 60
    d = Decimal(x.numerator) / Decimal(x.denominator)
    q = d.quantize(Decimal(1).scaleb(d.adjusted() - 3), rounding=ROUND_CEILING)
    need(F(str(q)) >= x, "printed E must dominate E")
    return f"{q:.3e}"


def need(cond, msg):
    if not cond:
        print("REFUSED:", msg); print("VERDICT: FAIL"); sys.exit(1)


def rows_grabbag(inp, M):
    nz = M + 1
    n = inp.nq * nz
    R = {0: [], 1: []}
    ehw = []                 # per h: list of (px, w-list) for E H(W)
    for u in range(inp.nq):
        for z in range(nz):
            h = u * nz + z
            lst = []
            for x in (0, 1):
                px = inp.p1[u] if x == 1 else 1 - inp.p1[u]
                if px == 0:
                    continue
                ws = []
                for y in (0, 1):
                    w = (z if y == 1 else M - z) + (1 if x == y else 0)
                    if w > 0:
                        R[y].append((h, inp.nxt[x][u] * nz + (z + x - y), px * F(w, M + 1)))
                        ws.append(w)
                lst.append((px, ws))
            ehw.append(lst)
    return R, ehw, n


def exact_pi(R, n):
    P = {}
    for y in (0, 1):
        for h, j, p in R[y]:
            P[(h, j)] = P.get((h, j), F(0)) + p
    rs = [F(0)] * n
    for (h, j), p in P.items():
        rs[h] += p
    need(all(r == 1 for r in rs), "rows of sum_y A_y must sum to 1 exactly")
    flat = [fmpq(0)] * (n * n)
    for (h, j), p in P.items():
        flat[j * n + h] += fmpq(p.numerator, p.denominator)      # (P^T)[j][h]
    for i in range(n):
        flat[i * n + i] -= 1
    A = fmpq_mat(n, n, flat)
    rk = A.rank()
    need(rk == n - 1, f"P - I must have rank n-1 (unique stationary law); rank {rk}")
    for j in range(n):
        flat[(n - 1) * n + j] = fmpq(1)
    A2 = fmpq_mat(n, n, flat)
    need(A2.rank() == n, "normalised stationary system must be nonsingular")
    x = A2.solve(fmpq_mat(n, 1, [fmpq(0)] * (n - 1) + [fmpq(1)]))
    pi = [x[i, 0] for i in range(n)]
    need(sum(pi) == 1 and all(p >= 0 for p in pi), "pi must be a probability vector")
    acc = [fmpq(0)] * n
    for (h, j), p in P.items():
        acc[j] += pi[h] * fmpq(p.numerator, p.denominator)
    need(all(acc[i] == pi[i] for i in range(n)), "pi P = pi must hold exactly")
    return pi


def EH_enclosure(pi, ehw, M):
    ln2 = arb(2).log()
    tot = arb(0)
    for h, lst in enumerate(ehw):
        if pi[h] == 0:
            continue
        for px, ws in lst:
            e = arb(0)
            for w in ws:
                q = arb(fmpq(w, M + 1)); e -= q * q.log()
            tot += arb(fmpq(pi[h].p, pi[h].q)) * arb(fmpq(px.numerator, px.denominator)) * e / ln2
    m, ex = tot.upper().man_exp(); m, ex = int(m), int(ex)
    up = F(m * 2 ** ex) if ex >= 0 else F(m, 2 ** (-ex))
    need(arb(fmpq(up.numerator, up.denominator)) >= tot, "EH upper endpoint must dominate the ball")
    return up, tot


def main(argv):
    claim = None; nb = None
    if "--claim" in argv:
        i = argv.index("--claim"); claim = argv[i + 1]; del argv[i:i + 2]
    if "--nb" in argv:
        i = argv.index("--nb"); nb = int(argv[i + 1]); del argv[i:i + 2]
    M, path, N = int(argv[0]), argv[1], int(argv[2])
    need(M >= 1 and N >= 2, "need M >= 1, N >= 2")
    t0 = time.time()
    print(f"floor_cert: M={M} K=2 input={path.replace(chr(92), '/').split('/')[-1]} "
          f"(sha256 {hashlib.sha256(open(path, 'rb').read()).hexdigest()[:16]}) N={N}")
    print(f"  published kernel sha256 {hashlib.sha256(open(PUBK, 'rb').read()).hexdigest()[:16]}, "
          f"trapcommon {hashlib.sha256(open(PUBC, 'rb').read()).hexdigest()[:16]}")
    inp = load_input(path)
    need(all(0 <= p <= 1 for p in inp.p1), "input probabilities in [0,1]")
    R, ehw, n = rows_grabbag(inp, M)
    # (i) at most two terms per (h, y), all coefficients > 0
    for y in (0, 1):
        cnt = [0] * n
        for h, j, p in R[y]:
            need(p > 0, "coefficients must be > 0"); cnt[h] += 1
        need(max(cnt) <= 2, "at most two non-zeros per row of A_y")
    pi = exact_pi(R, n)
    EHup, EHball = EH_enclosure(pi, ehw, M)
    rows, amin = CB.float_rows(R, n)
    need(F(amin) ** N / 2 > F(1, 2 ** 1000), "a-priori underflow bound amin^N/2 > 2^-1000")
    epsN = (1 + CB.U) ** (3 * N) - 1
    need(1 + epsN < 2, "1 + eps_N < 2")
    if nb is None:
        nb = min(N, 18 if n <= 64 else 16 if n <= 256 else 15)
    nb = min(nb, N)
    SN, Sm, stats = CB.run_kernel(rows, n, N, nb, None)
    need(not stats['nan'] and np.isfinite(SN).all() and np.isfinite(Sm).all(), "no NaN / inf in the kernel")
    L = F(0)
    for h in range(n):
        if pi[h] == 0:
            continue
        a = F(*float(-SN[h]).as_integer_ratio()); b = F(*float(-Sm[h]).as_integer_ratio())
        L += F(int(pi[h].p), int(pi[h].q)) * (a - b)
    Lcomp = L - EHup
    epsm = (1 + epsN) * (1 + CB.U) - 1
    E = CB.err_bound(N, N, epsN, CB.LAMBDA) + CB.err_bound(N, N - 1, epsm, CB.LAMBDA)
    lower = Lcomp - E
    d14 = CB.floor_dec(lower, 14)
    need(F(d14) <= lower, "printed decimal must be <= the exact endpoint")
    print(f"  hidden states {n}; pi unique (rank n-1 checked), exact; amin {amin:.4e}; nb {nb}")
    print(f"  E_pi H(W) enclosure {EHball.str(15, radius=True)}")
    print(f"  L_comp (exact combination of float entropies, minus EH_up) ~ {float(Lcomp):.15f}")  # nearest-ok: diagnostic, not a bound
    print(f"  rigorous kernel error bound E <= {sci_up(E)} (rounded UP)")
    print(f"  CERTIFIED L_N >= {d14} (rounded DOWN)")
    rc = 0
    if claim is not None:
        if lower >= F(claim):
            print(f"  claim L = {claim}: ACCEPTED")
        else:
            print(f"  claim L = {claim}: REJECTED"); rc = 1
    print(f"  time {time.time() - t0:.1f}s")
    print("VERDICT:", "PASS" if rc == 0 else "FAIL")
    return rc


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print(__doc__); sys.exit(2)
    sys.exit(main(sys.argv[1:]))

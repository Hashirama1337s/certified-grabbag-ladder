"""Cross-check ze5 level tables against the original reference recursion ze_chip2.make(4).
(1) exhaustive: every state with each coordinate <= Np+1 (and total <= 2^T + 1) for T <= TEX;
(2) random sample of states near the table boundary for TEX < T <= TRND;
(3) reflection symmetry (n0..n4) <-> (n4..n0) of every table T=1..Tmax (whole 5-D set), no reference needed.
usage: crosscheck.py rundir TEX TRND Tmax
"""
import sys, itertools, random, struct
import numpy as np
sys.path.insert(0, '<LAB>/zeroerror')
import ze_chip2

rundir, TEX, TRND, Tmax = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])


def load(T):
    b = open(f'{rundir}/ckpt/g_{T:02d}.bin', 'rb').read()
    Np = struct.unpack('5i', b[:20]); D = struct.unpack('i', b[20:24])[0]
    g = np.frombuffer(b[24:], dtype=np.int16).reshape(D, D, D, D)
    return Np, D, g


def inF(tab, n):
    Np, D, g = tab
    if any(n[j] > Np[j] for j in range(5)):
        return False
    return n[4] <= g[n[0], n[1], n[2], n[3]]


feas_ex, canon = ze_chip2.make(4)          # pure recursion, exhaustive part
import ze_chip2fast                          # original seat's exact solver, random-boundary part
_o, feas_fast, _c = ze_chip2fast.solve(4, TRND, verbose=False)
bad = 0
for T in range(1, TRND + 1):
    tab = load(T)
    Np = tab[0]
    if T <= TEX:
        rng = [range(Np[j] + 2) for j in range(5)]
        cnt = 0
        for n in itertools.product(*rng):
            if sum(n) > (1 << T) + 1:
                continue
            ref = feas_ex(T, canon(tuple(n)))
            if ref != inF(tab, n):
                bad += 1; print('MISMATCH', T, n, ref)
            cnt += 1
        print(f'T={T} exhaustive states={cnt} mismatches so far={bad}', flush=True)
    else:
        random.seed(T)
        cnt = 0
        D = tab[1]; g = tab[2]
        while cnt < 300:
            p = tuple(random.randint(0, Np[j]) for j in range(4))
            v = int(g[p])
            if v < 0:
                continue
            for e in (v, v + 1):
                n = p + (e,)
                ref = feas_fast(T, canon(n))
                if ref != inF(tab, n):
                    bad += 1; print('MISMATCH', T, n, ref)
                cnt += 1
        print(f'T={T} boundary-sample states={cnt} mismatches so far={bad}', flush=True)

for T in range(1, Tmax + 1):
    Np, D, g = load(T)
    E = max(Np) + 1
    F = np.zeros((E,) * 5, dtype=bool)
    e = np.arange(E).reshape(1, 1, 1, 1, E)
    F[:D, :D, :D, :D, :] = e <= g[..., None].astype(np.int32)
    sym = np.array_equal(F, F.transpose(4, 3, 2, 1, 0))
    if not sym:
        bad += 1
    print(f'T={T} reflection symmetry of full table: {sym}  (|F|={int(F.sum())})', flush=True)
print('TOTAL MISMATCHES', bad)

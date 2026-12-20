"""N* recursion (zeroerror/lean/NstarRecursion.lean, PASS 15660435f0):
N*(u)=1 for 0<=u<=M; for u>=M+1, N*(u)=min_{a+b=M+2, a,b>=1} N*(u-a)+N*(u-b).
Exact Python ints. N* is the recursion value; equals game value N only via Theorem A."""
import sys, re, os

def nstar(M, T):
    N = [1]*(M+1)
    for u in range(M+1, T+1):
        N.append(min(N[u-a]+N[u-(M+2-a)] for a in range(1, M+2)))
    return N

CONTROLS = {
 1:[1,1,2,3,5,8,13,21,34,55,89,144,233,377,610],
 2:[1,1,1,2,2,3,4,6,8,12,16,24,32,48,64,96],
 3:[1,1,1,1,2,2,3,4,5,7,9,12,16,21,28,37,49],
 4:[1,1,1,1,1,2,2,2,3,4,4,6,7,8,11,14,16,22,27,32,43,54,64,86,107],
 5:[1,1,1,1,1,1,2,2,2,3,3,4,5,6,7,9,11,13,16],
 6:[1,1,1,1,1,1,1,2,2,2,2,3,3,4,4,5,6,7,8,10,12],
}

def run_controls():
    here = os.path.dirname(os.path.abspath(__file__))
    for M, L in CONTROLS.items():
        assert nstar(M, len(L)-1) == L, ("Lean-table control failed", M)
    print("Lean-table controls M=1..6 PASS")
    # fast_M*.txt (game-value runs): first entry of Nmax list per T
    for M in range(1, 7):
        f = os.path.join(here, "..", f"fast_M{M}.txt")
        if not os.path.exists(f): continue
        vals = {}
        for line in open(f):
            m = re.match(r"fast M=%d T=(\d+) Nmax by start j: \[(\d+)" % M, line)
            if m: vals[int(m.group(1))] = int(m.group(2))
        N = nstar(M, max(vals))
        bad = [t for t in vals if N[t] != vals[t]]
        print(f"fast_M{M}.txt: {len(vals)} T values (max T={max(vals)}), mismatches vs N*: {bad}")
        assert not bad

if __name__ == "__main__":
    run_controls()

"""GL3A null N4 (content null for the floor instrument at M >= 3).
R = 1 lattice (beliefs = point masses), constant input law u = 1/2 for every state.
On this scheme the encoder belief equals the true state, the stationary law of s is Binom(M, 1/2)
(each retained ball is an independent fair colour under i.i.d. fair inputs), and the exact rate is
    sum_s Binom(M,1/2)_s I_s,   I_s = h2((s+1/2)/(M+1)) - [h2((s+1)/(M+1)) + h2(s/(M+1))]/2   (bits).
usage: null_r1.py make M out.json      (writes the scheme file for floor/cert.py; h = 0)
       null_r1.py closed M             (prints the closed form as an arb ball, 30 digits)
"""
import sys, json, math
import flint

flint.ctx.cap = 10
flint.ctx.prec = 192
D = 1 << 30


def scheme(M):
    pts = [[1 if i == s else 0 for i in range(M + 1)] for s in range(M + 1)]
    return dict(M=M, R=1, D=D, policy="half", points=pts, num=[[D // 2] * (M + 1) for _ in pts],
                h=[0.0] * len(pts), claimed_float_gain=0.0)


def H2(num, den):
    if num == 0 or num == den:
        return flint.arb(0)
    a = flint.arb(flint.fmpq(num, den))
    b = 1 - a
    return -(a * a.log() + b * b.log()) / flint.arb(2).log()


def closed(M):
    n = M + 1
    tot = flint.arb(0)
    for s in range(n):
        I = H2(2 * s + 1, 2 * n) - (H2(s + 1, n) + H2(s, n)) / 2
        tot += flint.arb(flint.fmpq(math.comb(M, s), 2 ** M)) * I
    return tot


if __name__ == "__main__":
    mode, M = sys.argv[1], int(sys.argv[2])
    if mode == "make":
        json.dump(scheme(M), open(sys.argv[3], "w"))
    else:
        print(closed(M).str(30, radius=True))

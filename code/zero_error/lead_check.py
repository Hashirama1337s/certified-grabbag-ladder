"""Lead's independent check: unknown-start zero-error code for the trapdoor (M=1, K=2).
Channel: bag holds 1 ball; each use insert x, adversary outputs either of the 2 balls, other stays.
Words w, w' confusable iff exist starts b, b' and a common output string. Product automaton over
(bag of w, bag of w') pairs, following only equal outputs."""
import itertools, sys
from math import log2

def confusable(w, v):
    states = {(b, c) for b in (0, 1) for c in (0, 1)}  # unknown start: any pair
    for x, z in zip(w, v):
        nxt = set()
        for b, c in states:
            for yo, keep in ((b, x), (x, b)):
                for yo2, keep2 in ((c, z), (z, c)):
                    if yo == yo2:
                        nxt.add((keep, keep2))
        states = nxt
        if not states:
            return False
    return True

code = ['00000000000', '00000001111', '00000110100', '00001111101', '00011000010', '00110011011',
        '00111100100', '00111111110', '11000000001', '11000100111', '11000111000', '11100111101',
        '11110000010', '11111001011', '11111110000', '11111111111']
W = [tuple(int(ch) for ch in s) for s in code]
# controls
print("control {00,11} confusable (must be True):", confusable((0, 0), (1, 1)))
print("control 0 vs 1 single use confusable (must be True):", confusable((0,), (1,)))
bad = [(i, j) for i, j in itertools.combinations(range(16), 2) if confusable(W[i], W[j])]
print("16-word n=11 code: confusable pairs =", len(bad))
# concatenation check: all 256 words of length 22
W2 = [a + b for a in W for b in W]
bad2 = sum(1 for i, j in itertools.combinations(range(256), 2) if confusable(W2[i], W2[j]))
print("2-fold concatenation (256 words, n=22): confusable pairs =", bad2)
# mutation control: flip one bit of one word -> expect some confusion in the set? report count
Wm = list(W); Wm[5] = tuple(1 - Wm[5][0:1][0] if k == 0 else Wm[5][k] for k in range(11))
print("mutated code confusable pairs (informative):", sum(1 for i, j in itertools.combinations(range(16), 2) if confusable(Wm[i], Wm[j])))
print("rate 4/11 =", 4/11, "> 1/3:", 4/11 > 1/3, " log2(256)/22 =", log2(256)/22)

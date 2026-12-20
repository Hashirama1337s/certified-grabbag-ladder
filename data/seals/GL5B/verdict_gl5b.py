"""GL5B verdict: scores the run folder exactly as BAR-GL5B.md states. Exact Fractions; no bare asserts."""
import json, os, sys
from fractions import Fraction

if not __debug__:
    print("refusing to run under -O"); sys.exit(2)

PINS = {
    "M8_R20_it4.scheme.json": "7911bd5caaa86b38ecbbd5ccb5bbc3725655ef4a38e877a5a21f7447803dcdec",
    "c3.scheme.json": "6ee137363b9aef929821548a868a7dad0e6329a4a960a5a9cec0c889ebc9b68f",
    "cert.py": "ec57adf720eee0cd54f186e8fc653a95d6a9adb1968db83ea2e2c006d99e5972",
    "gl4butil.py": "5cc6e94b113832c3c1196f64c10f477450c43e1e3690b7ec2a6e58d617ae58ab",
}
U9 = Fraction("0.243461463557")
C3_EXACT = Fraction(21936093777, 100000000000)
RC8T_EXACT = Fraction(245060990681, 1000000000000)


class Fail(Exception):
    pass


def need(c, msg):
    if not c:
        raise Fail(msg)


def strict_gt(a, b):
    return bool(a > b)


def rd(run, name):
    p = os.path.join(run, name)
    need(os.path.isfile(p), f"{name} missing")
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def main():
    run = sys.argv[1]
    res, fails = {}, []

    def item(name, fn):
        try:
            ok, info = fn()
        except Exception as e:  # per-item survival
            ok, info = False, {"error": f"{type(e).__name__}: {e}"}
        res[name] = {"pass": bool(ok), "info": info}
        if not ok:
            fails.append(name)
        print(f"{name:14s} scored {'PASS' if ok else 'FAIL'}  {json.dumps(info)}")

    def pin():
        got = {}
        with open(os.path.join(run, "hashes.txt"), encoding="utf-8") as f:
            for line in f:
                h, p = line.split(None, 1)
                got[os.path.basename(p.strip().lstrip("*"))] = h
        mism = [k for k, v in PINS.items() if got.get(k) != v]
        return not mism, {"mismatch": mism}
    item("PIN", pin)

    def c3():
        c = rd(run, "c3.cert.json")
        need(c.get("verdict") == "VALID", f"verdict {c.get('verdict')}")
        v = Fraction(c["certified_lower_exact"])
        return v == C3_EXACT, {"certified_lower": c.get("certified_lower")}
    item("C3", c3)

    def c4():
        c = rd(run, "c4.cert.json")
        r = str(c.get("reason", ""))
        return c.get("verdict") == "REJECT" and r.startswith("closure fails"), {"verdict": c.get("verdict"), "reason": r[:80]}
    item("C4", c4)

    state = {}

    def rc8t():
        c = rd(run, "rc8t.cert.json")
        need(c.get("verdict") == "VALID", f"verdict {c.get('verdict')}")
        need(int(c["M"]) == 8 and int(c["R"]) == 20, "header not M=8 R=20")
        v = Fraction(c["certified_lower_exact"])
        state["L8"] = v
        return v == RC8T_EXACT, {"role": "CERTIFICATION (value seen)", "certified_lower": c.get("certified_lower"), "points": c.get("points")}
    item("RC8T", rc8t)

    def step():
        need("L8" in state, "no RC8T value")
        L = state["L8"]
        return strict_gt(L, U9), {"L8": str(L), "U9": "0.243461463557", "margin_floor12": f"{float(L - U9):.12f}"}  # nearest-ok: descriptive margin; decision is the exact Fraction compare
    item("STEP_fb_8to9", step)

    def stepnull():
        a = strict_gt(U9, U9)
        b = strict_gt(U9 - Fraction(1, 10**12), U9)
        return (not a) and (not b), {"null_equal_accepted": a, "null_below_accepted": b}
    item("STEP_NULL", stepnull)

    verdict = "HOLD" if not fails else "FAILED"
    out = {"verdict": verdict, "failures": fails, "items": res}
    with open(os.path.join(run, "VERDICT.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    with open(os.path.join(run, "verdict.txt"), "w", encoding="utf-8") as f:
        f.write(f"VERDICT {verdict} failures: {', '.join(fails) or 'none'}\n")
    print(f"VERDICT {verdict} failures: {', '.join(fails) or 'none'}")


if __name__ == "__main__":
    main()

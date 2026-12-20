"""Verdict for BAR-ZE4. Reads the solver log, scores exactly as sealed. Writes verdict.txt next to the log."""
import re
import sys

if not __debug__:
    print("refusing to run under -O")
    sys.exit(2)

PRED = {19: 32, 20: 43, 21: 54, 22: 64, 23: 86, 24: 107}
REQUIRED = (19, 20, 21)
SEEN = [1, 1, 1, 1, 2, 2, 2, 3, 4, 4, 6, 7, 8, 11, 14, 16, 22, 27]
NULL33 = {20: 44, 24: 108}
NULL24 = {19: 36}
LINE = re.compile(r"fast M=4 T=(\d+) Nmax by start j: \[([0-9, ]+)\]")


def parse(text):
    out = {}
    for m in LINE.finditer(text):
        vals = [int(v) for v in m.group(2).split(",")]
        out[int(m.group(1))] = vals
    return out


def score(text):
    got = parse(text)
    lines = []
    ctrl_ok = True
    for T, want in enumerate(SEEN, start=1):
        v = got.get(T)
        if v is None or len(v) != 5 or any(x != want for x in v):
            ctrl_ok = False
    lines.append(f"control T=1..18: {'HOLD' if ctrl_ok else 'FAILED'}")
    items = {}
    for T, want in PRED.items():
        v = got.get(T)
        if v is None:
            items[T] = "FAILED(coverage)" if T in REQUIRED else "UNREACHED"
        elif len(v) == 5 and all(x == want for x in v):
            items[T] = "HOLD"
        else:
            items[T] = f"FAILED(got {v})"
        lines.append(f"P{T}: predicted {want} -> {items[T]}")
    for name, null in (("NULL-33", NULL33), ("NULL-24", NULL24)):
        reached = [T for T in null if T in got]
        if not reached:
            lines.append(f"{name}: NOT TESTED")
            continue
        survives = all(len(got[T]) == 5 and all(x == null[T] for x in got[T]) for T in reached)
        lines.append(f"{name}: {'SURVIVES' if survives else 'REFUTED'} at T={reached}")
    if not ctrl_ok:
        overall = "VOID"
    elif all(s in ("HOLD", "UNREACHED") for s in items.values()):
        overall = "HOLD"
    else:
        overall = "FAILED"
    lines.append(f"OVERALL: {overall}")
    return overall, lines


def selftest():
    good = "\n".join(f"fast M=4 T={T} Nmax by start j: {[v]*5}" for T, v in enumerate(SEEN, 1))
    good += "\n" + "\n".join(f"fast M=4 T={T} Nmax by start j: {[v]*5}" for T, v in PRED.items())
    cases = [
        ("all good", good, "HOLD"),
        ("drop T24 (optional)", good.replace("fast M=4 T=24", "x"), "HOLD"),
        ("drop T21 (required)", good.replace("fast M=4 T=21", "x"), "FAILED"),
        ("T20 = 44", good.replace("T=20 Nmax by start j: [43, 43, 43, 43, 43]", "T=20 Nmax by start j: [44, 44, 44, 44, 44]"), "FAILED"),
        ("one start differs", good.replace("[107, 107, 107, 107, 107]", "[107, 107, 106, 107, 107]"), "FAILED"),
        ("control broken", good.replace("T=18 Nmax by start j: [27, 27, 27, 27, 27]", "T=18 Nmax by start j: [28, 28, 28, 28, 28]"), "VOID"),
    ]
    bad = 0
    for name, text, want in cases:
        got, _ = score(text)
        flag = "ok" if got == want else "MISMATCH"
        if got != want:
            bad += 1
        print(f"selftest {name}: {got} (want {want}) {flag}")
    print("SELFTEST", "PASS" if bad == 0 else "FAIL")
    return bad == 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        sys.exit(0 if selftest() else 1)
    log = sys.argv[1]
    with open(log, encoding="utf-8", errors="replace") as f:
        overall, lines = score(f.read())
    text = "\n".join(lines)
    print(text)
    with open(log.rsplit("/", 1)[0] + "/verdict.txt" if "/" in log else "verdict.txt", "w") as f:
        f.write(text + "\n")

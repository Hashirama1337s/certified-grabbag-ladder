"""BAR-GL5 verdict.   usage: verdict_gl5.py RUN_DIR   |   verdict_gl5.py --selftest DEV_RUN_DIR

Scores a run folder written by run_gl5.sh (grabbag channel, K = 2, feedback capacity C^fb_M, bits).
 A. CERTIFICATION (values seen in dev; NOT predictions): RC4, RC6, RC8 (sealed cert.py re-certifies pinned dev
    schemes), CE8, CE9 (rebuilt de Bruijn order-11 ceilings, re-checked here with the sealed qcert.check),
    MONO_fb_7to8, CONVEX_fb_c2..c5, CONVEX_nofb_c2..c4.
 B. REACH / COVERAGE test (unseen value): COV8, G8, STEP_fb_8to9 (a new route-2 floor at M = 8, R = 20 above the M = 9 ceiling).
 C. controls: SRC, PIN, C2, C3, C4a, C4b, N4_M8, N4_M9, N1_CE8, N1_CE9, X8, CONVEX_NULL, STEP_NULL, DET_CERT.
Only sealed-checker output is scored: floors from cert.py JSON through the identity chain (verdict VALID, checker M,
R, D == plan, scheme sha now == sha recorded BEFORE the checker ran, checker output sha now == sha recorded after
it, exact/decimal agree); ceilings by re-running qcert.check here. Sealed-source brackets are the decimals printed in
BAR-GL5 Sec. 3 (constants below); SRC checks that each pinned sealed file holds exactly those values.
Every comparison is in exact rationals; every gate is a strict bool; every item is wrapped (an error FAILS that item
only, recorded with its message); VERDICT.json is always written; json.dump has no default=str; printed margins
are rounded OUTWARD with Decimal (a lower bound ROUND_FLOOR, an upper bound ROUND_CEILING). Refuses python -O. No
bare asserts."""
import sys, os, re, json, hashlib, shutil, tempfile, traceback, copy
from fractions import Fraction as Fr
from decimal import Decimal, getcontext, ROUND_FLOOR, ROUND_CEILING

if not __debug__:
    raise SystemExit("verdict_gl5.py refuses to run under python -O")
getcontext().prec = 80

G5 = "<LAB>/ladder/gl5"
B = "<LAB>/ladder/gl4b"
G1 = "<LAB>/ladder/gl1"
G3A = "<LAB>/ladder/gl3a"
G3F = G3A + "/floor"
G3B = "<LAB>/ladder/gl3b/seal"
G5D = "<LAB>/ladder/gl5dev"
B4 = B + "/seal/runs/GL4B-20261219-091453"
GL4RUN = "<LAB>/gl4_runs/GL4-20261219-075444"
PUBK = "<V1-FLOOR>"
sys.path.insert(0, G3A)
import qcert                      # noqa: E402  sealed GL3A ceiling checker (two log engines)
import null_r1                    # noqa: E402  sealed GL3A R = 1 closed form
import flint                      # noqa: E402
flint.ctx.cap = 10
flint.ctx.prec = 192

PINS = {
    B + "/rsdp.py": "98935670958c92e5f1cd500d7af1455a092a2251f913260b484ccf06b84d8cf4",
    B + "/design_gl4b.py": "bf054bdfca863f7e22721f7f3b7b7caab98622dd7b4d4006d9e465d054f70df8",
    G3F + "/cert.py": "ec57adf720eee0cd54f186e8fc653a95d6a9adb1968db83ea2e2c006d99e5972",
    G1 + "/cert.py": "ec57adf720eee0cd54f186e8fc653a95d6a9adb1968db83ea2e2c006d99e5972",
    G3F + "/make_scheme.py": "0c9bc8f09f149d93e8ed302e92e5e8a4ae633f506928d3e6f08b1cd54428f361",
    B + "/seal/gl4butil.py": "5cc6e94b113832c3c1196f64c10f477450c43e1e3690b7ec2a6e58d617ae58ab",
    G3A + "/null_r1.py": "b17737a94c27c3db0d4778eeb10623e62b1ff53c42f59b45f368ec6a29cb4143",
    G3A + "/qcert.py": "bf07c602e3f7b5322c9eb3307827c20baa722fa07abe0009615660984cfd0128",
    G3A + "/qg.py": "16c5e35da0a0338740ad365ef9c38b7a2714b1f5257813b7adbfccf9797602df",
    G3A + "/primal.py": "06f32776ad8411d7117fe8b163f38d42b559c321b405008e69f4fae8edfd5bf3",
    G3A + "/graphs.py": "515d9ec5750ae3335316eb4dda68b42f28e3bed2d68c106ecb932497acf58273",
    G3A + "/ceil_float.py": "392384742b02c7e9ace6e996545c6da1c172ebc461587492a8230cc36a9bc9ed",
    G3A + "/mkcert.py": "ee89e6a83d751e1344af5d496087e7526ee8e2b227c65de11e633a20aa759b6a",
    G1 + "/dp_M1_N120_L21.npz": "09995413aa6fabdd9591b9247b599fc47b5b92604dded1edec45f14cf11913dc",
    G3F + "/dp_M3_N48_L5.npz": "c01687dd55ca98f1b925cfbb81477216f1302af238082761f23b8e9d686a3333",
    G1 + "/dp_M3_N36_L6.npz": "2ff17f60c7612b0030c23b267d3bbc4570828c7fef11f8e3ff3a8b1acb7fd84f",
    G5D + "/dp_M8_N10_L2.npz": "c660f0cb329ff0ef5d2a3d780f2897cd32b7cb69785388a11107ad27596ec728",
    B + "/dev/r130/rs_M4_R130.json": "299f8fe6286dbf02014fe67652070e980604b3f7b0e772a94c4d3731db3218da",
    G5D + "/m6r32/rs_M6_R32.json": "be8b492782c079aa8fc95ecbb028fc640d8e92f22d65950293a39e146f22de76",
    G5D + "/rs_M8_R16.json": "7e4f908f14ec59fb4feb921cc2437a3f1930ce9659fd0ff3ec10c6a75a7c4616",
    G5D + "/fb_ceil_M8.json": "5df8bcb0f8fecae6c63ecc4483db1a57fdeabeafc7e93399cbbedd30b981465f",
    G5D + "/fb_ceil_M9.json": "a3b6e3fc024239d259bbc644b175f6c64a9dc01281bf84cc84c4e6a9d002922e",
    B + "/dev/rs_M4_R80.json": "d51f5a02bbb43d713dd5a5ed79c478f8ce39369de2265a77dec4eddca2ba3529",
    G3A + "/pred_gl3a.json": "9bf52cd23f97d9a894caedd68e58f1842f45e1c0f9bf695e14547c6846f48dd9",
    G3B + "/plan_gl3b.json": "1d22f5638c1b460e9799f77d413dc7f7ea8413492214f1212d7753e705a262b0",
    B4 + "/VERDICT.json": "ccef17540d5af972124fc61872d2bbe54a02c525be06e4e6b1df24d16a36b08c",
    B4 + "/c1.cert.json": "a537c9b8bd6f71b8067ab042ba2760d2201c4ec781c407816d69ecb90e1a56eb",
    B4 + "/c2.cert.json": "d03aac5a747908615be90b6f5b7a4e1b9062d1a21736ef9dbb4f0d901d6d1bef",
    B4 + "/m5.cert.json": "975c1229bade46cc03fd618082843f576d290085ae3b4b7e770e82ce2c2ee8c6",
    B4 + "/m6.cert.json": "116bee05b9f639006181d7f14546e8a0b821ab5517359563cfc94aff072871b7",
    B4 + "/m7.cert.json": "e0146c90f9e7189690d8d667a029cec3e4986a892e5f71308abd3f9eed420fa0",
    GL4RUN + "/VERDICT.json": "9b02075c55bfc378b371efdb7cfb3bb0e947de2d40d716d1aaadec2afe6ca8db",
    "<LAB>/ladder/gl3b/ceil_opt.py": "ed37fc2e54a7a952b5f6df2feac8b8ce87d84e6488e06e8b7142ff5cb2fe977c",
    "<LAB>/ladder/gl3b/gbm.py": "f02e9eba373cd857f532385d46d023c8d269d6993a3563de09bab0a88778f8e0",
    G3B + "/floor_cert.py": "a15a7a0fa463b95cdcb71492927a1c20301fe96a712b193df846d14103688251",
    "<LAB>/ladder/gl2/seal/verify_collapsed_gb.py": "d616f2fc8e6f06c37fdf7f3958b318d44c7fd4a8d2cdd34a6331c8c15171abc0",
    "<LAB>/ladder/gl4/gl4util.py": "abf53ca6e58cf708ff476dfd45be82721e44dac6625519074b5e20555d15f3f3",
    GL4RUN + "/inputs/M8.txt": "8392feb4fc22e929c5e8d5a119c9cfbb14296b4e63d3d2e499795c1a4a8a6c49",
    GL4RUN + "/T/M9_k9.npy": "ddf0bee715d5ebe12a803b12d837761acf13106896ed5907d91169cd34d0b46e",
    G5 + "/dev/nofb/nf_ceil_M9_k10.json": "85aea954946cbbd65735fc7eb344da2e0e8d7b6823f53eb93334ad35634a69ee",
    PUBK + "/cert_backward2.py": "a7a0ae2477ec8807eebdd6e579a65878796b3eee9e64616d1f19fb0058cd87dd",
    PUBK + "/trapcommon.py": "0146463961db72fabbc6758e86129fcc08376b1b1e073fecb6cc7163e1691023",
    G5 + "/pred_gl5.py": "644c9ad033f0f95d8a894d85a5e0ae20ca7f6bae3d203640cd9c39518da55c8e",
    G5 + "/run_gl5.sh": "d1db6375e5ba190cdd7b001c6d9e6c6299641bceb8a641a09c322c1404602480",
}
D_PLAN = 1073741824
RC_MAIN = (f"4,{B}/dev/r130/rs_M4_R130.json,130 6,{G5D}/m6r32/rs_M6_R32.json,32 8,{G5D}/rs_M8_R16.json,16")
CEIL_MAIN = "8:11 9:11"
ITEM_MAIN = f"8,8,{G5D}/dp_M8_N10_L2.npz,20,12"
NFC_MAIN = "9,10,540"
NFF_MAIN = "8,22"
NF_L8_VALUE = "0.18486606894760"      # GL4 f_M8 endpoint on the same pinned input, N = 22 (seen; re-certified here)
NF_U9_DEV = "0.184020773009"        # dev k = 10 Instrument A rho_up (12 dp, rounded UP; seen)
A_HEAD = re.compile(r"^cert \S+: M=(\d+) K=(\d+) k=(\d+) states=\d+ state-actions=\d+ \(all checked\); T rows in open simplex: PASS", re.M)
A_EXACT = re.compile(r"rho_up exact = (\d+)/(\d+)")
F_HEAD = re.compile(r"^floor_cert: M=(\d+) K=2 input=(\S+) \(sha256 (\w+)\) N=(\d+)\s*$", re.M)
N1_REASON = "claimed rho below the rho the inequalities need"   # qcert.py:168
F_END = re.compile(r"^\s*CERTIFIED L_N >= (0\.\d{14}) \(rounded DOWN\)\s*$", re.M)
KERNEL = re.compile(r"published kernel sha256 (\w{16}), trapcommon (\w{16})")
RC_PLAN = {4: dict(M=4, R=130, path=B + "/dev/r130/rs_M4_R130.json", value="0.388140462302"),
           6: dict(M=6, R=32, path=G5D + "/m6r32/rs_M6_R32.json", value="0.302574293220"),
           8: dict(M=8, R=16, path=G5D + "/rs_M8_R16.json", value="0.241763765600")}
DEV_CEIL = {8: G5D + "/fb_ceil_M8.json", 9: G5D + "/fb_ceil_M9.json"}
DEV_CEIL_SHA = {M: PINS[p] for M, p in DEV_CEIL.items()}
DEV_CEIL_VALUE = {8: "0.261608372434", 9: "0.243461463557"}      # dev mkcert values (descriptive equality)

# ---- sealed-source comparators (printed in BAR-GL5 Sec. 3; SRC checks the pinned files hold exactly these) ----
GL3A_L = {1: "0.694241912910", 2: "0.542469330153", 3: "0.450084610960", 4: "0.384976321823", 5: "0.335408556844"}
GL3A_U = {1: "0.694241913632", 2: "0.542481386712", 3: "0.450586845460", 4: "0.389115410535", 5: "0.344137028314"}
GL3B_L = {1: "0.574129234755", 2: "0.426932512651", 3: "0.345541003226", 4: "0.292468482302", 5: "0.254096021261",
          6: "0.225326042222"}                     # M = 1: PF_LB1 as_floor (in-bar re-run of the published floor input)
GL3B_U = {2: "0.427475512427", 3: "0.347241035585", 4: "0.296025766263", 5: "0.262410943263", 6: "0.236814847514"}
GL4B_CERT = {"c1": (4, 80, "0.387935272976"), "c2": (1, 1000, "0.694232979408"), "m5": (5, 48, "0.340514948076"),
             "m6": (6, 24, "0.299420298303"), "m7": (7, 18, "0.266714740095")}
# GL4 (db05975881, settled FAILED on coverage; these items passed): DESCRIPTIVE ONLY, never scored
GL4_FB_U = {6: "0.310520231557", 7: "0.283599151130"}
GL4_NF = {4: ("0.292637950503", "0.295564948603"), 5: ("0.254471458512", "0.260158680630"),
          6: ("0.225891354109", "0.233525355888"), 7: ("0.203085761207", "0.213191165595"),
          8: ("0.184866068948", "0.198979478265"), 9: ("0.169810779378", "0.185829924858")}
GL4_U_PAD = Fr(1, 10 ** 12)    # GL4 printed its U column rounded to nearest; +1e-12 makes it an outward upper end

LOG2PHI_FLOOR12 = "0.694241913630"
C2_BELOW = Fr(1, 10 ** 4)
MUT_REASON = "weights do not sum to 1"
DET_SHA = "3327a797124450584985fca2d7b2b8ebb4e4a3aa714ef9617356ce80888088b2"
L8_PRED_BAND = ("0.244574", "0.247720")     # descriptive: the design seat's predicted range for the new M = 8 floor
EXPECT = {"MONO_fb_7to8": "0.005106367661", "CONVEX_fb_c2": "0.059354816944", "CONVEX_fb_c3": "0.029436101535",
          "CONVEX_fb_c4": "0.012368737966", "CONVEX_fb_c5": "0.002440698894", "CONVEX_nofb_c2": "0.064719213127",
          "CONVEX_nofb_c3": "0.024918923783", "CONVEX_nofb_c4": "0.007585491961"}   # descriptive: dev-seen margins


class Bad(Exception):
    pass


def need(c, m):
    if not c:
        raise Bad(m)


def sb(v, name):
    if isinstance(v, bool):
        return v
    raise TypeError(f"gate {name}={v!r} is {type(v).__name__}, not bool")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def dec(x, nd, up):
    q = Decimal(x.numerator) / Decimal(x.denominator)
    return format(q.quantize(Decimal(1).scaleb(-nd), rounding=ROUND_CEILING if up else ROUND_FLOOR), "f")


def Q(s):
    need(isinstance(s, str), f"decimal string expected, got {type(s).__name__}")
    return Fr(Decimal(s))


def read_sha_file(p):
    need(os.path.isfile(p), f"missing sha record {os.path.basename(p)}")
    t = open(p).read().strip()
    need(len(t) == 64 and all(c in "0123456789abcdef" for c in t), f"malformed sha record {os.path.basename(p)}")
    return t


def load_json(p):
    need(os.path.isfile(p), f"missing {os.path.basename(p)}")
    return json.load(open(p))


def exact_bounds(ball):
    m, e = ball.mid().man_exp()
    r, re_ = ball.rad().man_exp()
    mid = Fr(int(m)) * Fr(2) ** int(e)
    rad = Fr(int(r)) * Fr(2) ** int(re_)
    return mid - rad, mid + rad


# ---- the two scoring primitives (the nulls below attack exactly these) ----
def convex_lb(Lm, U, Lp):
    """certified lower bound on C_{M-1} - 2 C_M + C_{M+1} from floors L_{M-1}, L_{M+1} and ceiling U_M"""
    return Lm - 2 * U + Lp


def strict_gt(a, b):
    return bool(a > b)


def qcheck(cert):            # sealed qcert.check (the selftest replaces this name with a stub)
    return qcert.check(cert)


def certified(run, stem, M, R, scheme_path=None, scheme_sha_expected=None):
    """the identity chain; returns (exact certified floor, checker JSON)"""
    sp_ = scheme_path or os.path.join(run, stem + ".scheme.json")
    rec = read_sha_file(os.path.join(run, stem + ".scheme.sha"))
    need(os.path.isfile(sp_), f"{stem}: scheme file missing")
    now = sha(sp_)
    need(now == rec, f"{stem}: scheme sha now {now[:12]} != recorded {rec[:12]}")
    if scheme_sha_expected is not None:
        need(rec == scheme_sha_expected, f"{stem}: scheme sha {rec[:12]} != pinned {scheme_sha_expected[:12]}")
    sch = load_json(sp_)
    need(type(sch.get("M")) is int and sch["M"] == M, f"{stem}: scheme M {sch.get('M')!r} != target {M}")
    cp = os.path.join(run, stem + ".cert.json")
    c = load_json(cp)
    crec = read_sha_file(os.path.join(run, stem + ".cert.sha"))
    need(sha(cp) == crec, f"{stem}: checker output changed after the run")
    need(c.get("verdict") == "VALID", f"{stem}: checker verdict {c.get('verdict')!r} ({c.get('reason', '')})")
    for k, v in (("M", M), ("R", R), ("D", D_PLAN)):
        need(type(c.get(k)) is int and c[k] == v, f"{stem}: checker {k} {c.get(k)!r} != target {v}")
    need(type(c.get("points")) is int and type(c.get("reachable")) is int, f"{stem}: points/reachable fields")
    x = Fr(c["certified_lower_exact"])
    need(dec(x, 12, False) == c["certified_lower"], f"{stem}: exact / decimal mismatch")
    need(0 < x < 1, f"{stem}: floor outside (0, 1)")
    return x, c


def rd_text(p):
    need(os.path.isfile(p), f"missing {os.path.basename(p)}")
    return open(p, encoding="utf-8", errors="replace").read()


def rc_of(p):
    need(os.path.isfile(p + ".rc"), f"missing {os.path.basename(p)}.rc")
    return int(open(p + ".rc").read().strip())


def a_transcript(path, M, k):
    """Instrument A (sealed verify_collapsed_gb.py) transcript -> exact rho_up"""
    t = rd_text(path)
    h = A_HEAD.findall(t)
    need(len(h) == 1 and int(h[0][0]) == M and int(h[0][1]) == 2 and int(h[0][2]) == k, f"A header {h} not M={M} K=2 k={k}")
    ex = A_EXACT.findall(t)
    need(len(ex) == 1, "no exact rho_up")
    need("VERDICT: PASS" in t and rc_of(path) == 0, "Instrument A did not PASS")
    return Fr(int(ex[0][0]), int(ex[0][1]))


def f_transcript(path, M, N, inp):
    """sealed floor_cert transcript -> 14-dp floor endpoint (rounded DOWN by floor_cert)"""
    t = rd_text(path)
    h = F_HEAD.findall(t)
    need(len(h) == 1 and int(h[0][0]) == M and h[0][1] == inp and int(h[0][3]) == N, f"floor header {h}")
    need(len(h[0][2]) >= 16 and PINS[GL4RUN + "/inputs/" + inp].startswith(h[0][2]), f"floor input sha {h[0][2]} not the pinned {inp}")
    e = F_END.findall(t)
    need(len(e) == 1, "no CERTIFIED line")
    kk = KERNEL.findall(t)
    need(len(kk) == 1 and PINS[PUBK + "/cert_backward2.py"].startswith(kk[0][0])
         and PINS[PUBK + "/trapcommon.py"].startswith(kk[0][1]), f"published kernel line {kk} does not match pins")
    need("VERDICT: PASS" in t and rc_of(path) == 0, "floor_cert did not PASS")
    return e[0]


def parse_settings(st):
    """returns (main?, label, ceil plan {M: k}, item plan, nofb plan)"""
    main = (f"RC={RC_MAIN} " in st and f"CEIL={CEIL_MAIN} " in st and f"ITEM={ITEM_MAIN} " in st
            and f"NFC={NFC_MAIN} " in st and f"NFF={NFF_MAIN} " in st
            and "DEV=0 " in st and "PLANT=0 " in st)
    label = "" if main else ("PLANTED-" if "PLANT=0 " not in st else "DEV-")
    ceil = {}
    for tok in st.split("CEIL=")[1].split(" ITEM=")[0].split():
        m, k = tok.split(":")
        ceil[int(m)] = int(k)
    f = st.split("ITEM=")[1].split(" NFC=")[0].strip().split(",")
    item = dict(label=int(f[0]), M=int(f[1]), seed=f[2], R=int(f[3]), iters=int(f[4]))
    c = st.split("NFC=")[1].split(" NFF=")[0].strip().split(",")
    g = st.split("NFF=")[1].split(" D=")[0].strip().split(",")
    nf = dict(cM=int(c[0]), k=int(c[1]), fM=int(g[0]), N=int(g[1]))
    return main, label, ceil, item, nf


def score(run, selftest_settings=None):
    res = {"run": run.replace("\\", "/"), "items": {}, "brackets": {}, "descriptive": {}, "expected_false": []}
    items = res["items"]

    def item(name, scored, fn):
        try:
            ok, det = fn()
            items[name] = {"scored": scored, "pass": sb(ok, name), "detail": det}
        except Exception as e:     # an error fails this item only
            items[name] = {"scored": scored, "pass": False, "error": f"{type(e).__name__}: {e}"}

    def passed(name):
        return items.get(name, {}).get("pass") is True

    st = selftest_settings if selftest_settings is not None else open(os.path.join(run, "settings.txt")).read()
    main, label, ceil_plan, item_plan, nf_plan = parse_settings(st)
    res["label"] = label
    res["main_settings"] = main
    try:
        res["settle"] = {"verdict_gl5.py": sha(os.path.abspath(__file__)), "run_gl5.sh": sha(G5 + "/run_gl5.sh")}
    except Exception as e:
        res["settle"] = {"error": f"{type(e).__name__}: {e}"}

    # ---------------- C: pins and sealed sources ----------------
    def pin():
        h = {}
        for ln in open(os.path.join(run, "hashes.txt")).read().splitlines():
            parts = ln.split()
            if len(parts) == 2:
                h[parts[1].lstrip("*")] = parts[0]
        bad = [os.path.basename(p) for p, s in PINS.items() if h.get(p) != s or sha(p) != s]
        return len(bad) == 0, {"mismatch": bad, "n": len(PINS)}
    item("PIN", True, pin)

    def src():
        bad = []
        p = load_json(G3A + "/pred_gl3a.json")
        for M in GL3A_L:
            if p["L"][str(M)] != GL3A_L[M] or p["U"][str(M)] != GL3A_U[M]:
                bad.append(f"GL3A M={M}")
        pb = load_json(G3B + "/plan_gl3b.json")
        cl = {e["id"]: e["claim"] for e in pb["ceil"]}
        fl = {e["id"]: e["claim"] for e in pb["floor"]}
        for M in GL3B_U:
            if cl.get(f"U_M{M}") != GL3B_U[M]:
                bad.append(f"GL3B U M={M}")
        for M in GL3B_L:
            if M == 1:
                pf = [e for e in pb["pc_floor"] if e["id"] == "PF_LB1"]
                if len(pf) != 1 or pf[0].get("as_floor") != GL3B_L[1]:
                    bad.append("GL3B PF_LB1")
            elif fl.get(f"L_M{M}") != GL3B_L[M]:
                bad.append(f"GL3B L M={M}")
        v = load_json(B4 + "/VERDICT.json")
        if v.get("verdict") != "HOLD":
            bad.append("GL4B verdict not HOLD")
        for stem, (M, R, val) in GL4B_CERT.items():
            c = load_json(f"{B4}/{stem}.cert.json")
            if not (c.get("verdict") == "VALID" and c.get("M") == M and c.get("R") == R and c.get("D") == D_PLAN
                    and c.get("certified_lower") == val and dec(Fr(c["certified_lower_exact"]), 12, False) == val):
                bad.append(f"GL4B {stem}")
        for M in (5, 6, 7):
            if v.get("floors", {}).get(str(M)) != GL4B_CERT[f"m{M}"][2]:
                bad.append(f"GL4B floors[{M}]")
        for M in GL3A_L:
            need(Q(GL3A_L[M]) < Q(GL3A_U[M]), f"GL3A bracket inverted at {M}")
        return len(bad) == 0, {"mismatch": bad}
    item("SRC", True, src)

    # ---------------- C: controls ----------------
    def c2():
        x, c = certified(run, "c2", 1, 1000)
        top = Q(LOG2PHI_FLOOR12)
        return (x < top) and (x > top - C2_BELOW), {"certified_lower": c["certified_lower"],
                                                     "log2phi_floor12": LOG2PHI_FLOOR12,
                                                     "gap_below_upper": dec(top - x, 15, True)}
    item("C2", True, c2)

    l2 = Decimal(2).ln()
    cf = (Decimal(3).ln() / l2 - 1) * Decimal(3) / 8            # (3/8)(log2 3 - 1), 80 digits
    cf_lo, cf_hi = Fr(cf) - Fr(1, 10 ** 60), Fr(cf) + Fr(1, 10 ** 60)

    def c3():
        x, c = certified(run, "c3", 3, 48)
        ok1 = (x <= cf_hi) and (x >= cf_lo - Fr(1, 10 ** 12))
        ep = c.get("exact_pi")
        need(isinstance(ep, dict) and ep.get("ok") is True, "c3: exact_pi missing or not ok")
        ok2 = (Fr(ep["rate_lo_exact"]) <= cf_hi) and (Fr(ep["rate_hi_exact"]) >= cf_lo)
        return ok1 and ok2, {"certified_lower": c["certified_lower"], "closed_form_30": dec(Fr(cf), 30, False),
                             "floor_within_1e-12": ok1, "exact_pi_contains": ok2}
    item("C3", True, c3)

    def c3_valid():
        c = load_json(os.path.join(run, "c3.cert.json"))
        return c.get("verdict") == "VALID"

    def c4a():
        need(c3_valid(), "c4a: honest C3 scheme not VALID, so the mutation has no content")
        c = load_json(os.path.join(run, "c4a.cert.json"))
        r = c.get("reason", "")
        return (c.get("verdict") == "REJECT" and isinstance(r, str) and r.startswith("closure fails"),
                {"verdict": c.get("verdict"), "reason": r})
    item("C4a", True, c4a)

    def c4b():
        need(c3_valid(), "c4b: honest C3 scheme not VALID, so the mutation has no content")
        a = open(G3F + "/cert.py").read().split("\n")
        m = open(os.path.join(run, "c4b_cert_mut.py")).read().split("\n")
        need(len(a) == len(m), "c4b: mutated copy has a different line count")
        diff = [i for i in range(len(a)) if a[i] != m[i]]
        need(len(diff) == 1 and "GL4B MUTATION CONTROL" in m[diff[0]], f"c4b: mutated copy differs in {len(diff)} lines")
        c = load_json(os.path.join(run, "c4b.cert.json"))
        return (c.get("verdict") == "REJECT" and c.get("reason") == MUT_REASON,
                {"verdict": c.get("verdict"), "reason": c.get("reason")})
    item("C4b", True, c4b)

    for M in (8, 9):
        def n4(M=M):
            j = load_json(os.path.join(run, f"n4_M{M}.cert.json"))
            cf_lo4, cf_hi4 = exact_bounds(null_r1.closed(M))
            ep = j.get("exact_pi")
            need(isinstance(ep, dict), "exact_pi missing")
            lo, hi = Fr(ep["rate_lo_exact"]), Fr(ep["rate_hi_exact"])
            ok = (j.get("verdict") == "VALID" and j.get("M") == M and j.get("R") == 1 and ep.get("ok") is True
                  and lo <= cf_lo4 and cf_hi4 <= hi and hi - lo <= Fr(1, 10 ** 12)
                  and Fr(j["certified_lower_exact"]) <= lo)
            return ok, {"exact_pi": [ep.get("rate_lo"), ep.get("rate_hi")], "poisson": j.get("certified_lower"),
                        "closed_form_30": dec(cf_lo4, 30, False)}
        item(f"N4_M{M}", True, n4)

    # ---------------- A: re-certification of the pinned dev schemes ----------------
    rcx = {}
    for lab, pl in RC_PLAN.items():
        def rc(lab=lab, pl=pl):
            x, c = certified(run, f"rc{lab}", pl["M"], pl["R"], scheme_path=pl["path"],
                             scheme_sha_expected=PINS[pl["path"]])
            ok = c["certified_lower"] == pl["value"] and x == Q(pl["value"])
            if ok:
                rcx[lab] = x
            return ok, {"certified_lower": c["certified_lower"], "expected_dev": pl["value"], "points": c["points"]}
        item(f"RC{lab}", True, rc)

    # ---------------- A: feedback ceilings M = 8, 9 ----------------
    ceil = {}          # M -> list of (U, cert dict, source)
    for M in (8, 9):
        def ce(M=M):
            need(M in ceil_plan, f"no ceiling planned at M={M}")
            k = ceil_plan[M]
            cp = os.path.join(run, "certs", f"fb_ceil_M{M}.json")
            need(sha(cp) == read_sha_file(os.path.join(run, f"ceil_M{M}.sha")), "ceiling cert changed after the run")
            cert = load_json(cp)
            v, info = qcheck(cert)
            ok_run = (v == "VALID" and info.get("M") == M and info.get("nodes") == 2 ** k)
            got = []
            if ok_run:
                got.append((Q(info["certified_upper"]), cert, "run"))
                ceil[M] = got
            v2, info2, ok_dev = "not checked", {}, False
            try:      # the pinned dev certificate is a second, independent source; its failure keeps the run one
                need(sha(DEV_CEIL[M]) == DEV_CEIL_SHA[M], "pinned dev ceiling sha changed")
                dcert = load_json(DEV_CEIL[M])
                v2, info2 = qcheck(dcert)
                ok_dev = (v2 == "VALID" and info2.get("M") == M and info2.get("nodes") == 2048)
                if ok_dev:
                    got.append((Q(info2["certified_upper"]), dcert, "dev_pinned"))
                    ceil[M] = got
            except Exception as e:
                v2 = f"{type(e).__name__}: {e}"
            return ok_run and ok_dev, {"run": {"verdict": v, "U": info.get("certified_upper"), "nodes": info.get("nodes")},
                                       "dev_pinned": {"verdict": v2, "U": info2.get("certified_upper")}}
        item(f"CE{M}", True, ce)

        def n1(M=M):
            need(M in ceil, "no valid ceiling certificate to attack")
            out = {}
            okall = True
            for U, cert, srcname in ceil[M]:
                t = copy.deepcopy(cert)
                t["rho"] = format(Decimal(U.numerator) / Decimal(U.denominator) - Decimal("1e-12"), "f")
                v, inf = qcheck(t)
                rj = v == "REJECT" and isinstance(inf, dict) and inf.get("reason") == N1_REASON
                out["null_" + srcname + "_accepted"] = not rj
                okall = okall and rj
            return okall, out
        item(f"N1_CE{M}", True, n1)

    def best_U(M):
        need(M in ceil and len(ceil[M]) > 0, f"no valid ceiling at M={M}")
        return min(u for u, _, _ in ceil[M])

    # ---------------- B: the new route-2 floor at M = 8 ----------------
    newL8 = {}

    def cov8():
        x, c = certified(run, f"m{item_plan['label']}", item_plan["M"], item_plan["R"])
        newL8["x"] = x
        return True, {"M": c["M"], "R": c["R"], "points": c["points"], "certified_lower": c["certified_lower"]}
    item("COV8", True, cov8)

    def g8():
        need("x" in newL8, "no certified new M=8 floor")
        base = Q(RC_PLAN[8]["value"])
        return strict_gt(newL8["x"], base), {"L8_new": dec(newL8["x"], 12, False), "L8_R16": RC_PLAN[8]["value"],
                                             "gain": dec(newL8["x"] - base, 12, False)}
    item("G8", True, g8)

    # ---------------- brackets (best certified; every source named) ----------------
    fbL = {1: [(Q(GL4B_CERT["c2"][2]), "GL4B c2.cert (sealed 51dd50b2c2, route 2, M=1 R=1000)")],
           2: [(Q(GL3A_L[2]), "GL3A pred_gl3a.json L (sealed eece89e8b1)")],
           3: [(Q(GL3A_L[3]), "GL3A pred_gl3a.json L")],
           4: [(Q(GL3A_L[4]), "GL3A pred_gl3a.json L"), (Q(GL4B_CERT["c1"][2]), "GL4B c1.cert (R=80)")],
           5: [(Q(GL3A_L[5]), "GL3A pred_gl3a.json L"), (Q(GL4B_CERT["m5"][2]), "GL4B m5.cert (R=48)")],
           6: [(Q(GL4B_CERT["m6"][2]), "GL4B m6.cert (R=24)")],
           7: [(Q(GL4B_CERT["m7"][2]), "GL4B m7.cert (R=18)")],
           8: []}
    if 4 in rcx:
        fbL[4].append((rcx[4], "GL5 RC4 (R=130)"))
    if 6 in rcx:
        fbL[6].append((rcx[6], "GL5 RC6 (R=32)"))
    if 8 in rcx:
        fbL[8].append((rcx[8], "GL5 RC8 (R=16)"))
    if "x" in newL8:
        fbL[8].append((newL8["x"], f"GL5 new M=8 (R={item_plan['R']})"))
    fbU = {M: [(Q(GL3A_U[M]), "GL3A pred_gl3a.json U")] for M in (1, 2, 3, 4, 5)}
    for M in (8, 9):
        if M in ceil:
            fbU[M] = [(u, f"GL5 CE{M} {s}") for u, _, s in ceil[M]]
    nfL = {M: [(Q(v), "GL3B plan_gl3b.json (sealed af12da87d9)" + (" PF_LB1" if M == 1 else ""))] for M, v in GL3B_L.items()}
    nfU = {M: [(Q(v), "GL3B plan_gl3b.json")] for M, v in GL3B_U.items()}

    def bestL(tab, M):
        need(M in tab and len(tab[M]) > 0, f"missing floor at M={M}")
        x = max(v for v, _ in tab[M])
        return x, [s for v, s in tab[M] if v == x][0]

    def bestUt(tab, M):
        need(M in tab and len(tab[M]) > 0, f"missing ceiling at M={M}")
        x = min(v for v, _ in tab[M])
        return x, [s for v, s in tab[M] if v == x][0]

    for nm, tl, tu in (("fb", fbL, fbU), ("nofb", nfL, nfU)):
        out = {}
        for M in sorted(set(tl) | set(tu)):
            e = {}
            if M in tl and tl[M]:
                x, s_ = bestL(tl, M); e["L"] = dec(x, 12, False); e["L_src"] = s_
            if M in tu and tu[M]:
                x, s_ = bestUt(tu, M); e["U"] = dec(x, 12, True); e["U_src"] = s_
            out[str(M)] = e
        res["brackets"][nm] = out

    # ---------------- A: no-feedback step 8 -> 9 (CERTIFICATION: values seen in dev) ----------------
    nfu, nfl = [], {}

    def nf_u9():
        k = nf_plan["k"]
        need(sha(os.path.join(run, "certs", f"nf_ceil_M9_k{k}.json")) == read_sha_file(os.path.join(run, "nf_ceil.sha")),
             "no-feedback ceiling cert changed after the run")
        det = {}
        ok = True
        for w, kk in (("run", k), ("dev", 10)):
            try:
                if w == "dev":
                    need(sha(G5 + "/dev/nofb/nf_ceil_M9_k10.json") == PINS[G5 + "/dev/nofb/nf_ceil_M9_k10.json"], "pinned dev sha")
                u = a_transcript(os.path.join(run, f"nf_a_{w}.out"), 9, kk)
                nfu.append((u, w))
                det[w] = dec(u, 12, True)
            except Exception as e:
                ok = False
                det[w] = f"{type(e).__name__}: {e}"
        return ok, det
    item("NF_U9", True, nf_u9)

    def nf_n1():
        need(len(nfu) > 0, "no accepted no-feedback ceiling to attack")
        out, ok = {}, True
        for u, w in nfu:
            p = os.path.join(run, f"nf_n1_{w}.out")
            t = rd_text(p)
            rej = rc_of(p) == 1 and "VERDICT: PASS" not in t and "REJECTED" in t
            out[f"null_{w}_claim_accepted"] = not rej
            ok = ok and rej
        return ok, out
    item("N1_NF9", True, nf_n1)

    def nf_l8():
        e = f_transcript(os.path.join(run, f"nf_f_M{nf_plan['fM']}.out"), 8, nf_plan["N"], "M8.txt")
        nfl["x"] = Q(e)
        return e == NF_L8_VALUE, {"endpoint": e, "expected": NF_L8_VALUE}
    item("NF_L8", True, nf_l8)

    def nf_n5():
        p = os.path.join(run, f"nf_n5_M{nf_plan['fM']}.out")
        t = rd_text(p)
        rej = rc_of(p) == 1 and "VERDICT: PASS" not in t and "REJECTED" in t
        return rej, {"null_claim_plus_1e-10_accepted": not rej}
    item("N5_NF8", True, nf_n5)

    def mono_nf89():
        need("x" in nfl and len(nfu) > 0, "missing bracket")
        U9 = min(u for u, _ in nfu)
        L8 = nfl["x"]
        return strict_gt(L8, U9), {"role": "CERTIFICATION (value seen in dev)", "L8_nofb": dec(L8, 14, False),
                                   "U9_nofb": dec(U9, 12, True), "margin": dec(L8 - U9, 12, False)}
    item("MONO_nofb_8to9", True, mono_nf89)

    # ---------------- A: certified strict decrease 7 -> 8 and consistency at M = 8 ----------------
    def mono78():
        L7, s7 = bestL(fbL, 7)
        U8, s8 = bestUt(fbU, 8)
        return strict_gt(L7, U8), {"role": "CERTIFICATION (value seen in dev)", "L7": dec(L7, 12, False), "L7_src": s7,
                                   "U8": dec(U8, 12, True), "U8_src": s8, "margin": dec(L7 - U8, 12, False)}
    item("MONO_fb_7to8", True, mono78)

    def x8():
        L8, s_ = bestL(fbL, 8)
        U8, _ = bestUt(fbU, 8)
        return L8 < U8, {"L8": dec(L8, 12, False), "U8": dec(U8, 12, True)}
    item("X8", True, x8)

    # ---------------- B: the unseen step 8 -> 9 ----------------
    def step89():
        need("x" in newL8, "no certified new M=8 floor (coverage)")
        L8, s8 = bestL(fbL, 8)
        U9, s9 = bestUt(fbU, 9)
        return strict_gt(L8, U9), {"role": "REACH / COVERAGE (unseen value; not evidence for the creep model)", "L8": dec(L8, 12, False), "L8_src": s8,
                                   "U9": dec(U9, 12, True), "U9_src": s9, "margin": dec(L8 - U9, 12, False)}
    item("STEP_fb_8to9", True, step89)

    # ---------------- A: convexity (second-difference lower bounds) ----------------
    def cvx(tl, tu, c):
        Lm, sm = bestL(tl, c - 1)
        U, su = bestUt(tu, c)
        Lp, sp_ = bestL(tl, c + 1)
        lb = convex_lb(Lm, U, Lp)
        return lb, {"L_prev": dec(Lm, 12, False), "L_prev_src": sm, "U": dec(U, 12, True), "U_src": su,
                    "L_next": dec(Lp, 12, False), "L_next_src": sp_, "lower_bound": dec(lb, 12, False)}

    for c in (2, 3, 4, 5):
        def cf_(c=c):
            lb, det = cvx(fbL, fbU, c)
            det["role"] = "CERTIFICATION (brackets seen in dev)" if c == 5 else \
                "CERTIFICATION, no new content (re-statement of sealed brackets: closes on GL3A/GL4B sealed numbers alone)"
            return strict_gt(lb, Fr(0)), det
        item(f"CONVEX_fb_c{c}", True, cf_)
    for c in (2, 3, 4):
        def cn_(c=c):
            lb, det = cvx(nfL, nfU, c)
            det["role"] = "CERTIFICATION, no new content (re-statement of sealed GL3B brackets)"
            return strict_gt(lb, Fr(0)), det
        item(f"CONVEX_nofb_c{c}", True, cn_)

    # ---------------- C: nulls on the two scoring primitives (each can fail) ----------------
    def convex_null():
        out = {}
        concave = {M: Fr(1, 2) - Fr(M, 100) - Fr(M * M, 1000) for M in range(1, 8)}
        linear = {M: Fr(1, 2) - Fr(M, 20) for M in range(1, 8)}
        convex = {M: Fr(1, M + 1) for M in range(1, 8)}
        for c in (2, 3, 4, 5):
            out[f"null_concave_c{c}_certified"] = strict_gt(convex_lb(concave[c - 1], concave[c], concave[c + 1]), Fr(0))
            out[f"null_linear_c{c}_certified"] = strict_gt(convex_lb(linear[c - 1], linear[c], linear[c + 1]), Fr(0))
        pos = all(strict_gt(convex_lb(convex[c - 1], convex[c], convex[c + 1]), Fr(0)) for c in (2, 3, 4, 5))
        # adaptive plant at the SAME centre where the honest bound closes (doctrine #11): centre 5 on the real brackets
        lb5, _ = cvx(fbL, fbU, 5)
        need(lb5 > 0, "honest centre 5 does not close in this run, so the adaptive plant has no content")
        L4, _ = bestL(fbL, 4); U5, _ = bestUt(fbU, 5); L6, _ = bestL(fbL, 6)
        eps = Fr(1, 10 ** 15)
        out["null_U5_raised_certified"] = strict_gt(convex_lb(L4, U5 + lb5 / 2 + eps, L6), Fr(0))
        out["null_L6_lowered_certified"] = strict_gt(convex_lb(L4, U5, L6 - lb5 - eps), Fr(0))
        refused = not any(out.values())
        out["control_convex_positive_certified"] = pos
        return refused and pos, out
    item("CONVEX_NULL", True, convex_null)

    def step_null():
        L7, _ = bestL(fbL, 7)
        U8, _ = bestUt(fbU, 8)
        out = {"null_equal_accepted": strict_gt(L7, L7), "null_reversed_accepted": strict_gt(U8, L7),
               "null_L7_lowered_to_U8_accepted": strict_gt(U8, U8)}
        pos = strict_gt(L7, U8)       # the honest comparison must still pass (content)
        return (not any(out.values())) and pos, out
    item("STEP_NULL", True, step_null)

    # ---------------- C: determinism of the checker (byte-identical re-run, main runs only) ----------------
    if main or os.path.isfile(os.path.join(run, "det.cert.json")):
        def det_cert():
            p = os.path.join(run, "det.cert.json")
            need(sha(p) == read_sha_file(os.path.join(run, "det.cert.sha")), "det cert changed after the run")
            return sha(p) == PINS[B4 + "/c1.cert.json"], {"det_cert_sha": sha(p)[:16], "gl4b_c1_sha": PINS[B4 + "/c1.cert.json"][:16]}
        item("DET_CERT", True, det_cert)

    # ---------------- descriptive ----------------
    d = res["descriptive"]
    try:
        x = newL8.get("x")
        if x is not None:
            d["L8_in_predicted_band"] = bool(Q(L8_PRED_BAND[0]) <= x <= Q(L8_PRED_BAND[1]))
            d["L8_new"] = dec(x, 12, False)
        for M in (8, 9):
            if M in ceil:
                d[f"U{M}_run_equals_dev"] = any(s == "run" and dec(u, 12, True) == DEV_CEIL_VALUE[M] for u, _, s in ceil[M])
        L5, _ = bestL(fbL, 5); L6, _ = bestL(fbL, 6); L7, _ = bestL(fbL, 7)
        d["CONVEX_fb_c6_with_GL4_U6"] = dec(convex_lb(L5, Q(GL4_FB_U[6]), L7), 12, False)
        if fbL[8]:
            L8, _ = bestL(fbL, 8)
            d["CONVEX_fb_c7_with_GL4_U7"] = dec(convex_lb(L6, Q(GL4_FB_U[7]), L8), 12, False)
        d["CONVEX_fb_c2_with_GL3A_L1"] = dec(convex_lb(Q(GL3A_L[1]), Q(GL3A_U[2]), Q(GL3A_L[3])), 12, False)
        d["CONVEX_fb_c5_sealed_only"] = dec(convex_lb(Q(GL4B_CERT["c1"][2]), Q(GL3A_U[5]), Q(GL4B_CERT["m6"][2])), 12, False)
        nl = {M: Q(v) for M, v in GL3B_L.items()}
        nu = {M: Q(v) for M, v in GL3B_U.items()}
        for M, (a, b) in GL4_NF.items():
            nl[M] = max(nl.get(M, Fr(0)), Q(a))
            nu[M] = min(nu.get(M, Fr(1)), Q(b) + GL4_U_PAD)
        for c in (5, 6, 7, 8):
            d[f"CONVEX_nofb_c{c}_with_GL4"] = dec(convex_lb(nl[c - 1], nu[c], nl[c + 1]), 12, False)
        d["MONO_nofb_8to9_with_GL4_margin"] = dec(nl[8] - nu[9], 12, False)
        if nfu:
            d["NF_U9_run_equals_dev"] = any(w == "run" and dec(u, 12, True) == NF_U9_DEV for u, w in nfu)
        dp = os.path.join(run, "det.scheme.sha")
        if os.path.isfile(dp):
            d["DET_RSDP_byte_identical_to_rs_M3_R300"] = read_sha_file(dp) == DET_SHA
    except Exception as e:
        d["error"] = f"{type(e).__name__}: {e}"
    for k, v in d.items():
        if v is False:
            res["expected_false"].append(f"descriptive.{k}")

    scored = {k: v for k, v in items.items() if v["scored"]}
    allpass = all(v["pass"] is True for v in scored.values())
    res["scored_failures"] = sorted(k for k, v in scored.items() if v["pass"] is not True)
    res["verdict"] = label + ("HOLD" if (allpass and main) else "FAILED")
    return res


def write(run, res):
    json.dump(res, open(os.path.join(run, "VERDICT.json"), "w"), indent=1)
    for k, v in res["items"].items():
        print(f"{k:16s} {'scored' if v['scored'] else 'descr.'} {'PASS' if v['pass'] else 'FAIL'}  "
              + json.dumps(v.get("detail", v.get("error")))[:400])
    for k, v in res["descriptive"].items():
        print("descriptive", k, json.dumps(v))
    print("VERDICT", res["verdict"], "failures:", ", ".join(res["scored_failures"]) or "none")


# ---------------- selftest: plants on a synthetic main-like run built from a DEV run's real controls ----------------
def selftest(devrun):
    global qcheck, convex_lb, strict_gt
    real_q, real_cv, real_gt, real_dev, real_dsha = qcheck, convex_lb, strict_gt, dict(DEV_CEIL), dict(DEV_CEIL_SHA)
    base = tempfile.mkdtemp(prefix="gl5_selftest_")
    try:
        good = os.path.join(base, "good")
        os.makedirs(good)
        os.makedirs(os.path.join(good, "certs"))
        for f in os.listdir(devrun):
            if f.startswith(("c2.", "c3.", "c4a.", "c4b", "n4_", "rc")) or f == "hashes.txt":
                if os.path.isfile(os.path.join(devrun, f)):
                    shutil.copy(os.path.join(devrun, f), good)
        # synthetic NEW M = 8 floor (NOT data): 0.2460
        fake8 = Fr(2460, 10000)
        spath = os.path.join(good, "m8.scheme.json")
        json.dump({"M": 8, "R": 20, "D": D_PLAN, "points": [], "num": []}, open(spath, "w"))
        open(os.path.join(good, "m8.scheme.sha"), "w").write(sha(spath) + "\n")
        cp = os.path.join(good, "m8.cert.json")
        json.dump({"verdict": "VALID", "M": 8, "R": 20, "D": D_PLAN, "points": 10, "reachable": 10,
                   "certified_lower": dec(fake8, 12, False), "certified_lower_exact": str(fake8)}, open(cp, "w"))
        open(os.path.join(good, "m8.cert.sha"), "w").write(sha(cp) + "\n")
        # synthetic ceilings (stub checker): in-run and "pinned dev" files carry fake_U
        fakeU = {8: "0.261608372434", 9: "0.243461463557"}
        for M in (8, 9):
            p = os.path.join(good, "certs", f"fb_ceil_M{M}.json")
            json.dump({"fake_U": fakeU[M], "M": M}, open(p, "w"))
            open(os.path.join(good, f"ceil_M{M}.sha"), "w").write(sha(p) + "\n")
        devdir = os.path.join(base, "devceil")
        os.makedirs(devdir)
        for M in (8, 9):
            json.dump({"fake_U": fakeU[M], "M": M}, open(os.path.join(devdir, f"d{M}.json"), "w"))
        open(os.path.join(good, "det.cert.sha"), "w").write(PINS[B4 + "/c1.cert.json"] + "\n")
        shutil.copy(B4 + "/c1.cert.json", os.path.join(good, "det.cert.json"))
        open(os.path.join(good, "det.cert.sha"), "w").write(sha(os.path.join(good, "det.cert.json")) + "\n")
        open(os.path.join(good, "det.scheme.sha"), "w").write(DET_SHA + "\n")
        # no-feedback files: REAL transcripts (dev k = 10 probe, its null, GL4 f_M8 on the same input) + synthetic n5
        nfs = G5 + "/dev/nofb"
        shutil.copy(nfs + "/nf_ceil_M9_k10.json", os.path.join(good, "certs", "nf_ceil_M9_k10.json"))
        open(os.path.join(good, "nf_ceil.sha"), "w").write(sha(os.path.join(good, "certs", "nf_ceil_M9_k10.json")) + "\n")
        for w in ("run", "dev"):
            shutil.copy(nfs + "/a_M9_k10.out", os.path.join(good, f"nf_a_{w}.out"))
            open(os.path.join(good, f"nf_a_{w}.out.rc"), "w").write("0\n")
            shutil.copy(nfs + "/n1_M9_k10.out", os.path.join(good, f"nf_n1_{w}.out"))
            open(os.path.join(good, f"nf_n1_{w}.out.rc"), "w").write("1\n")
        shutil.copy(GL4RUN + "/f_M8.out", os.path.join(good, "nf_f_M8.out"))
        open(os.path.join(good, "nf_f_M8.out.rc"), "w").write("0\n")
        open(os.path.join(good, "nf_n5_M8.out"), "w").write("synthetic: claim REJECTED\nVERDICT: FAIL\n")
        open(os.path.join(good, "nf_n5_M8.out.rc"), "w").write("1\n")
        ST = f"TAG=x DEV=0 PLANT=0 RC={RC_MAIN} CEIL={CEIL_MAIN} ITEM={ITEM_MAIN} NFC={NFC_MAIN} NFF={NFF_MAIN} D={D_PLAN}\n"
        mode = {"n1_accepts": False, "invalid_run_M": None}

        def stub(cert):
            if "fake_U" not in cert:
                return real_q(cert)
            M = cert["M"]
            if "rho" in cert:     # an attack with a lowered claim
                if mode["n1_accepts"]:
                    return "VALID", {"M": M}
                return "REJECT", {"M": M, "reason": "unparseable certificate" if mode.get("n1_bad_reason") else N1_REASON}
            if mode["invalid_run_M"] == M and cert.get("run_copy"):
                return "REJECT", {"reason": "planted"}
            return "VALID", {"M": M, "nodes": 2048, "certified_upper": cert["fake_U"]}

        def set_dev_ceil(d):
            DEV_CEIL.clear(); DEV_CEIL.update({M: os.path.join(devdir, f"d{M}.json") for M in (8, 9)})
        qcheck = stub
        set_dev_ceil(None)
        for M in (8, 9):
            DEV_CEIL_SHA[M] = sha(DEV_CEIL[M])
        r0 = score(good, ST)
        out = {"baseline": r0["verdict"], "baseline_failures": r0["scored_failures"], "plants": {}}
        okall = r0["verdict"] == "HOLD"
        base_fail = set(r0["scored_failures"])

        def plant(name, fn, expect, st=ST, undo=None):
            d = os.path.join(base, name)
            shutil.copytree(good, d)
            fn(d)
            try:
                r = score(d, st)
            finally:
                if undo:
                    undo()
            newfail = set(r["scored_failures"]) - base_fail
            ok = (r["verdict"] != "HOLD") and newfail == set(expect)
            out["plants"][name] = {"verdict": r["verdict"], "expect_fail": sorted(expect), "new_failures": sorted(newfail),
                                   "ok": ok}
            return ok

        def edit(stem, **kw):
            def f(d):
                cp_ = os.path.join(d, f"{stem}.cert.json")
                c = json.load(open(cp_))
                c.update(kw)
                json.dump(c, open(cp_, "w"))
                open(os.path.join(d, f"{stem}.cert.sha"), "w").write(sha(cp_) + "\n")
            return f

        def set_floor(stem, x):
            return edit(stem, certified_lower=dec(x, 12, False), certified_lower_exact=str(x))

        def wrong_scheme_M(d):
            sp2 = os.path.join(d, "m8.scheme.json")
            s = json.load(open(sp2)); s["M"] = 7; json.dump(s, open(sp2, "w"))
            open(os.path.join(d, "m8.scheme.sha"), "w").write(sha(sp2) + "\n")

        def ceil_edit(M, U, mark_run=False):
            def f(d):
                p = os.path.join(d, "certs", f"fb_ceil_M{M}.json")
                c = {"fake_U": U, "M": M}
                if mark_run:
                    c["run_copy"] = True
                json.dump(c, open(p, "w"))
                open(os.path.join(d, f"ceil_M{M}.sha"), "w").write(sha(p) + "\n")
            return f

        def both_ceil_high(M, U):
            def f(d):
                ceil_edit(M, U)(d)
                json.dump({"fake_U": U, "M": M}, open(DEV_CEIL[M], "w"))
                DEV_CEIL_SHA[M] = sha(DEV_CEIL[M])
            return f

        def restore_dev():
            for M in (8, 9):
                json.dump({"fake_U": fakeU[M], "M": M}, open(DEV_CEIL[M], "w"))
                DEV_CEIL_SHA[M] = sha(DEV_CEIL[M])

        def rm(f):
            return lambda d: os.remove(os.path.join(d, f))

        def append_space(f):
            return lambda d: open(os.path.join(d, f), "a").write(" ")

        def n1_on(d):
            mode["n1_accepts"] = True

        def n1_off():
            mode["n1_accepts"] = False

        def inv_on(d):
            mode["invalid_run_M"] = 9
            ceil_edit(9, fakeU[9], mark_run=True)(d)

        def inv_off():
            mode["invalid_run_M"] = None

        def n4_off(d):
            p = os.path.join(d, "n4_M9.cert.json")
            c = json.load(open(p))
            c["exact_pi"]["rate_hi_exact"] = c["exact_pi"]["rate_lo_exact"]
            json.dump(c, open(p, "w"))

        def c2_above(d):
            set_floor("c2", Fr(694241913631, 10 ** 12))(d)

        def c3_off(d):
            set_floor("c3", Fr(21936093776, 10 ** 11))(d)

        def c4a_valid(d):
            json.dump({"verdict": "VALID"}, open(os.path.join(d, "c4a.cert.json"), "w"))

        def c4b_valid(d):
            json.dump({"verdict": "VALID"}, open(os.path.join(d, "c4b.cert.json"), "w"))

        def cv_broken(d):
            global convex_lb
            convex_lb = lambda Lm, U, Lp: Fr(1)          # noqa: E731  planted always-positive scorer

        def cv_restore():
            global convex_lb
            convex_lb = real_cv

        def gt_broken(d):
            global strict_gt
            strict_gt = lambda a, b: bool(a >= b)        # noqa: E731  planted non-strict comparison

        def gt_restore():
            global strict_gt
            strict_gt = real_gt

        def det_off(d):
            p = os.path.join(d, "det.cert.json")
            open(p, "a").write(" ")
            open(os.path.join(d, "det.cert.sha"), "w").write(sha(p) + "\n")

        B8 = ["COV8", "G8", "STEP_fb_8to9"]
        P = []
        P.append(plant("cert_wrong_M", edit("m8", M=7), B8))
        P.append(plant("scheme_wrong_M", wrong_scheme_M, B8))
        P.append(plant("scheme_sha_changed", append_space("m8.scheme.json"), B8))
        P.append(plant("cert_output_changed", append_space("m8.cert.json"), B8))
        P.append(plant("cert_REJECT", edit("m8", verdict="REJECT", reason="closure fails: planted"), B8))
        P.append(plant("cert_wrong_R", edit("m8", R=16), B8))
        P.append(plant("missing_item", rm("m8.cert.json"), B8))
        P.append(plant("L8_not_gain", set_floor("m8", Fr(2417, 10000)), ["G8", "STEP_fb_8to9"]))
        P.append(plant("L8_short_of_U9", set_floor("m8", Fr(2430, 10000)), ["STEP_fb_8to9"]))
        P.append(plant("L8_equal_U9", set_floor("m8", Q("0.243461463557")), ["STEP_fb_8to9"]))
        P.append(plant("L8_above_U8", set_floor("m8", Fr(2620, 10000)), ["X8"]))
        P.append(plant("U8_above_L7", both_ceil_high(8, "0.267000000000"), ["MONO_fb_7to8", "STEP_NULL"], undo=restore_dev))
        P.append(plant("U9_above_L8", both_ceil_high(9, "0.247000000000"), ["STEP_fb_8to9"], undo=restore_dev))
        P.append(plant("ceil_run_invalid", inv_on, ["CE9"], undo=inv_off))
        P.append(plant("ceil_null_accepted", n1_on, ["N1_CE8", "N1_CE9"], undo=n1_off))

        def n1r_on(d):
            mode["n1_bad_reason"] = True

        def n1r_off():
            mode["n1_bad_reason"] = False
        P.append(plant("ceil_null_rejected_for_wrong_reason", n1r_on, ["N1_CE8", "N1_CE9"], undo=n1r_off))
        P.append(plant("rc6_off", set_floor("rc6", Fr(2994, 10000)), ["RC6", "CONVEX_fb_c5", "CONVEX_NULL"]))
        P.append(plant("rc4_missing", rm("rc4.cert.json"), ["RC4"]))
        P.append(plant("rc8_wrong_R", edit("rc8", R=20), ["RC8"]))
        P.append(plant("c2_above_log2phi", c2_above, ["C2"]))
        P.append(plant("c3_off", c3_off, ["C3"]))
        P.append(plant("c4a_mutation_accepted", c4a_valid, ["C4a"]))
        P.append(plant("c4b_mutation_accepted", c4b_valid, ["C4b"]))
        P.append(plant("n4_closed_form_outside", n4_off, ["N4_M9"]))
        P.append(plant("convex_scorer_always_positive", cv_broken, ["CONVEX_NULL"], undo=cv_restore))
        P.append(plant("step_scorer_not_strict", gt_broken, ["STEP_NULL", "CONVEX_NULL"], undo=gt_restore))
        P.append(plant("det_cert_differs", det_off, ["DET_CERT"]))
        P.append(plant("hashes_missing", rm("hashes.txt"), ["PIN"]))

        def sub(f, a, b, rc=None):
            def g(d):
                p_ = os.path.join(d, f)
                t = open(p_).read()
                need(a in t, f"selftest: {a!r} not in {f}")
                open(p_, "w").write(t.replace(a, b))
                if rc is not None:
                    open(p_ + ".rc", "w").write(f"{rc}\n")
            return g

        def both(*fs):
            def g(d):
                for f_ in fs:
                    f_(d)
            return g
        RX = re.compile(r"rho_up exact = \d+/\d+")

        def nf_high(d):
            for w in ("run", "dev"):
                p_ = os.path.join(d, f"nf_a_{w}.out")
                t = open(p_).read()
                open(p_, "w").write(RX.sub("rho_up exact = 19/100", t))
        P.append(plant("nf_ceiling_above_L8", nf_high, ["MONO_nofb_8to9"]))
        P.append(plant("nf_ceil_null_accepted", both(sub("nf_n1_run.out", "VERDICT: FAIL", "VERDICT: PASS", rc=0)), ["N1_NF9"]))
        P.append(plant("nf_floor_endpoint_off", sub("nf_f_M8.out", "0.18486606894760 (rounded", "0.18486606894759 (rounded"), ["NF_L8"]))
        P.append(plant("nf_floor_kernel_mismatch", sub("nf_f_M8.out", "a7a0ae2477ec8807", "a7a0ae2477ec8808"), ["NF_L8", "MONO_nofb_8to9"]))
        P.append(plant("nf_floor_null_accepted", sub("nf_n5_M8.out", "VERDICT: FAIL", "VERDICT: PASS", rc=0), ["N5_NF8"]))
        P.append(plant("nf_run_header_wrong_k", sub("nf_a_run.out", " k=10 states", " k=9 states"), ["NF_U9"]))
        P.append(plant("nf_floor_input_sha_wrong", sub("nf_f_M8.out", "(sha256 8392feb4fc22e929)", "(sha256 8392feb4fc22e92a)"), ["NF_L8", "MONO_nofb_8to9"]))
        P.append(plant("pinned_dev_ceiling_changed", lambda d: open(DEV_CEIL[9], "a").write(" "), ["CE9"], undo=restore_dev))
        P.append(plant("dev_label", lambda d: None, [], st=ST.replace("DEV=0", "DEV=1")))
        P.append(plant("planted_label", lambda d: None, [], st=ST.replace("PLANT=0", "PLANT=2")))
        okall = okall and all(P)
        out["selftest_pass"] = bool(okall)
        print(json.dumps(out, indent=1))
        return 0 if okall else 1
    finally:
        qcheck, convex_lb, strict_gt = real_q, real_cv, real_gt
        DEV_CEIL.clear(); DEV_CEIL.update(real_dev)
        DEV_CEIL_SHA.clear(); DEV_CEIL_SHA.update(real_dsha)
        shutil.rmtree(base, ignore_errors=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == "--selftest":
        sys.exit(selftest(a[1]))
    if len(a) != 1:
        raise SystemExit(__doc__)
    try:
        r = score(a[0])
    except Exception:
        r = {"verdict": "FAILED", "fatal": traceback.format_exc(), "expected_false": []}
    write(a[0], r) if "items" in r else json.dump(r, open(os.path.join(a[0], "VERDICT.json"), "w"), indent=1)
    print("VERDICT", r["verdict"])

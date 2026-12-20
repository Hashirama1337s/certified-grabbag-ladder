"""BAR-GL1 verdict.  Re-runs cert.certify on every scheme file in the run folder (never trusts the
transcript), runs the referee's pinned second formulation (ref/indep.py, ref/indepf.py, ref/mc.py,
copied unmodified, sha-checked), then scores the sealed predictions.  usage:
    verdict_gl1.py RUN_DIR            -> writes RUN_DIR/VERDICT.json, prints HOLD / FAILED
    verdict_gl1.py --selftest         -> positive + negative tests of this script's own logic
"""
import sys, os, json, copy, math, random, re, hashlib, subprocess
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flint
flint.ctx.cap = 10
flint.ctx.prec = 160
import cert

U2 = Fr('0.542611074085')                     # sealed HOLD 54848262bc (seat B, certs/cert_M2_k12.json)
P1_FLOOR, P1_WIDTH = Fr('0.54240'), Fr('2.0e-4')
P1B_FLOOR, P1B_WIDTH, P1B_VALUE = Fr('0.54244'), Fr('1.60e-4'), '0.542452403149'
PC_TOL = Fr('1e-8')
N1_TOL = Fr('1e-12')
N5_RATE_TOL = Fr('0.003')
REF_TOL_HI = Fr('1.1e-12')                    # certified is a 12-decimal floor of the gain
REF_TOL_LO = Fr('1e-14')                      # float print of the referee's scipy route
REF_SHA = {'indep.py': 'a96a19f5812c4d5ee7e4ce864b869576675774998122fe0ba84f9d0353e6de2c',
           'indepf.py': 'b53ea7f9463cbf932c468622952e7477fcf661cf1cc88f4c4d93fba4bcd0d2aa',
           'mc.py': '94e1a88fdc86e97e7c722fb5397d32db7c687039dcdec7fe119eb90141fd87ef',
           'ex.py': '11e03ef9d0a467eef385f220e53307e06ec74404ac71a4fa4850b1d4d1e9f94d'}


def log2phi_ball():
    five = flint.arb(5)
    return ((1 + five.sqrt()) / 2).log() / flint.arb(2).log()


def half_closed_form():
    """1 - (3/4) h2(1/3), the rate of the u = 1/2 policy at M = 2 (all mass on one lattice point)."""
    return 1 - flint.arb(3) / 4 * cert.H2(Fr(1, 3))


def check_claim(claim, recomputed):
    c = Fr(claim)
    if c > U2:
        return 'REFUSED: claim above the sealed ceiling U_2'
    if c != Fr(recomputed):
        return 'REFUSED: claim differs from recomputation'
    return 'ACCEPTED'


def tamper_tests(sch):
    out = {}
    M = sch['M']; R = sch['R']
    starts = {tuple(R if i == s else 0 for i in range(M + 1)) for s in range(M + 1)}
    t = copy.deepcopy(sch)
    k = next(i for i, v in enumerate(t['points']) if tuple(v) not in starts)
    for key in ('points', 'num', 'h'):
        del t[key][k]
    out['deleted_point'] = cert.certify(t, 0)['verdict']
    t = copy.deepcopy(sch); t['num'][0][0] = t['D'] + 1
    out['numerator_above_D'] = cert.certify(t, 0)['verdict']
    t = copy.deepcopy(sch); t['points'][1] = [a + 1 if i == 0 else a for i, a in enumerate(t['points'][1])]
    out['point_off_simplex'] = cert.certify(t, 0)['verdict']
    t = copy.deepcopy(sch); t['h'][0] = float('nan')
    out['nan_in_h'] = cert.certify(t, 0)['verdict']
    return out


def ref_checked(refdir):
    bad = []
    for f, h in REF_SHA.items():
        with open(os.path.join(refdir, f), 'rb') as fh:
            if hashlib.sha256(fh.read()).hexdigest() != h:
                bad.append(f)
    return bad


def run_ref(refdir, script, *args):
    p = subprocess.run([sys.executable, os.path.join(refdir, script)] + [str(a) for a in args],
                       capture_output=True, text=True, timeout=540)
    return p.returncode, p.stdout


def score(run):
    ld = lambda f: json.load(open(os.path.join(run, f)))
    refdir = os.path.join(run, 'ref')
    res = {}
    pc = cert.certify(ld('scheme_M1_R16000.json'), 0)   # exact pi on 4680 M=1 states exceeds 10 min; REF indepf covers the PC
    m2 = cert.certify(ld('scheme_M2_R160.json'), 5000)
    m2b = cert.certify(ld('scheme_M2_R240.json'), 5000)
    m40 = cert.certify(ld('scheme_M2_R40.json'), 5000)
    nu = cert.certify(ld('null_M2_R80_half.json'), 5000)
    val = lambda x: Fr(x['certified_lower_exact']) if x['verdict'] == 'VALID' else None
    L1, L2, L2b, L40, LN = (val(x) for x in (pc, m2, m2b, m40, nu))
    phi_hi = cert.upper_exact(log2phi_ball())
    res['PC'] = dict(L1=pc.get('certified_lower'), exact_pi=pc.get('exact_pi'),
                     ok=L1 is not None and phi_hi - PC_TOL <= L1 <= phi_hi)

    def pin(L, floor, width):
        return L is not None and floor <= L <= U2 and U2 - L <= width
    res['P1'] = dict(L2=m2.get('certified_lower'), nats=m2.get('certified_lower_nats'),
                     width_upper=None if L2 is None else cert.ceil_str(U2 - L2, 9), ok=pin(L2, P1_FLOOR, P1_WIDTH))
    res['P1b'] = dict(L2=m2b.get('certified_lower'), nats=m2b.get('certified_lower_nats'),
                      width_upper=None if L2b is None else cert.ceil_str(U2 - L2b, 9),
                      ok=pin(L2b, P1B_FLOOR, P1B_WIDTH) and m2b.get('certified_lower') == P1B_VALUE)

    def pi_ok(c, L):
        ep = c.get('exact_pi', {})
        return bool(ep.get('ok')) and ep.get('consistent') is True and \
            abs(Fr(ep['rate_lo_exact']) - L) <= Fr('1e-12')
    res['P2'] = dict(R160=m2.get('exact_pi'), R240=m2b.get('exact_pi'),
                     ok=L2 is not None and L2b is not None and pi_ok(m2, L2) and pi_ok(m2b, L2b))
    # N1: closed form content test
    cf = half_closed_form()
    ep = nu.get('exact_pi', {})
    res['N1'] = dict(Lhalf=nu.get('certified_lower'), closed_form_lo=cert.floor_str(cert.lower_exact(cf), 15),
                     ok=LN is not None and abs(LN - cert.lower_exact(cf)) <= N1_TOL and bool(ep.get('ok')) and
                     Fr(ep['rate_lo_exact']) <= cert.upper_exact(cf) and Fr(ep['rate_hi_exact']) >= cert.lower_exact(cf))
    tt = tamper_tests(ld('scheme_M2_R160.json'))
    res['N2'] = dict(tamper=tt, ok=all(v == 'REJECT' for v in tt.values()))
    tr = ld('cert_M2_R160.json')
    fake_hi = check_claim('0.5427', m2['certified_lower_exact'])
    fake_mid = check_claim('0.5425', m2['certified_lower_exact'])
    own = check_claim(tr['certified_lower_exact'], m2['certified_lower_exact'])
    res['N3'] = dict(fake_above_ceiling=fake_hi, fake_unsupported=fake_mid, own_transcript=own,
                     ok=fake_hi.startswith('REFUSED') and fake_mid.startswith('REFUSED') and own == 'ACCEPTED')
    # N4: random h cannot inflate the Poisson minimum above the exact-pi rate
    rng = random.Random(20261218)
    t = ld('scheme_M2_R160.json'); t['h'] = [rng.uniform(-5, 5) for _ in t['h']]
    c4 = cert.certify(t, 0)
    hi160 = Fr(m2['exact_pi']['rate_hi_exact'])
    res['N4'] = dict(random_h_cert=c4.get('certified_lower'),
                     ok=c4['verdict'] == 'VALID' and Fr(c4['certified_lower_exact']) <= hi160)
    # second formulation (referee's pinned code) + N5 physical simulation
    bad = ref_checked(refdir)
    ag = dict(sha_mismatch=bad)
    okR = not bad
    if okR:
        rc, outp = run_ref(refdir, 'indep.py', os.path.join(run, 'scheme_M2_R40.json'), 40)
        m = re.search(r'gain rho\s+([0-9.]+)', outp)
        okR &= rc == 0 and m is not None and L40 is not None and \
            abs(Fr(m.group(1)) - Fr(m40['exact_pi']['rate_lo_exact'])) <= Fr('1e-20')
        ag['indep_R40'] = m.group(1) if m else outp[-300:]
        for f, L in (('scheme_M2_R160.json', L2), ('scheme_M2_R240.json', L2b), ('scheme_M1_R16000.json', L1)):
            rc, outp = run_ref(refdir, 'indepf.py', os.path.join(run, f))
            m = re.search(r'gain=([0-9.]+)', outp)
            g = Fr(m.group(1)) if m else None
            okR &= rc == 0 and g is not None and L is not None and -REF_TOL_LO <= g - L <= REF_TOL_HI
            ag['indepf_' + f] = m.group(1) if m else outp[-300:]
    res['REF'] = dict(agreement=ag, ok=bool(okR))
    ok5 = False; n5 = {}
    if not bad:
        rc, outp = run_ref(refdir, 'mc.py', os.path.join(run, 'scheme_M2_R40.json'), 400000, 11)
        mr = re.search(r'actual DI rate estimate ([0-9.]+)', outp)
        mc = re.search(r'chi2 ([0-9.]+) on ~(\d+) dof', outp)
        if rc == 0 and mr and mc and L40 is not None:
            rate, chi, dof = Fr(mr.group(1)), float(mc.group(1)), int(mc.group(2))
            n5 = dict(rate=mr.group(1), chi2=mc.group(1), dof=dof)
            ok5 = (chi <= dof + 4 * math.sqrt(2 * dof)) and L40 - N5_RATE_TOL <= rate <= U2 + N5_RATE_TOL \
                and 'VIOLATION' not in outp
        else:
            n5 = dict(raw=outp[-300:])
    res['N5'] = dict(n5, ok=ok5)
    keys = ('PC', 'P1', 'P1b', 'P2', 'N1', 'N2', 'N3', 'N4', 'N5', 'REF')
    res['verdict'] = 'HOLD' if all(res[k]['ok'] for k in keys) else 'FAILED'
    return res


def selftest():
    """Builds tiny schemes from scratch (constant policies, closure by BFS with cert.split)."""
    def build(M, R, D, numfun):
        n = M + 1
        starts = [tuple(R if i == s else 0 for i in range(n)) for s in range(n)]
        pts = list(starts); idx = {v: i for i, v in enumerate(pts)}; num = []
        i = 0
        while i < len(pts):
            v = pts[i]; u = numfun(v); num.append(u)
            b = [Fr(a, R) for a in v]
            for y in (0, 1):
                nb = [Fr(0)] * n
                for s in range(n):
                    for x in (0, 1):
                        px = Fr(u[s], D) if x else 1 - Fr(u[s], D); w = Fr(s + x, M + 1); py = w if y else 1 - w
                        if 0 <= s + x - y <= M: nb[s + x - y] += b[s] * px * py
                tot = sum(nb)
                if tot == 0: continue
                for vv, _ in cert.split([z / tot for z in nb], R, M):
                    if vv not in idx: idx[vv] = len(pts); pts.append(vv)
            i += 1
        return dict(M=M, R=R, D=D, points=[list(p) for p in pts], num=num, h=[0.0] * len(pts))
    ok = True
    s1 = build(1, 8, 4, lambda v: [2, 2])
    c1 = cert.certify(s1, 400)
    ok &= c1['verdict'] == 'VALID' and c1['exact_pi']['ok']
    ok &= Fr(c1['certified_lower_exact']) <= Fr(c1['exact_pi']['rate_hi_exact'])
    ok &= Fr(c1['certified_lower_exact']) <= cert.upper_exact(log2phi_ball())
    s2 = build(2, 6, 4, lambda v: [1, 2, 3])
    tt = tamper_tests(s2)
    ok &= all(v == 'REJECT' for v in tt.values())
    c2 = cert.certify(s2, 400)
    ok &= check_claim('0.6', c2['certified_lower_exact']).startswith('REFUSED')
    ok &= check_claim(c2['certified_lower_exact'], c2['certified_lower_exact']) == 'ACCEPTED'
    ok &= check_claim('0.5427', '0.5427').startswith('REFUSED')
    ok &= Fr(cert.certify(build(1, 12, 8, lambda v: [5, 3]), 0)['certified_lower_exact']) < Fr('0.6942419136')
    # half policy at M = 2 equals its closed form (N1 logic) on a small lattice
    c3 = cert.certify(build(2, 80, 2, lambda v: [1, 1, 1]), 400)
    cf = half_closed_form()
    ok &= abs(Fr(c3['exact_pi']['rate_lo_exact']) - cert.lower_exact(cf)) <= N1_TOL   # h = 0 here, so use the exact-pi route
    # a wrong closed form must fail the N1 comparison
    ok &= not abs(Fr(c3['exact_pi']['rate_lo_exact']) - (cert.lower_exact(cf) + Fr('1e-9'))) <= N1_TOL
    # malformed inputs are REJECT, never a crash
    ok &= cert.certify(None, 0)['verdict'] == 'REJECT'
    ok &= cert.certify(dict(M=2, R=6, D=4, points=[[6, 0, 0]], num=[[1, 1, 1]], h=['x']), 0)['verdict'] == 'REJECT'
    # outward printing: floor and ceiling bracket a value
    ok &= cert.floor_str(Fr(2, 3), 3) == '0.666' and cert.ceil_str(Fr(2, 3), 3) == '0.667'
    print('SELFTEST', 'PASS' if ok else 'FAIL', tt)
    return ok


if __name__ == '__main__':
    if sys.flags.optimize:
        sys.exit('verdict_gl1.py refuses to run under python -O (the pinned referee scripts use asserts)')
    if sys.argv[1] == '--selftest':
        sys.exit(0 if selftest() else 1)
    r = score(sys.argv[1])
    json.dump(r, open(os.path.join(sys.argv[1], 'VERDICT.json'), 'w'), indent=1)
    print(json.dumps(r, indent=1))
    print('VERDICT', r['verdict'])

"""reproduce.py -- re-run the checkers on the shipped certificates, in a fresh work folder, and compare each result with
the value printed in data/atlas.json.

  python tools/reproduce.py            quick tier: every ceiling (fb and no-fb), the K = 3 floors, the zero-error checks
                                        (recursion vs game tables, window law, 4/11 code, closed forms), the Pocket
                                        Lemma check and the slot-coupling sanity checks.
                                        About 10-20 minutes, under 2 GB.
  python tools/reproduce.py --full     also every no-feedback floor (floor_cert.py, 2-3 min and up to 2.5 GB each),
                                        every feedback floor (cert.py on the decompressed schemes; M = 4..9 take
                                        minutes each and several GB; the SC2 M = 9 headline scheme about 21 min and 5.5 GB),
                                        the M = 2 cert5 floor (about 4 GB), and the
                                        ze5 solver to T = 24 if a C compiler (gcc) is on PATH.
  --work DIR                           work folder (default: a new temporary folder).
  --only NAME[,NAME]                   run only the named steps.

Needs Python 3.11 with numpy, scipy, python-flint and mpmath. The shipped code carries lab paths as placeholders
(PATCHES.md); the work copy replaces them with work-folder paths before anything runs. Exit 0 iff every step passes.
"""
import hashlib
import json
import lzma
import os
import re
import shutil
import subprocess
import sys
import tempfile
from decimal import Decimal

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = json.load(open(os.path.join(ROOT, 'data', 'atlas.json'), encoding='utf-8'))
PY = sys.executable


def setup(work):
    for d in ('code', 'data'):
        shutil.copytree(os.path.join(ROOT, d), os.path.join(work, d), dirs_exist_ok=True)
    w = work.replace('\\', '/')
    subs = [('<V1-FLOOR>', w + '/code/nofb_floor'), ('<LAB>/seatB_gl1', w + '/code/fb_floor'),
            ('<LAB>/ladder/gl4b', w + '/code/fb_floor/search'), ('<LAB>/ladder/sc1', w + '/code/fb_floor/search'),
            ('<LAB>/blindC/seatC/gbcheck.py', w + '/code/fb_floor/gbcheck.py'),
            ('<LAB>/ladder/gl3b', w + '/code/nofb_ceiling/search'), ('<LAB>/zeroerror', w + '/ze')]
    for dp, _, fs in os.walk(os.path.join(work, 'code')):
        for f in fs:
            if f.endswith('.py'):
                p = os.path.join(dp, f)
                s = open(p, encoding='utf-8').read()
                t = s
                for a, b in subs:
                    t = t.replace(a, b)
                if t != s:
                    open(p, 'w', encoding='utf-8').write(t)
    # zero-error layout expected by nstar.py: <ze>/proof/nstar.py reads <ze>/fast_M*.txt
    ze = os.path.join(work, 'ze')
    os.makedirs(os.path.join(ze, 'proof'), exist_ok=True)
    zd = os.path.join(work, 'data', 'zero_error')
    for f in os.listdir(zd):
        if f.startswith('game_N_M'):
            shutil.copy(os.path.join(zd, f), os.path.join(ze, 'fast_' + f[len('game_N_'):]))
    for f in ('nstar.py', 'ze_core.py', 'ze_chip2.py', 'ze_chip2fast.py'):
        shutil.copy(os.path.join(work, 'code', 'zero_error', f),
                    os.path.join(ze, 'proof' if f == 'nstar.py' else '', f))


def run(args, cwd, timeout=7200):
    r = subprocess.run([PY] + args, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout + r.stderr


def steps(work, full):
    C = os.path.join(work, 'code')
    S = []
    for M in range(1, 10):
        S.append(('fb_ceil_M%d' % M, lambda M=M: check_qcert(C, work, M)))
    for K, Ms in (('K2', range(2, 10)), ('K3', range(1, 4))):
        for M in Ms:
            S.append(('nofb_ceil_%s_M%d' % (K, M), lambda K=K, M=M: check_collapsed(C, work, K, M)))
    for M, a in ((1, '13/25'), (2, '16/25'), (3, '7/10')):
        S.append(('nofb_floor_K3_M%d' % M, lambda M=M, a=a: check_k3(C, M, a)))
    S.append(('zero_error_recursion', lambda: check_out(run(['nstar.py'], os.path.join(work, 'ze', 'proof')), 'ALL TABLES MATCH')))
    S.append(('window_law_M4', lambda: check_out(run(['wl_check.py'], os.path.join(C, 'zero_error')), 'WINDOW-LAW CHECK PASS')))
    S.append(('code_4_11', lambda: check_out(run(['lead_check.py'], os.path.join(C, 'zero_error')),
                                             '16-word n=11 code: confusable pairs = 0')))
    S.append(('pocket_lemma', lambda: check_out(run(['check_pocket_v2.py'], os.path.join(C, 'pocket')), 'ALL PASS')))
    S.append(('slot_coupling', lambda: check_out(run(['slotcoupling_check.py'], os.path.join(C, 'pocket')),
                                                 'ALL SANITY CHECKS PASS')))
    S.append(('closed_forms', lambda: check_out(run(['closedform_check.py'], os.path.join(C, 'zero_error', 'closedform')),
                                                'ALL CHECKS PASS')))
    if full:
        for M in range(2, 10):
            S.append(('nofb_floor_K2_M%d' % M, lambda M=M: check_floor_cert(C, work, M)))
        for M in (1, 3, 4, 5, 6, 7, 8, 9):
            S.append(('fb_floor_M%d' % M, lambda M=M: check_cert(C, work, M)))
        S.append(('fb_floor_M9_SC2', lambda: check_cert(C, work, 9, sc2=True)))
        S.append(('fb_floor_M2_cert5', lambda: check_cert5(C, work)))
        S.append(('ze5_T24', lambda: check_ze5(C, work)))
    return S


def check_out(rc_out, needle):
    rc, out = rc_out
    return (rc == 0 and needle in out), out[-400:]


def check_qcert(C, work, M):
    rc, out = run([os.path.join(C, 'fb_ceiling', 'qcert.py'), os.path.join(work, 'data', 'fb_ceiling', 'fb_ceil_M%d.json' % M)],
                  os.path.join(C, 'fb_ceiling'))
    m = re.search(r'VALID (\{.*\})', out)
    ok = rc == 0 and m and json.loads(m.group(1))['certified_upper'] == A['fb_ceiling'][str(M)]['value']
    return bool(ok), out[-300:]


def check_collapsed(C, work, K, M):
    want = A['nofb_ceiling'][K][str(M)]['value']
    rc, out = run([os.path.join(C, 'nofb_ceiling', 'verify_collapsed_gb.py'),
                   os.path.join(work, 'data', 'nofb_ceiling', '%s_M%d.cert.json' % (K, M)), '--claim', want],
                  os.path.join(C, 'nofb_ceiling'))
    return (rc == 0 and ('claim U = %s: ACCEPTED' % want) in out), out[-300:]


def check_k3(C, M, a):
    want = A['nofb_floor']['K3'][str(M)]['value']
    rc, out = run([os.path.join(C, 'nofb_floor', 'floor_exact_K.py'), str(M), '3', a, '12', '--claim', want],
                  os.path.join(C, 'nofb_floor'))
    return (rc == 0 and ('claim L = %s: ACCEPTED' % want) in out), out[-300:]


def check_floor_cert(C, work, M):
    head = open(os.path.join(work, 'data', 'nofb_floor', 'K2_M%d.floor.out' % M), encoding='utf-8').readline()
    m = re.search(r'input=(\S+) \(sha256 [0-9a-f]+\) N=(\d+)', head)
    want = A['nofb_floor']['K2'][str(M)]['value']
    rc, out = run([os.path.join(C, 'nofb_floor', 'floor_cert.py'), str(M),
                   os.path.join(work, 'data', 'nofb_floor', 'inputs', m.group(1)), m.group(2), '--claim', want],
                  os.path.join(C, 'nofb_floor'))
    got = re.search(r'CERTIFIED L_N >= (0\.\d+)', out)
    return (rc == 0 and got and got.group(1) == A['nofb_floor']['K2'][str(M)]['value_14dp']), out[-300:]


SCHEME = {1: 'M1_R16000.scheme.json', 3: 'M3_R100.scheme.json', 4: 'M4_R130.scheme.json', 5: 'M5_R48.scheme.json',
          6: 'M6_R32.scheme.json', 7: 'M7_R22B.scheme.json', 8: 'M8_R20_it4.scheme.json', 9: 'M9_R14B.scheme.json'}


def unpack(work, name):
    sd = os.path.join(work, 'data', 'fb_floor', 'schemes')
    raw = {r['file']: r['sha256_uncompressed'] for r in json.load(open(os.path.join(sd, 'SCHEMES.json')))['schemes']}
    out = os.path.join(work, name)
    with lzma.open(os.path.join(sd, name + '.xz'), 'rb') as fi, open(out, 'wb') as fo:
        shutil.copyfileobj(fi, fo)
    h = hashlib.sha256(open(out, 'rb').read()).hexdigest()
    if h != raw[name + '.xz']:
        raise RuntimeError('scheme %s: sha256 %s does not match SCHEMES.json' % (name, h))
    return out


def check_cert(C, work, M, sc2=False):
    sch = unpack(work, 'M9_SC2_B17.scheme.json' if sc2 else SCHEME[M])
    res = os.path.join(work, 'cert_M%d%s.json' % (M, '_SC2' if sc2 else ''))
    rc, out = run([os.path.join(C, 'fb_floor', 'cert.py'), sch, '0', res], os.path.join(C, 'fb_floor'))
    v = json.load(open(res)) if os.path.exists(res) else {}
    os.remove(sch)
    if sc2:  # the headline M = 9 floor (SC2): exact value 224101184983/10^12
        return (v.get('verdict') == 'VALID' and v.get('certified_lower_exact') == A['fb_floor']['9']['exact']
                and v.get('certified_lower') == A['fb_floor']['9']['value']), out[-300:]
    ref = A['fb_floor_earlier']['9'] if M == 9 else A['fb_floor'][str(M)]  # M = 9 here: the earlier SC1 rung
    return (v.get('verdict') == 'VALID' and v.get('certified_lower') == ref['value']), out[-300:]


def check_cert5(C, work):
    sch = unpack(work, 'M2_seatB_e7_q1536.json')
    res = os.path.join(work, 'cert5_M2.json')
    rc, out = run([os.path.join(C, 'fb_floor', 'cert5.py'), sch, '2048', res], os.path.join(C, 'fb_floor'))
    v = json.load(open(res)) if os.path.exists(res) else {}
    return (v.get('rate_lower_bits_12') == A['fb_floor']['2']['value']), out[-300:]


def check_ze5(C, work):
    gcc = shutil.which('gcc')
    if not gcc:
        return None, 'skipped: no gcc on PATH'
    exe = os.path.join(work, 'ze5.exe' if os.name == 'nt' else 'ze5')
    r = subprocess.run([gcc, '-O3', '-o', exe, os.path.join(C, 'zero_error', 'ze5.c')], capture_output=True, text=True)
    if r.returncode:
        return False, r.stderr[-300:]
    out = os.path.join(work, 'ze5_run')
    os.makedirs(os.path.join(out, 'ckpt'), exist_ok=True)
    r = subprocess.run([exe, '24', out, 'lastonly'], capture_output=True, text=True, timeout=6 * 3600)
    log = os.path.join(out, 'ze5_log.txt')
    txt = (open(log).read() if os.path.exists(log) else '') + r.stdout
    got = {int(t): int(n) for t, n in re.findall(r'T=(\d+) N=\[(\d+)', txt)}
    want = {T: A['zero_error']['4']['N_T'][str(T)] for T in range(1, 25)}
    ok = all(got.get(T) == v for T, v in want.items())
    return ok, txt[-300:]


def main():
    full = '--full' in sys.argv
    work = sys.argv[sys.argv.index('--work') + 1] if '--work' in sys.argv else tempfile.mkdtemp(prefix='grabbag-repro-')
    only = set(sys.argv[sys.argv.index('--only') + 1].split(',')) if '--only' in sys.argv else None
    os.makedirs(work, exist_ok=True)
    setup(work)
    bad = 0
    for name, fn in steps(work, full):
        if only and name not in only:
            continue
        try:
            ok, tail = fn()
        except Exception as e:  # report and continue
            ok, tail = False, repr(e)
        tag = 'SKIP' if ok is None else ('PASS' if ok else 'FAIL')
        bad += ok is False
        print('%-22s %s' % (name, tag) + ('' if ok else '\n    ' + tail.strip().replace('\n', '\n    ')[-400:]), flush=True)
    print('REPRODUCE %s (%s tier)' % ('PASS' if not bad else 'FAIL: %d step(s)' % bad, 'full' if full else 'quick'))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()

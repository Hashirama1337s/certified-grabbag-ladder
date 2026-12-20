"""verdict_ze5.py - score BAR-ZE5 from a ze5 log. usage: verdict_ze5.py <ze5_log.txt> [out.json] | --selftest"""
import sys, re, json

if not __debug__:
    sys.exit('refusing to run under -O')

PRED = {21: 54, 22: 64, 23: 86, 24: 107}
CONTROL = [1, 1, 1, 1, 2, 2, 2, 3, 4, 4, 6, 7, 8, 11, 14, 16, 22, 27, 32, 43]
LINE = re.compile(r'\bT=(\d+) N=\[([0-9 ]+)\]')


def parse(text):
    vals = {}
    for m in LINE.finditer(text):
        T = int(m.group(1)); ns = [int(x) for x in m.group(2).split()]
        vals[T] = ns
    return vals


def score(text):
    v = parse(text)
    items = {}
    # control
    bad = []
    for T, want in enumerate(CONTROL, start=1):
        ns = v.get(T)
        if ns is None or len(ns) != 5 or any(x != want for x in ns):
            bad.append((T, ns))
    items['CONTROL'] = {'pass': not bad, 'bad': bad}
    # predictions
    meas = {}
    for T, want in PRED.items():
        ns = v.get(T)
        if ns is None:
            items['P%d' % T] = {'pass': False, 'status': 'UNREACHED'}
            continue
        if len(ns) != 5 or len(set(ns)) != 1:
            items['P%d' % T] = {'pass': False, 'status': 'START_MISMATCH', 'N': ns}
            continue
        meas[T] = ns[0]
        items['P%d' % T] = {'pass': ns[0] == want, 'status': 'HOLD' if ns[0] == want else 'FAILED', 'N': ns[0], 'pred': want}
    # nulls from measured values (all-T series: seen control + measured)
    series = {T: c for T, c in enumerate(CONTROL, start=1)}
    series.update(meas)
    for name, f in (('NULL-33', lambda T: 2 * series[T - 3]), ('NULL-24', lambda T: series[T - 2] + series[T - 4])):
        refuted_at = []; checked = []
        for T in sorted(meas):
            try:
                nv = f(T)
            except KeyError:
                continue
            if nv != PRED[T]:
                checked.append(T)
                if meas[T] != nv:
                    refuted_at.append(T)
        items[name] = {'pass': bool(refuted_at), 'refuted_at': refuted_at, 'discriminating_T_reached': checked}
    req = ['CONTROL', 'P21', 'P22', 'P23', 'P24']
    if not items['CONTROL']['pass']:
        overall = 'VOID'
    else:
        overall = 'HOLD' if all(items[k]['pass'] for k in req) else 'FAILED'
    fails = [k for k in items if not items[k]['pass']]
    return {'overall': overall, 'failures': fails, 'items': items}


def synth(vals):
    return '\n'.join('x T=%d N=[%s] D=0' % (T, ' '.join(str(x) for x in ns)) for T, ns in sorted(vals.items()))


def selftest():
    honest = {T: [c] * 5 for T, c in enumerate(CONTROL, start=1)}
    honest.update({T: [n] * 5 for T, n in PRED.items()})
    r = score(synth(honest))
    if r['overall'] != 'HOLD':
        sys.exit('SELFTEST FAIL: honest log scored %s %s' % (r['overall'], r['failures']))
    muts = []
    for T in PRED:
        m = {k: list(x) for k, x in honest.items()}; m[T] = [PRED[T] + 1] * 5; muts.append(('off_%d' % T, m))
    m = {k: list(x) for k, x in honest.items()}; m[22] = [64, 64, 65, 64, 64]; muts.append(('start_mismatch', m))
    m = {k: list(x) for k, x in honest.items()}; m[17] = [21] * 5; muts.append(('control_off', m))
    m = {k: list(x) for k, x in honest.items()}; del m[24]; muts.append(('missing_24', m))
    m = {k: list(x) for k, x in honest.items() if k <= 20}; muts.append(('truncated', m))
    caught = 0
    for name, mv in muts:
        rr = score(synth(mv))
        if rr['overall'] == 'HOLD':
            sys.exit('SELFTEST FAIL: mutation %s not caught' % name)
        caught += 1
    print('SELFTEST PASS (%d mutations caught)' % caught)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == '--selftest':
        selftest(); return
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    try:
        text = open(sys.argv[1], encoding='utf-8', errors='replace').read()
    except OSError as e:
        text = ''; print('log unreadable: %s' % e)
    r = score(text)
    out = sys.argv[2] if len(sys.argv) > 2 else None
    if out:
        with open(out, 'w') as f:
            json.dump(r, f, indent=1)
    for k, it in r['items'].items():
        print(k, 'PASS' if it['pass'] else 'FAIL', {kk: vv for kk, vv in it.items() if kk != 'pass'})
    print('VERDICT', r['overall'], 'failures:', ', '.join(r['failures']) or 'none')


if __name__ == '__main__':
    main()

"""fill_numbers.py -- write every printed number of README.md, PAPER.md and CLAIMS.md from data/atlas.json.

Two kinds of slots:
  * tables:  <!-- TABLE:name --> ... <!-- /TABLE -->   (the whole block is regenerated)
  * inline:  <!--n:dotted.path-->VALUE<!--/n-->         (VALUE is replaced by the atlas value at the path)
Rounding is safe by construction (floors down, ceilings up, margins down; see tools/make_atlas.py); this script
re-asserts it: every floor printed is <= its exact value and every ceiling >= its exact value, where an exact value is
shipped. Run with --check to fail (exit 1) if any file would change.

Run from the repository root:  python tools/make_atlas.py && python tools/fill_numbers.py
"""
import json
import os
import re
import sys
from decimal import Decimal
from fractions import Fraction as Fr

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = json.load(open(os.path.join(ROOT, 'data', 'atlas.json'), encoding='utf-8'))
FILES = ['README.md', 'PAPER.md', 'CLAIMS.md']


def F(s):
    return Fr(Decimal(s))


def up12(x):
    n = -((-x.numerator * 10 ** 12) // x.denominator)
    return '%d.%012d' % (n // 10 ** 12, n % 10 ** 12)


# ---- rounding assertions
for M, r in A['fb_floor'].items():
    if 'exact' in r:
        assert F(r['value']) <= Fr(r['exact']), M
for K in ('K2', 'K3'):
    for M, r in A['nofb_ceiling'][K].items():
        if 'exact' in r:
            assert F(r['value']) >= Fr(r['exact']), (K, M)


def width(lo, hi):
    return up12(F(hi) - F(lo))


def t_fb():
    fl, fc, st = A['fb_floor'], A['fb_ceiling'], A['steps']['fb_step']
    L = ['| M | certified floor (bits) | certified ceiling (bits) | bracket width | floor certified by | step: floor minus next ceiling |',
         '|---|---|---|---|---|---|']
    for M in map(str, range(1, 10)):
        by = 'cert5' if M == '2' else ('cert.py + gbcheck' if 'gbcheck_lower_bound' in fl[M] else 'cert.py')
        L.append('| %s | %s | %s | %s | %s | %s |' % (M, fl[M]['value'], fc[M]['value'], width(fl[M]['value'], fc[M]['value']),
                                                   by, st.get(M, 'n/a (no M = 10 ceiling)')))
    return L


def t_nofb():
    fl, fc, st = A['nofb_floor']['K2'], A['nofb_ceiling']['K2'], A['steps']['nofb_step_K2']
    gain = A['steps']['feedback_gain']
    L = ['| M | certified floor (bits) | certified ceiling (bits) | bracket width | step: floor minus next ceiling | feedback gain: fb floor minus this ceiling |',
         '|---|---|---|---|---|---|']
    for M in map(str, range(1, 10)):
        note = ' (our earlier release)' if M == '1' else ''
        L.append('| %s | %s%s | %s%s | %s | %s | %s |' % (M, fl[M]['value'], note, fc[M]['value'], note,
                                                       width(fl[M]['value'], fc[M]['value']), st.get(M, 'n/a'), gain[M]))
    return L


def t_k3():
    fl, fc, st = A['nofb_floor']['K3'], A['nofb_ceiling']['K3'], A['steps']['nofb_step_K3']
    L = ['| M | certified floor (bits) | certified ceiling (bits) | bracket width | step: floor minus next ceiling |',
         '|---|---|---|---|---|']
    for M in ('1', '2', '3'):
        L.append('| %s | %s | %s | %s | %s |' % (M, fl[M]['value'], fc[M]['value'], width(fl[M]['value'], fc[M]['value']),
                                              st.get(M, 'n/a')))
    return L


def t_zero():
    z = A['zero_error']
    L = ['| M | a, b | C0F(M) = log2 lambda_M, with feedback | C0(M) = 1/(M+1), no feedback (Ahlswede-Kaspi) | ratio C0F/C0 (rounded down) | N(T) for T = 1, 2, ... (exact game table) |',
         '|---|---|---|---|---|---|']
    for M in map(str, range(1, 10)):
        m = int(M)
        if m >= 7:
            c = z['C0F_by_M'][M]
            c = dict({'value_round_down': c['round_down'], 'value_round_up': c['round_up']}, **({'exact': c['exact']} if 'exact' in c else {}))
        else:
            c = z[M]['C0F_known_start']
        val = ('%s exactly' % c['exact']) if 'exact' in c else (
            '%s to %s' % (c['value_round_down'], c['value_round_up']))
        ratio = F(c['value_round_down']) * (m + 1)
        if m >= 7:
            seq = 'not computed (formula of Theorem B only)'
        else:
            n = z[M]['N_T']
            seq = ', '.join(str(n[str(T)]) for T in range(1, len(n) + 1))
        L.append('| %s | %d, %d | %s | 1/%d | %s | %s |' % (M, m // 2 + 1, (m + 1) // 2 + 1, val, m + 1,
                                                          ('%d.%03d' % divmod((ratio.numerator * 1000) // ratio.denominator, 1000)), seq))
    return L


def t_window():
    w = A['zero_error']['window_law_M4']
    L = ['| T | positions allowed by the 15 window inequalities | winnable positions (exhaustive) | match |', '|---|---|---|---|']
    for T in sorted(w, key=int):
        L.append('| %s | %d | %d | %s |' % (T, w[T]['window_law_count'], w[T]['feasible_set_size'],
                                           'exact' if w[T]['window_law_count'] == w[T]['feasible_set_size'] else 'NO'))
    return L


def t_cross():
    z, C = A['zero_error']['C0F_by_M'], A['comparisons']
    nc, fl = A['nofb_ceiling']['K2'], A['fb_floor']
    cr, pr = C['crossover_C0F_minus_nofb_ceiling'], C['price_of_certainty_fb_floor_minus_C0F']
    L = ['| M | C0F(M), zero error with feedback | certified ceiling, Shannon capacity without feedback | C0F minus that ceiling | certified floor, Shannon capacity with feedback | that floor minus C0F |',
         '|---|---|---|---|---|---|']
    for M in map(str, range(1, 10)):
        c = ('%s exactly' % z[M]['exact']) if 'exact' in z[M] else '%s to %s' % (z[M]['round_down'], z[M]['round_up'])
        d = cr[M]['margin'] + ('' if cr[M]['decided'].startswith('C0F >') else ' (undecided)')
        q = pr.get(M, 'equal (Permuter et al. 2008)')
        L.append('| %s | %s | %s | %s | %s | %s |' % (M, c, nc[M]['value'], d, fl[M]['value'], q))
    return L


def t_scaled():
    T = A['comparisons']['scaled_and_gain']
    L = ['| M | (M+1)^(2/3) C^fb, bracket | (M+1)^(2/3) C, bracket | gain ratio C^fb / C, bracket |', '|---|---|---|---|']
    for M in map(str, range(1, 10)):
        r = T[M]
        L.append('| %s | [%s, %s] | [%s, %s] | [%s, %s] |' % (M, *r['fb_scaled'], *r['nofb_scaled'], *r['gain_ratio']))
    return L


TABLES = {'fb': t_fb, 'nofb': t_nofb, 'k3': t_k3, 'zero': t_zero, 'window': t_window, 'cross': t_cross, 'scaled': t_scaled}


def get(path):
    x = A
    for k in path.split('.'):
        x = x[k]
    return str(x)


def fill(text):
    def tab(m):
        return '<!-- TABLE:%s -->\n%s\n<!-- /TABLE -->' % (m.group(1), '\n'.join(TABLES[m.group(1)]()))
    text = re.sub(r'<!-- TABLE:(\w+) -->.*?<!-- /TABLE -->', tab, text, flags=re.S)
    text = re.sub(r'<!--n:([\w.]+)-->.*?<!--/n-->', lambda m: '<!--n:%s-->%s<!--/n-->' % (m.group(1), get(m.group(1))), text)
    return text


def main():
    check = '--check' in sys.argv
    changed = []
    for f in FILES:
        p = os.path.join(ROOT, f)
        if not os.path.exists(p):
            continue
        old = open(p, encoding='utf-8').read()
        new = fill(old)
        if new != old:
            changed.append(f)
            if not check:
                open(p, 'w', encoding='utf-8', newline='\n').write(new)
    if check:
        print('fill_numbers --check: %s' % ('OK, nothing would change' if not changed else 'WOULD CHANGE ' + ', '.join(changed)))
        sys.exit(1 if changed else 0)
    print('fill_numbers: updated %s' % (', '.join(changed) if changed else 'nothing'))


if __name__ == '__main__':
    main()

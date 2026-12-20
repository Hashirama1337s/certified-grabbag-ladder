"""gbrun.py - run the independent seat-C checker blindC/seatC/gbcheck.py (imported unchanged, by path) on one scheme
and write its result JSON to a path we choose (run_check.py writes into the seatC folder, which we must not touch).
usage: gbrun.py scheme.json out.json
"""
import sys, json, importlib.util

GB = '<LAB>/blindC/seatC/gbcheck.py'
spec = importlib.util.spec_from_file_location('gbcheck', GB)
gbcheck = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gbcheck)

if __name__ == '__main__':
    r = gbcheck.check(sys.argv[1], prog=False)
    with open(sys.argv[2], 'w') as f:
        json.dump(r, f, indent=1)
    v = r.get('values', {}).get('reach_all_deltas', {})
    print(json.dumps(dict(verdict=r.get('verdict'), M=r.get('M'), R=r.get('R'), points=r.get('points'),
                          reach=r.get('reachable_from_all_deltas'), lower_bound_12=v.get('lower_bound_12'),
                          runtime_s=r.get('runtime_s'))), flush=True)

#!/usr/bin/env bash
# SC2 driver: a finer-grid certified feedback floor at M = 9 (grabbag / trapdoor channel), follow-up to SC1 (2733be48f7).
#   route A: sc1gen.py median-split scheme at R = 18 (A18) and R = 19 (A19, stretch: may exceed the 9 GB cap, then lost).
#   route B: mkseed.py median seed (R0 = 6) + rsdp2.py polish (best iterate; B16 4 iterations, B17 3) + reh.py at R_B = 16 (B16) and 17 (B17, stretch).
#   SCORER: fastcert v3 (pinned).  cert.py (pinned, sealed lineage) re-certifies B16 and B17 (XCHK, exact equality); gbcheck too.
#   Controls run FIRST: fastcert platform selftest, C9B (SC1 sealed M9B scheme, exact cert.py value), SAB (sabotage must
#   trip the self-check), C8 (M = 8 R = 18 rebuilt; reproducibility vs fastcert's own dev value), C10 (M = 10 R = 16 rebuilt;
#   exact vs the stored cert.py value). PLANT_FLIP and PLANT_DROP run right after A18.
#   ORDER: controls, A18 (+ plants), seed, B16 (REQUIRED), then the STRETCH routes A19 and B17, each behind a free-RAM
#   re-check (free < cap + 6 GB: every step of that route written rc 126 = skipped, route lost).
# Steps run ONE AT A TIME (one heavy job), each under memcap; every step records its rc; no step aborts the driver.
# usage: run_sc2.sh            sealed run (M = 9)
#        run_sc2.sh --dev      pipeline check on the dev twin M = 8 at small R (verdict stamped DEV-*, never scorable)
#        run_sc2.sh --dev --plant    A18's scheme is replaced by the anti-median scheme before certification (PLANT_FLIP must fail)
#        run_sc2.sh --dev --steperr  planted step error: B16.raw.json deleted before reh (all other items must still score)
#        --plant / --steperr are refused without --dev.
#        RAM gate: free physical RAM logged before hashes.txt; sealed needs >= 15 GB (one 9 GB lane + the owner's >= 6 GB
#          free rule), else ABORTED.txt + exit 3.  DEV gate = SC2_DEV_RAM_MIN GB (default 12; a positive control sets it
#          high and must refuse).
#        Wall line: sealed 4.5 h (16200 s), DEV 1 h (DEV-only armed-kill test: SC2_DEV_WALL, SC2_DEV_TPOL seconds), as a DEADLINE (step timeouts cut to the time left; a step past the
#          line is not started: rc 125, WALL_LINE).  The driver signals no PID itself.
#        Completion is judged by the final "DONE" line in progress.log, never by the launcher's exit code.
H=<LAB>/ladder/sc2
SC1=<LAB>/ladder/sc1
CERT=<LAB>/ladder/gl3a/floor/cert.py
GBC=<LAB>/blindC/seatC/gbcheck.py
RSDP2=<LAB>/ladder/rsdp2/rsdp2.py
UTIL=<LAB>/ladder/gl4b/seal/gl4butil.py
FCD=<LAB>/ladder/fastcert
FC=$FCD/fastcert.py
REF9B=$SC1/runs/SC1-20261220-023824/M9B.scheme.json
MEMCAP=<MEMCAP>
DEV=0; PLANT=0; STEPERR=0
for x in "$@"; do case "$x" in --dev) DEV=1;; --plant) PLANT=1;; --steperr) STEPERR=1;; *) echo "unknown flag $x"; exit 2;; esac; done
if [ $DEV = 0 ] && { [ $PLANT = 1 ] || [ $STEPERR = 1 ]; }; then echo "refusing: --plant/--steperr need --dev"; exit 2; fi
RAM_MIN=15; WALL=16200; CAP=9
if [ $DEV = 1 ]; then RAM_MIN=${SC2_DEV_RAM_MIN:-12}; WALL=3600; CAP=6; fi
MCH="python $MEMCAP $CAP py -3.11"
MC1="python $MEMCAP 3 py -3.11"
POL=median; FLIP=antimedian
# sealed parameters: M, R per route; route B seed R0 and iterations; plant R
M=9; RA1=18; RA2=19; R0=6; RB1=16; RB2=17; IT1=4; IT2=3; RF=18
T_GEN=1800; T_FC=1800; T_POL=7200; T_CERT=5400; T_GB=1800
TAGP=SC2
if [ $DEV = 1 ]; then M=8; RA1=12; RA2=13; R0=5; RB1=10; RB2=11; IT1=2; IT2=2; RF=12; T_GEN=600; T_FC=600; T_POL=1800; T_CERT=1800; T_GB=600; TAGP=SC2-DEV; fi
if [ $DEV = 1 ] && { [ -n "$SC2_DEV_WALL" ] || [ -n "$SC2_DEV_TPOL" ]; }; then   # armed-kill test (DEV only; ignored sealed)
  WALL=${SC2_DEV_WALL:-$WALL}; T_POL=${SC2_DEV_TPOL:-$T_POL}; TAGP=$TAGP-KILLTEST; fi
DEADLINE=$(( $(date +%s) + WALL ))
[ $PLANT = 1 ] && TAGP=$TAGP-PLANTED
[ $STEPERR = 1 ] && TAGP=$TAGP-STEPERR
TAG=$TAGP-$(date +%Y%m%d-%H%M%S)
OUT=$H/runs/$TAG
mkdir -p "$OUT"; cd "$OUT" || exit 2
step() { n=$1; t=$2; shift 2
  rem=$(( DEADLINE - $(date +%s) ))
  if [ "$n" != verdict ]; then
    if [ $rem -le 0 ]; then echo 125 > "$n.out.rc"; echo "$(date +%H:%M:%S) WALL_LINE $n not started (wall line passed)" >> progress.log; return; fi
    [ $rem -lt $t ] && t=$rem
  fi
  echo "$(date +%H:%M:%S) start $n (timeout ${t}s)" >> progress.log
  s=$(date +%s); timeout "$t" "$@" > "$n.out" 2>&1; echo $? > "$n.out.rc"
  echo "$(date +%H:%M:%S) end $n rc=$(cat $n.out.rc) wall=$(( $(date +%s) - s ))s $(grep -h 'memcap:' $n.out | tail -1)" >> progress.log; }
FREE_KB=$(awk '/^MemFree:/ {print $2}' /proc/meminfo)
FREE_GB=$(( ${FREE_KB:-0} / 1048576 ))
echo "$(date +%H:%M:%S) free RAM ${FREE_GB} GB (${FREE_KB} kB, /proc/meminfo MemFree); gate ${RAM_MIN} GB; wall line ${WALL} s; memcap ${CAP} GB" >> progress.log
if [ -z "$FREE_KB" ] || [ $FREE_GB -lt $RAM_MIN ]; then
  echo "ABORTED: free RAM ${FREE_GB} GB < gate ${RAM_MIN} GB; no step run" | tee ABORTED.txt >> progress.log
  echo "$(date +%H:%M:%S) DONE (aborted by RAM gate)" >> progress.log
  echo "$OUT"; exit 3
fi
sha256sum $CERT $GBC $SC1/gbrun.py $SC1/sc1gen.py $SC1/mkseed.py $SC1/reh.py $RSDP2 $UTIL $FC $FCD/dd.py $FCD/selftest.py $REF9B > hashes.txt
if [ $DEV = 1 ]; then
  printf '{"routes": {"A18": [8, 12], "A19": [8, 13], "B16": [8, 10], "B17": [8, 11]}, "FLIP_R": 12, "C8_REF": "119441186691/500000000000", "C8_MR": [8, 18], "IMP": "0.20", "P2": "0.21", "NL": "0.25", "P230": "0.26", "V9": "0.15", "U9": "0.27"}\n' > run_config.json
fi
# ---- controls first ----
step fc_selftest 900 $MC1 $FCD/selftest.py
step c9b_fc $T_FC $MCH $FC $REF9B 0 c9b.fc.json
step sab_fc $T_FC $MCH $FC $REF9B 0 sab.fc.json --sabotage=1
step c8_gen $T_GEN $MCH $SC1/sc1gen.py 8 18 $POL c8.scheme.json --info c8.info.json
step c8_fc $T_FC $MCH $FC c8.scheme.json 0 c8.fc.json
step c10_gen $T_GEN $MCH $SC1/sc1gen.py 10 16 $POL c10.scheme.json --info c10.info.json
step c10_fc $T_FC $MCH $FC c10.scheme.json 0 c10.fc.json
rm -f c8.scheme.json c10.scheme.json
# ---- route A, R = RA1, then its plants (controls early) ----
step A18_gen $T_GEN $MCH $SC1/sc1gen.py $M $RA1 $POL A18.scheme.json --info A18.info.json
step flip9_gen $T_GEN $MCH $SC1/sc1gen.py $M $RF $FLIP flip9.scheme.json --info flip9.info.json
if [ $PLANT = 1 ]; then cp flip9.scheme.json A18.scheme.json; echo "PLANTED: A18 replaced by flip9" >> progress.log; fi
step A18_fc $T_FC $MCH $FC A18.scheme.json 0 A18.fc.json
step flip9_fc $T_FC $MCH $FC flip9.scheme.json 0 flip9.fc.json
step drop9_make $T_GEN $MCH $UTIL drop_point A18.scheme.json drop9.scheme.json
step drop9_fc $T_FC $MCH $FC drop9.scheme.json 0 drop9.fc.json
rm -f drop9.scheme.json flip9.scheme.json           # disk: the plants' schemes are not needed after scoring inputs exist
# ---- route B: seed, then B16 (REQUIRED for XCHK / GB) before any stretch step (referee fix 5) ----
step seed_B $T_GEN $MCH $SC1/mkseed.py $M $R0 $POL seed_B.npz
routeB() { K=$1; RB=$2; ITK=$3
  step ${K}_pol $T_POL $MCH $RSDP2 seed_B.npz $RB $K.raw.json --iters $ITK
  if [ $STEPERR = 1 ] && [ $K = B16 ]; then rm -f B16.raw.json; echo "PLANTED STEP ERROR: B16.raw.json deleted before B16_reh" >> progress.log; fi
  step ${K}_reh $T_GEN $MCH $SC1/reh.py $K.raw.json $K.scheme.json
  rm -f $K.raw.json
  step ${K}_fc $T_FC $MCH $FC $K.scheme.json 0 $K.fc.json
  step ${K}_cert $T_CERT $MCH $CERT $K.scheme.json 0 $K.cert.json
  step ${K}_gb $T_GB $MCH $SC1/gbrun.py $K.scheme.json $K.gb.json; }
routeB B16 $RB1 $IT1
# ---- STRETCH routes: free RAM re-checked first; below cap + 6 GB every step of the route is skipped (rc 126, route lost) ----
stretch_ok() { f=$(( $(awk '/^MemFree:/ {print $2}' /proc/meminfo) / 1048576 ))
  if [ $f -lt $(( CAP + 6 )) ]; then echo "$(date +%H:%M:%S) STRETCH_SKIP $1: free RAM ${f} GB < cap ${CAP} + 6 GB" >> progress.log
    for s in $2; do echo 126 > "$s.out.rc"; done; return 1; fi
  echo "$(date +%H:%M:%S) stretch $1: free RAM ${f} GB" >> progress.log; return 0; }
if stretch_ok A19 "A19_gen A19_fc"; then
  step A19_gen $T_GEN $MCH $SC1/sc1gen.py $M $RA2 $POL A19.scheme.json --info A19.info.json
  step A19_fc $T_FC $MCH $FC A19.scheme.json 0 A19.fc.json
  rm -f A19.scheme.json
fi
if stretch_ok B17 "B17_pol B17_reh B17_fc B17_cert B17_gb"; then routeB B17 $RB2 $IT2; fi
if [ $DEV = 1 ]; then
  step verdict 600 $MC1 $H/verdict_sc2.py "$OUT" --dev
else
  step verdict 600 $MC1 $H/verdict_sc2.py "$OUT"
fi
cat verdict.txt
echo "$(date +%H:%M:%S) DONE" >> progress.log
echo "$OUT"

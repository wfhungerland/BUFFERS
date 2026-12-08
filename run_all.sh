#!/usr/bin/env bash
# Reproduce all results and figures. Run from the repository root. See REPLICATION.md.
set -euo pipefail
run() { echo "== $*"; python3 "scripts/$1" "${@:2}" > /dev/null; }
for s in okun_gap okun_episodes_intl okun_inference okun_hours employment_split; do run $s.py; done
[ -d data/raw/ba_flows ] && run flows_groups.py || echo "skip flows_groups (data/raw/ba_flows missing)"
run reform_v3.py
run reform_controls.py
run revisions.py
run timing_monthly.py
run timing_monthly.py extras
run xc_analysis.py
run xc_defeat.py
run review_round7.py
run saturation.py
if [ -f data/raw/gesis/ZA2391_v17-0-0.dta ]; then run politbarometer.py; run insider_fear.py; else echo "skip survey (GESIS file missing)"; fi
if [ -d data/raw/cppbt ]; then for s in plenum_attention plenum_topics plenum_breaks plenum_kwic; do run $s.py; done; else echo "skip parliament (CPP-BT missing)"; fi
run trade_tests.py
run kkk_round3.py
run trade_iv.py
run kkk_round4.py
run kkk_round5.py
run kkk_round6.py
run figures_mw.py
run fig_election.py
echo "done"

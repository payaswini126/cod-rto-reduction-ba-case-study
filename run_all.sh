#!/usr/bin/env bash
# Reproduce everything end to end: data -> SQL KPIs -> charts -> business case -> RTM
set -euo pipefail
cd "$(dirname "$0")"
python data/generate_synthetic_orders.py --rows 40000 --seed 42
python analysis/rto_analysis.py
python deliverables/build_rtm.py
echo "Done. See outputs/findings.md, charts/ and deliverables/."

#!/usr/bin/env bash
set -euo pipefail

financials="${HOME}/projects/financials"
data="${HOME}/projects/data"
mode="${1:-all}" # market | financial | foreignhold | all

mkdir -p "${financials}/collect/logs"
exec >> "${financials}/collect/logs/autorun.log" 2>&1
echo "[$(date '+%F %T %Z')] fr_collect mode=${mode} started"

source "${financials}/venv/bin/activate"
# Cron starts with a minimal environment. Make the sibling projects directory
# available so imports such as `financials.tools` resolve from collect/.
export PYTHONPATH="${financials}/..${PYTHONPATH:+:${PYTHONPATH}}"
cd "${financials}/collect"

case "${mode}" in
  market)
    python -m gen_market_dbs
    ;;
  financial)
    python -m gen_financial_records
    ;;
  foreignhold)
    python -m gen_fh_dbs
    ;;
  all)
    python -m gen_market_dbs
    python -m gen_financial_records
    ;;
  *)
    echo "Usage: $0 [market|financial|foreignhold|all]" >&2
    exit 2
    ;;
esac

# Keep the shared data checkout current for the build project. Plot files stay
# in financials/collect/plots and are linked there by locally generated HTML.
mkdir -p "${data}/market"
rsync -ru "${financials}/collect/data/" "${data}/market/"
echo "[$(date '+%F %T %Z')] fr_collect mode=${mode} finished"
echo ""

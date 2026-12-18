#!/usr/bin/env bash
set -euo pipefail

financials="${HOME}/projects/financials"
data="${HOME}/projects/data"
mode="${1:-all}" # market | financial | daily_updates | all

mkdir -p "${financials}/collect/logs"
log="${financials}/collect/logs/autorun.log"

# Preserve cron's original stderr for failure notifications.
exec 3>&2
exec >> "${log}" 2>&1

# Notify cron only if the script exits unsuccessfully.
notify_failure() {
    status=$?
    if (( status != 0 )); then
        message="[$(date '+%F %T %Z')] FAILED: fr_collect mode=${mode}, exit=${status}. See ${log}"
        echo "${message}"
        echo "${message}" >&3
    fi
}
trap notify_failure EXIT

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
  daily_updates)
    python -m gen_fh_dbs
    python -m gen_lendings_dbs
    python -m refresh_market_data
    ;;
  all)
    python -m gen_market_dbs
    python -m gen_financial_records
    ;;
  *)
    echo "Usage: $0 [market|financial|daily_updates|all]" >&2
    exit 2
    ;;
esac

# Keep the shared data checkout current for the build project and Node server.
mkdir -p "${data}/market" "${data}/market/plots" "${data}/market/refs"
rsync -ru "${financials}/collect/data/" "${data}/market/"
rsync -ru "${financials}/collect/plots/" "${data}/market/plots/"
echo "[$(date '+%F %T %Z')] fr_collect mode=${mode} finished"
echo ""

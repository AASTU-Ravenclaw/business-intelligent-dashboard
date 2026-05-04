#!/usr/bin/env bash
# ══════════════════════════════════════════════════════════════════════════════
#  load_data.sh
#  Loads sales_data.csv into BigQuery using the bq CLI tool.
#
#  Prerequisites:
#    1. gcloud CLI installed and authenticated (see README.md)
#    2. A .env file exists at the repo root (copied from config/config_template.env)
#    3. The BigQuery dataset already exists (run create_table.sql first)
#
#  Usage:
#    chmod +x bigquery/load_data.sh
#    ./bigquery/load_data.sh
# ══════════════════════════════════════════════════════════════════════════════

set -euo pipefail

# ── Resolve repo root regardless of where the script is called from ────────────
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

# ── Load environment variables from .env ───────────────────────────────────────
ENV_FILE="${REPO_ROOT}/.env"
if [[ ! -f "${ENV_FILE}" ]]; then
  echo "ERROR: .env file not found at ${ENV_FILE}"
  echo "       Copy config/config_template.env to .env and fill in your values."
  exit 1
fi

# Export variables, skip comments and blank lines
set -a
# shellcheck disable=SC1090
source <(grep -v '^#' "${ENV_FILE}" | grep -v '^$')
set +a

# ── Validate required variables ────────────────────────────────────────────────
REQUIRED_VARS=(GCP_PROJECT_ID BQ_DATASET BQ_TABLE BQ_LOCATION GOOGLE_APPLICATION_CREDENTIALS DATA_FILE)
for var in "${REQUIRED_VARS[@]}"; do
  if [[ -z "${!var:-}" ]]; then
    echo "ERROR: Required variable '${var}' is not set in .env"
    exit 1
  fi
done

DATA_PATH="${REPO_ROOT}/${DATA_FILE}"
if [[ ! -f "${DATA_PATH}" ]]; then
  echo "ERROR: Data file not found at ${DATA_PATH}"
  echo "       Run: python data/generate_sales_data.py"
  exit 1
fi

# ── Authenticate with service account ─────────────────────────────────────────
echo "──────────────────────────────────────────────────"
echo " Authenticating with service account..."
echo "──────────────────────────────────────────────────"
gcloud auth activate-service-account --key-file="${GOOGLE_APPLICATION_CREDENTIALS}"
gcloud config set project "${GCP_PROJECT_ID}"

# ── Create dataset if it does not exist ───────────────────────────────────────
echo ""
echo "──────────────────────────────────────────────────"
echo " Ensuring dataset '${BQ_DATASET}' exists..."
echo "──────────────────────────────────────────────────"
bq --project_id="${GCP_PROJECT_ID}" ls --datasets | grep -q "${BQ_DATASET}" \
  || bq --project_id="${GCP_PROJECT_ID}" mk \
       --dataset \
       --location="${BQ_LOCATION}" \
       --description="Business Intelligence Dashboard — Sales Data" \
       "${GCP_PROJECT_ID}:${BQ_DATASET}"

# ── Load CSV into BigQuery ─────────────────────────────────────────────────────
echo ""
echo "──────────────────────────────────────────────────"
echo " Loading ${DATA_PATH} → ${GCP_PROJECT_ID}:${BQ_DATASET}.${BQ_TABLE}"
echo "──────────────────────────────────────────────────"
bq --project_id="${GCP_PROJECT_ID}" load \
  --source_format=CSV \
  --skip_leading_rows=1 \
  --replace \
  --location="${BQ_LOCATION}" \
  --schema="${REPO_ROOT}/bigquery/schema.json" \
  "${BQ_DATASET}.${BQ_TABLE}" \
  "${DATA_PATH}"

# ── Verify row count ───────────────────────────────────────────────────────────
echo ""
echo "──────────────────────────────────────────────────"
echo " Verifying row count..."
echo "──────────────────────────────────────────────────"
ROW_COUNT=$(bq --project_id="${GCP_PROJECT_ID}" query \
  --use_legacy_sql=false \
  --format=csv \
  "SELECT COUNT(*) FROM \`${GCP_PROJECT_ID}.${BQ_DATASET}.${BQ_TABLE}\`" \
  | tail -n 1)

echo ""
echo "✅ Load complete! Rows in ${BQ_DATASET}.${BQ_TABLE}: ${ROW_COUNT}"
echo ""
echo "Run the following in the BigQuery console to do a quick spot-check:"
echo "  SELECT * FROM \`${GCP_PROJECT_ID}.${BQ_DATASET}.${BQ_TABLE}\` LIMIT 10;"

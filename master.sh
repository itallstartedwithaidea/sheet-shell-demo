#!/usr/bin/env bash
# Deploy the shellRunner Cloud Function. Settings come from .env (see .env.example).
set -euo pipefail
cd "$(dirname "$0")"

if [ ! -f .env ]; then
  echo "Copy .env.example to .env and fill it in first." >&2
  exit 1
fi
set -a
# shellcheck disable=SC1091
. ./.env
set +a

: "${PROJECT_ID:?Set PROJECT_ID in .env}"
: "${SHARED_SECRET:?Set SHARED_SECRET in .env}"
REGION="${REGION:-us-central1}"

# "^|^" makes | the separator, so values can contain commas.
gcloud functions deploy shellRunner \
  --project "$PROJECT_ID" --region "$REGION" \
  --gen2 --runtime python312 --entry-point run \
  --source . --trigger-http --allow-unauthenticated --memory 256Mi \
  --set-env-vars "^|^SHARED_SECRET=$SHARED_SECRET|SMTP_USER=${SMTP_USER:-}|SMTP_PASS=${SMTP_PASS:-}"

echo "Deployed: https://$REGION-$PROJECT_ID.cloudfunctions.net/shellRunner"

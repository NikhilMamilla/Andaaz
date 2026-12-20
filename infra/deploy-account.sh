#!/usr/bin/env bash
# Plan B: deploy the whole Andaaz stack into another AWS account in one command, then seed the family book.
#   bash infra/deploy-account.sh <aws-profile> [region] [enable-cdn true|false]
# First, once: aws configure --profile <aws-profile>   (an IAM user with admin rights in that account)
# It probes every service the stack needs before deploying: new AWS accounts block Bedrock, Transcribe and
# CloudFront until AWS verifies them, and a CloudFront failure would roll back the whole stack.
set -euo pipefail
PROFILE="${1:?usage: deploy-account.sh <aws-profile> [region] [enable-cdn]}"
REGION="${2:-ap-south-1}"
CDN="${3:-auto}"
MODEL="${MODEL_ID:-global.amazon.nova-2-lite-v1:0}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PY="${PYTHON:-$ROOT/.venv/Scripts/python}"; [ -x "$PY" ] || PY=python3
SAM="${SAM:-$ROOT/.venv/Scripts/sam.exe}"; [ -x "$SAM" ] || SAM=sam
export AWS_PROFILE="$PROFILE" AWS_DEFAULT_REGION="$REGION" AWS_REGION="$REGION" SAM_CLI_TELEMETRY=0 PYTHONIOENCODING=utf-8
aws() { "$PY" -m awscli "$@"; }

echo "== account: $(aws sts get-caller-identity --query Arn --output text)"
probe() { if "$@" >/dev/null 2>&1; then echo ok; else echo BLOCKED; fi; }
T=$(probe aws transcribe list-transcription-jobs --max-results 1)
B=$(probe "$PY" -c "import boto3; boto3.client('bedrock-runtime').converse(modelId='$MODEL', messages=[{'role':'user','content':[{'text':'hi'}]}], inferenceConfig={'maxTokens':5})")
C=$(probe aws cloudfront list-distributions --max-items 1)
echo "== transcribe=$T bedrock($MODEL)=$B cloudfront-api=$C"
[ "$T" = ok ] && [ "$B" = ok ] || { echo "Transcribe or Bedrock is blocked in this account/region; pick another account or region."; exit 1; }
# CloudFront list works even on unverified accounts, so only enable it when asked or already known good.
[ "$CDN" = auto ] && CDN=false

cd "$ROOT/infra"
"$SAM" deploy -t template.yaml --stack-name andaaz --region "$REGION" --profile "$PROFILE" --resolve-s3 \
  --capabilities CAPABILITY_IAM --no-confirm-changeset --no-fail-on-empty-changeset --no-progressbar \
  --parameter-overrides "ModelId=$MODEL" "BedrockRegion=$REGION" "EnableCdn=$CDN"

cd "$ROOT"
shopt -s nullglob
seeds=(demo/seed/*/recipe.json)
[ ${#seeds[@]} -gt 0 ] || seeds=(contracts/sample-recipe.json)
"$PY" backend/scripts/seed.py "${seeds[@]}" --region "$REGION"
aws cloudformation describe-stacks --stack-name andaaz --query "Stacks[0].Outputs[].[OutputKey,OutputValue]" --output table

#!/usr/bin/env bash
# Sends bookings to the live version, and prints one line for each minute.
# bash send.sh 600 12   ->  600 bookings a minute, for 12 minutes. Stop earlier with Ctrl+C.
set -euo pipefail
per_minute=${1:?how many bookings a minute}; minutes=${2:?how many minutes}
[ "$per_minute" -le 600 ] && [ "$minutes" -le 30 ] || { echo "At most 600 a minute, and 30 minutes."; exit 1; }
answer=$(mktemp); trap 'rm -f "$answer"' EXIT
for _ in $(seq "$minutes"); do
  start=$(date +%H:%M)
  AWS_MAX_ATTEMPTS=1 aws lambda invoke --function-name brackenhall-patients --cli-read-timeout 120 \
    --cli-binary-format raw-in-base64-out --payload "{\"bookings\": $per_minute}" "$answer" > /dev/null
  echo "$start  $(tr -d '{}"' < "$answer")"
done

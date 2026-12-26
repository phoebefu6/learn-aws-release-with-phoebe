#!/usr/bin/env bash
# Releases one version with CodeDeploy: 10% first, everybody after five minutes.
# bash release.sh good.py     or: bash release.sh bad.py
set -euo pipefail
file=${1:?which file}; name=brackenhall-booking
old=$(aws lambda get-alias --function-name $name --name live --query FunctionVersion --output text)

box=$(mktemp -d); trap 'rm -rf "$box"' EXIT
cp "$file" "$box/index.py"; (cd "$box" && zip -q code.zip index.py)
aws lambda update-function-code --function-name $name --zip-file "fileb://$box/code.zip" > /dev/null
aws lambda wait function-updated-v2 --function-name $name
new=$(aws lambda publish-version --function-name $name --query Version --output text)
[ "$new" != "$old" ] || { echo "Version $new is already live."; exit 1; }

# The repair of step 5 reads this. The version before the release is the last good one.
aws ssm put-parameter --name /brackenhall/last-good --type String --overwrite --value "$old" > /dev/null

plan="{\"version\":0.0,\"Resources\":[{\"booking\":{\"Type\":\"AWS::Lambda::Function\",\"Properties\":{\"Name\":\"$name\",\"Alias\":\"live\",\"CurrentVersion\":\"$old\",\"TargetVersion\":\"$new\"}}}]}"
revision=$(PLAN=$plan python3 -c 'import json, os; print(json.dumps({"revisionType": "AppSpecContent", "appSpecContent": {"content": os.environ["PLAN"]}}))')
id=$(aws deploy create-deployment --application-name $name --deployment-group-name live --revision "$revision" --query deploymentId --output text)
echo "$(date +%H:%M:%S)  release $id: version $old to version $new"

while true; do
  status=$(aws deploy get-deployment --deployment-id "$id" --query deploymentInfo.status --output text)
  share=$(aws lambda get-alias --function-name $name --name live --query '[FunctionVersion, RoutingConfig.AdditionalVersionWeights]' --output json | tr -d ' \n')
  echo "$(date +%H:%M:%S)  $status  live: $share"
  case $status in Succeeded|Failed|Stopped) break ;; esac
  sleep "${PAUSE:-20}"
done
[ "$status" = Succeeded ] && echo "Everybody has version $new." || echo "It stopped. CodeDeploy sends everybody back to version $old. Check with: aws lambda get-alias --function-name $name --name live"

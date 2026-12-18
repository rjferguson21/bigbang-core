#!/usr/bin/env bash
# Print the newest release of a chart with the given appVersion:
#   chart-for-appversion.sh REPO CHART APPVERSION
set -euo pipefail
repo=$1 chart=$2 app=$3
version=$(curl -fsSL "${repo%/}/index.yaml" |
  yq -r ".entries.\"$chart\"[] | select(.appVersion == \"$app\" or .appVersion == \"v$app\" or \"v\" + .appVersion == \"$app\") | .version" |
  sort -V | tail -1)
[ -n "$version" ] || { echo "no $chart release with appVersion $app" >&2; exit 1; }
echo "$version"

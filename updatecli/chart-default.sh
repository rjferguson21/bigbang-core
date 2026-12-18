#!/usr/bin/env bash
# Print a default from an upstream chart release: chart-default.sh REPO CHART VERSION FILE EXPR
# FILE is relative to the chart root (e.g. Chart.yaml, values.yaml,
# charts/kube-state-metrics/Chart.yaml); EXPR is a yq expression.
set -euo pipefail
repo=$1 chart=$2 version=$3 file=$4 expr=$5
cache="${TMPDIR:-/tmp}/updatecli-charts/$chart-$version"
if [ ! -d "$cache/$chart" ]; then
  mkdir -p "$cache"
  helm pull --repo "$repo" "$chart" --version "$version" --untar --untardir "$cache" >/dev/null
fi
yq -e "$expr" "$cache/$chart/$file"

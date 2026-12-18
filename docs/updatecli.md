# Dependency updates

[updatecli](https://www.updatecli.io/) keeps the bundled charts and their Iron
Bank images current. `.github/workflows/updatecli.yaml` runs it on Monday
mornings (or on demand via workflow dispatch) and opens one PR per pipeline
from an `updatecli/main/<pipeline>` branch.

## Packages

`updatecli/package.yaml` is a single pipeline template; each package has a
values file in `updatecli/values/` (istio covers its five charts, monitoring
also pins prometheus-operator-crds). A values file declares:

- `charts`: upstream subcharts, the semver range to follow (`versions`, the
  current major by default; majors are a deliberate edit), and every
  `Chart.yaml` dependency to bump. `appVersionOf: <image>` instead picks the
  newest release whose appVersion equals that image's tag (prometheus-operator-crds
  follows the operator that kube-prometheus-stack ships).
- `images`, each either
  - coupled (`from: <chart> <file> <yq expression>`): the tag that chart
    release expects, read from its `Chart.yaml`, `values.yaml` or a bundled
    subchart by `updatecli/chart-default.sh`; or
  - independent (`track` + `tagfilter`): the newest Iron Bank tag of the same
    shape within the range (kubectl, ubi, base, ...).
- where each image's tag lives: `keys` (YAML paths in `values.yaml`) and `refs`
  (files containing `image:tag`, such as `helm.sh/images` annotations).

A package's pipeline is atomic: it runs only if Iron Bank has every coupled
tag, so a chart upgrade waits for Iron Bank instead of mixing versions. When
upstream changes a tag convention (kube-prometheus-stack 96 added
`-distroless`), the check fails and the pipeline is skipped until the `yq`
expression is adjusted.

Loki's image is independent on purpose: Big Bang runs a newer loki than its
chart's appVersion, which coupling would downgrade.

`tests/updatecli_test.py` fails when a chart gains an Iron Bank image, a tag
location or a subchart that no values file declares, and when a declared key
or reference doesn't exist. To add or refresh a package:

```bash
python3 updatecli/scaffold.py core/<package>   # starting values, all images independent
# mark images that must match the chart with `from:`, then
updatecli diff --config updatecli/package.yaml --values updatecli/values/<package>.yaml
```

## Repository

`updatecli/repo.yaml` covers the rest: the bigbang-operator chart and image
(`core/values.yaml`, `zarf/zarf.yaml`; only once the image is published), the
bb-k3d chart in `Taskfile.yml`, the Gateway API version, and the GitHub
Actions (autodiscovery, one PR, exact versions).

## Finishing a PR

updatecli only edits versions. `.github/workflows/update-finalize.yaml` then
runs `scripts/finalize_update.py` and `task readme` on every `updatecli/*` PR
and commits the rest, the same way a hand-made package change looks:

- chart version: `<upstream>-bb.0` when the upstream subchart (or the Gateway
  API appVersion) moved, otherwise `-bb.N+1`;
- re-vendored `charts/*.tgz`, and fresh Gateway API CRDs;
- a CHANGELOG entry listing the subchart and image changes;
- `zarf/zarf.yaml`'s image list rebuilt from the core charts' `helm.sh/images`;
- an operator bump also bumps the core chart's patch version and CHANGELOG;
- regenerated READMEs.

The script derives everything from `main`, so it is safe to re-run. Still
check each PR for `appVersion` / `bigbang.dev/applicationVersions` and values
changes the new upstream chart needs. To finish a branch locally:

```bash
python3 scripts/finalize_update.py origin/main && task readme
```

## Setup

Repository secrets:

- `RENOVATE_TOKEN` (required; the name predates updatecli): a fine-grained PAT
  for this repository with Contents, Pull requests, Issues and Workflows
  read/write. It is used instead of `GITHUB_TOKEN` so updatecli's and
  update-finalize's pushes trigger CI.
- `REGISTRY1_USERNAME` / `REGISTRY1_PASSWORD`: Iron Bank robot account. GitHub
  runners can't list Iron Bank tags anonymously.

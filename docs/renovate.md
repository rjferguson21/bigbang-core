# Dependency updates

[Renovate](https://docs.renovatebot.com/) keeps the bundled charts current. It
runs self-hosted from `.github/workflows/renovate.yaml` (daily, creating new
branches only on Monday mornings, or on demand via workflow dispatch) with
the repository config in `renovate.json5`.

## What it updates

- Upstream subcharts in each package's `chart/Chart.yaml`.
- Images in each package's `chart/values.yaml` and its `helm.sh/images`
  annotation, together.
- The Gateway API CRD version (`core/gateway-api`).
- The bigbang-operator chart and image (`core/values.yaml`, `zarf/zarf.yaml`).
- The bb-k3d chart in `Taskfile.yml` and the GitHub Actions.

Updates are grouped one PR per package (one `istio` PR for the five Istio
charts), with major upgrades in separate `major-*` PRs. The Dependency
Dashboard issue lists everything pending.

## Packages with coupled images (updatecli)

Renovate updates each image to the newest Iron Bank tag, which can pair a
chart with images from a different release of it (for example
kube-prometheus-stack 87.x with the operator from 96.x). Packages where that
matters are updated by [updatecli](https://www.updatecli.io/) instead, from
`.github/workflows/updatecli.yaml` (Monday mornings, or on demand):

- `updatecli/coupled.yaml` is one pipeline template; each package has a
  values file in `updatecli/values/` naming the upstream chart, the images
  that must match it, where in that chart release each version comes from
  (`<file> <yq expression>`, read by `updatecli/chart-default.sh`), and the
  `values.yaml` keys that hold it.
- A pipeline bumps the subchart and sets those images to the versions that
  chart release ships, in `values.yaml` and `helm.sh/images`. It runs only if
  Iron Bank has every one of those tags, so a chart upgrade waits for Iron
  Bank rather than mixing versions.
- PRs come from `updatecli/main/coupled-<package>` branches and get the same
  finalize commit as Renovate's.
- `renovate.json5` disables those charts and images (`tests/updatecli_test.py`
  checks it) so the two tools don't compete.

Currently: monitoring (kube-prometheus-stack). To add a package, write its
values file, check it with
`updatecli diff --config updatecli/coupled.yaml --values updatecli/values/<package>.yaml`,
and disable the same dependencies in `renovate.json5`. When upstream changes a
tag convention (kube-prometheus-stack 96 added `-distroless` suffixes), the
Iron Bank check fails and the pipeline is skipped until the `yq` expression is
adjusted.

## Finishing a PR

Renovate only edits versions. `.github/workflows/renovate-finalize.yaml` then
runs `scripts/renovate_finalize.py` and `task readme` on every `renovate/*`
and `updatecli/*` PR and commits the rest, the same way a hand-made package change looks:

- chart version: `<upstream>-bb.0` when the upstream subchart (or the Gateway
  API appVersion) moved, otherwise `-bb.N+1`;
- re-vendored `charts/*.tgz`, and fresh Gateway API CRDs;
- a CHANGELOG entry listing the subchart and image changes;
- `zarf/zarf.yaml`'s image list rebuilt from the core charts' `helm.sh/images`;
- an operator bump also bumps the core chart's patch version and CHANGELOG;
- regenerated READMEs.

The script derives everything from `main`, so it is safe to re-run, and
Renovate keeps rebasing finalized branches (`gitIgnoredAuthors`). Still check
each PR for `appVersion` / `bigbang.dev/applicationVersions` and values
changes the new upstream chart needs. To finish a branch locally:

```bash
python3 scripts/renovate_finalize.py origin/main && task readme
```

## Setup

Repository secrets:

- `RENOVATE_TOKEN` (required): a fine-grained PAT for this repository with
  Contents, Pull requests, Issues and Workflows read/write. It is used instead
  of `GITHUB_TOKEN` so pushes from Renovate and renovate-finalize trigger CI.
- `REGISTRY1_USERNAME` / `REGISTRY1_PASSWORD` (optional): Iron Bank
  credentials. Tag lookups work anonymously without them.

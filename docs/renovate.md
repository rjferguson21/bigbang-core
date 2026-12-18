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

## Finishing a PR

Renovate only edits versions. `.github/workflows/renovate-finalize.yaml` then
runs `scripts/renovate_finalize.py` and `task readme` on every `renovate/*`
PR and commits the rest, the same way a hand-made package change looks:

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

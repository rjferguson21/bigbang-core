# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

## [1.32.1-bb.0] (2026-12-18)

### Changed

- Update gateway subchart from 1.30.4 to 1.32.1
- Update proxyv2 image from `registry1.dso.mil/ironbank/opensource/istio/proxyv2:1.30.4` to `registry1.dso.mil/ironbank/opensource/istio/proxyv2:1.32.1`
- Update kubectl image from `registry1.dso.mil/ironbank/opensource/kubernetes/kubectl:v1.35` to `registry1.dso.mil/ironbank/opensource/kubernetes/kubectl:v1.37`

## [1.30.4-bb.5] (2026-10-15)

### Removed

- Big Bang gluon proxy-convergence wait-job (templates/tests/test-wait-job.yaml + wait/wait.sh) and the `gluon` chart dependency. The gateway HelmRelease now reports Ready once its Deployment is Available.

## [1.30.4-bb.4] (2026-10-12)

### Fixed

- Gateway proxy wait job now compares only the image tag's version prefix, so it tolerates registries that append a suffix to the tag (e.g. Zarf rewrites `:1.30.4` to `:1.30.4-zarf-<hash>` in airgap). Previously the job looped and failed because the rewritten tag never matched istiod's version exactly.

## [1.30.4-bb.3] (2026-10-09)

### Changed

- load-balancer-subnets ingress definition now resolves from the operator's shared global config instead of a package-local copy

## [1.30.4-bb.2] (2026-10-08)

### Fixed

- Gateway was unreachable under the operator's default-deny NetworkPolicies: added the umbrella's per-gateway ingress (web ports from load-balancer-subnets) and egress (gateway to any pod) rules

## [1.30.4-bb.1] (2026-09-27)

### Added

- Initial chart based on repo1 istio-gateway 1.30.4-bb.1, with a bigbang.dev/v1alpha1 Package CR replacing the bb-common dependency for NetworkPolicy configuration

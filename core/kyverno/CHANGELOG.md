# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

## [3.10.0-bb.0] (2026-12-18)

### Changed

- Update kyverno subchart from 3.9.1 to 3.10.0
- Update kyverno image from `registry1.dso.mil/ironbank/opensource/kyverno:v1.19.1` to `registry1.dso.mil/ironbank/opensource/kyverno:v1.20.0`
- Update kyvernopre image from `registry1.dso.mil/ironbank/opensource/kyverno/kyvernopre:v1.19.1` to `registry1.dso.mil/ironbank/opensource/kyverno/kyvernopre:v1.20.0`
- Update reports-controller image from `registry1.dso.mil/ironbank/opensource/kyverno/kyverno/reports-controller:v1.19.1` to `registry1.dso.mil/ironbank/opensource/kyverno/kyverno/reports-controller:v1.20.0`
- Update background-controller image from `registry1.dso.mil/ironbank/opensource/kyverno/kyverno/background-controller:v1.19.1` to `registry1.dso.mil/ironbank/opensource/kyverno/kyverno/background-controller:v1.20.0`
- Update cleanup-controller image from `registry1.dso.mil/ironbank/opensource/kyverno/kyverno/cleanup-controller:v1.19.1` to `registry1.dso.mil/ironbank/opensource/kyverno/kyverno/cleanup-controller:v1.20.0`
- Update kyvernocli image from `registry1.dso.mil/ironbank/opensource/kyverno/kyvernocli:v1.19.1` to `registry1.dso.mil/ironbank/opensource/kyverno/kyvernocli:v1.20.0`
- Update readiness-checker image from `registry1.dso.mil/ironbank/opensource/kyverno/kyverno/readiness-checker:v1.19.1` to `registry1.dso.mil/ironbank/opensource/kyverno/kyverno/readiness-checker:v1.20.0`

## [3.9.1-bb.2] (2026-10-15)

### Removed

- Big Bang gluon test scaffolding (templates/tests + tests/{manifests,scripts}) and the `gluon` chart dependency.

## [3.9.1-bb.1] (2026-10-15)

### Removed

- OpenShift support: the SCC ClusterRoleBinding and NetworkAttachmentDefinition templates and the `openshift` value (this distribution targets k3s/k3d, not OpenShift).

## [3.9.1-bb.0] (2026-09-27)

### Added

- Initial chart based on repo1 kyverno 3.9.1-bb.0, with a bigbang.dev/v1alpha1 Package CR replacing the bb-common dependency for Istio and NetworkPolicy configuration

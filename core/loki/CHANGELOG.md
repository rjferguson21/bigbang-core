# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

## [6.55.0-bb.6] (2026-12-18)

### Changed

- Update loki image from `registry1.dso.mil/ironbank/opensource/grafana/loki:3.7.1` to `registry1.dso.mil/ironbank/opensource/grafana/loki:3.7.11`
- Update kubectl image from `registry1.dso.mil/ironbank/opensource/kubernetes/kubectl:v1.34.6` to `registry1.dso.mil/ironbank/opensource/kubernetes/kubectl:v1.37.4`
- Update grafana-enterprise-logs image from `registry1.dso.mil/ironbank/grafana/grafana-enterprise-logs:v3.6.5` to `registry1.dso.mil/ironbank/grafana/grafana-enterprise-logs:v3.6.21`

## [6.55.0-bb.5] (2026-10-15)

### Changed

- Inherit the optional inbound route gateway from operator global route defaults.

## [6.55.0-bb.4] (2026-10-15)

### Removed

- Big Bang gluon script-test (templates/tests + tests/scripts) and the `gluon` chart dependency.

## [6.55.0-bb.3] (2026-10-15)

### Removed

- OpenShift support: the SCC ClusterRoleBinding template and the `openshift` value (this distribution targets k3s/k3d, not OpenShift).

## [6.55.0-bb.2] (2026-09-25)

### Added

- Initial chart wrapping upstream loki 6.55.0 under the `upstream` alias, with a bigbang.dev/v1alpha1 Package CR replacing the bb-common dependency for Istio, NetworkPolicy, and route configuration

### Changed

- Converted from a fork of the upstream chart to a thin wrapper; Big Bang overrides live under `upstream:` in values, minio-instance is no longer bundled (storage defaults to filesystem)

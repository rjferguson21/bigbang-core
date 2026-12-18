# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

## [4.6.4-bb.0] (2026-12-18)

### Changed

- Update k8s-monitoring subchart from 4.3.1 to 4.6.4
- Update alloy image from `registry1.dso.mil/ironbank/opensource/grafana/alloy:v1.18.0` to `registry1.dso.mil/ironbank/opensource/grafana/alloy:v1.23.0`
- Update alloy-operator image from `registry1.dso.mil/ironbank/opensource/grafana/alloy-operator:1.11.0` to `registry1.dso.mil/ironbank/opensource/grafana/alloy-operator:1.17.0`
- Update prometheus-config-reloader image from `registry1.dso.mil/ironbank/opensource/prometheus-operator/prometheus-config-reloader:v0.92.1` to `registry1.dso.mil/ironbank/opensource/prometheus-operator/prometheus-config-reloader:v0.96.0`

## [4.3.1-bb.6] (2026-10-15)

### Removed

- Big Bang gluon script-test (templates/tests + tests/scripts) and the `gluon` chart dependency.

## [4.3.1-bb.5] (2026-09-25)

### Added

- Initial chart based on repo1 alloy 4.3.1-bb.5, with a bigbang.dev/v1alpha1 Package CR replacing the bb-common dependency for Istio and NetworkPolicy configuration

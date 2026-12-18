# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

## [87.10.1-bb.11] (2026-12-18)

### Added

- Disabled-by-default `alertmanager` outbound route for external alert receivers. With the egress gateway enabled, it is bound to the egress waypoint and admits only the Alertmanager service account.

## [87.10.1-bb.10] (2026-10-28)

### Added

- Restore the admission-webhook and metrics-upgrade kube-API egress as Helm-hook NetworkPolicies and the `hookNetworkPolicies.egress` value.

### Removed

- The admission-webhook and metrics-upgrade `networkPolicies.egress` entries from the Package CR.

### Fixed

- Monitoring pre-install admission-webhook hook Job failing with `connection reset by peer` when grafana's namespace default-deny pre-exists (#25); the hook netpol now exists in the hook phase again rather than arriving via the post-hook Package CR.

## [87.10.1-bb.9] (2026-10-16)

### Changed

- Reference the operator's shared `control-plane-subnets` ingress definition for the prometheus-operator webhook (`:10250`) instead of inlining `0.0.0.0/0`.

## [87.10.1-bb.8] (2026-10-15)

### Changed

- Declare admission-webhook and metrics-upgrade kube-API egress in the Package CR instead of standalone Helm-hook NetworkPolicies, letting the operator manage them as persistent, release-scoped policies.

### Removed

- Standalone hook NetworkPolicy templates and the `hookNetworkPolicies.egress` value.

## [87.10.1-bb.7] (2026-10-15)

### Changed

- Render admission-webhook and metrics-upgrade NetworkPolicies directly as Helm hooks with configurable egress.

### Removed

- Shared operator Helm library dependency and hook cleanup markers.

## [87.10.1-bb.6] (2026-10-15)

### Changed

- Use the shared operator Helm integration for admission and metrics upgrade hook networking, and inherit the global ingress gateway.

### Fixed

- Allow the metrics upgrade hook to render when optional global image settings are absent.

## [87.10.1-bb.5] (2026-10-15)

### Added

- Hook NetworkPolicy allowing the admission-webhook patch Jobs egress to the kube API. In ambient mode ztunnel enforces NetworkPolicy and the namespace default-deny blocked the hook pods, crashlooping the create Job so the release never went Ready. Systemic fix tracked in bigbang-operator#12.

## [87.10.1-bb.4] (2026-10-15)

### Removed

- Unused `gluon` chart dependency (no gluon test templates are present in this chart).

## [87.10.1-bb.3] (2026-10-15)

### Removed

- OpenShift support: the SCC ClusterRoleBinding and NetworkAttachmentDefinition templates (the whole templates/bigbang/openshift directory) and the `openshift` value (this distribution targets k3s/k3d, not OpenShift).

## [87.10.1-bb.2] (2026-09-27)

### Added

- Initial chart based on repo1 monitoring 87.10.1-bb.2, with a bigbang.dev/v1alpha1 Package CR replacing the bb-common dependency for Istio, NetworkPolicy, and route configuration

# Changelog

## [0.6.0] (2026-12-18)

### Added

- `task ext:up` / `ext:down`: stand-in external services (postgres, garage S3, valkey from the CI dependency stack) on the cluster network, resolvable in-cluster as `*.ext.test`.
- `task egress:ext:test`: egress matrix against those services (through the waypoint, refused, blocked, direct and shared-host cases, classified by the waypoint's RBAC counters).
- `dev/values/external-deps.yaml`: loki on S3, grafana on postgres/redis, with outbound routes through the egress waypoint.

### Changed

- Bump bigbang-operator to 0.8.0: waypoint-bound outbound routes render as one shared ServiceEntry per host in the waypoint namespace, so several Packages can route the same host.

## [0.5.0] (2026-12-17)

### Added

- `gateway-api` package (standard-channel Gateway API CRDs 1.5.1), deployed in ambient mode for Istio waypoints.
- Alpha `istio.egressGateway.enabled` (ambient only): deploys the `istio-egress-gateway` package (the `istio-egress/egress-waypoint` waypoint with a default-deny AuthorizationPolicy) and sets the operator's global egress waypoint, so ambient Packages' outbound routes bind to it.
- `requiresEgressGateway` package flag.
- `task operator:local` (deploy an operator built from a local checkout), `task egress:test` (end-to-end waypoint enforcement check) and the `dev/values/egress-gateway.yaml` overlay.

### Changed

- Bump bigbang-operator to 0.7.0 (egress waypoint support; 0.6.0 dropped the unused Helm hook helper chart).

## [0.4.1] (2026-10-16)

### Added

- Shared `control-plane-subnets` ingress definition (private RFC1918 ranges) in the operator globalConfig; istiod and monitoring reference it for their control-plane webhook ingress instead of inlining `0.0.0.0/0`.

## [0.4.0] (2026-10-15)

### Changed

- Configure shared ingress gateway defaults and the public gateway workload identity through bigbang-operator.
- Install the pinned operator OCI chart through Flux and create Job NetworkPolicies directly with Helm hooks in the package charts.
- Remove the vendored operator chart and CRD; keep deployment configuration in core values.

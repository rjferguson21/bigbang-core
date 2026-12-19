# Architecture

## Components

```mermaid
flowchart TB
  task["Taskfile"]

  subgraph cluster["k3d cluster (bb-k3d: MetalLB + Flux)"]
    subgraph flux["Reconciled by Flux"]
      gitrepo["GitRepository<br/>gitea snapshot or REPO_URL"]
      parent["HelmRelease bigbang-core<br/>core/ chart"]
      children["HelmRelease per core package<br/>dependsOn by wave"]
    end
    operator["bigbang-operator<br/>OCI chart, wave 0"]
    corecharts["Core package charts<br/>istiod, kyverno, monitoring, ..."]
    appcharts["App package charts<br/>kiali, keycloak, tempo, ..."]
    pkgcr[("Package CRs<br/>bigbang.dev/v1alpha1")]
    generated["Istio + NetworkPolicy resources<br/>AuthorizationPolicy, PeerAuthentication,<br/>ServiceEntry, VirtualService, NetworkPolicy"]
  end

  task -->|"core:deploy"| gitrepo
  task -->|"packages:deploy<br/>(helm install)"| appcharts
  gitrepo -->|chart source| parent
  parent -->|renders| children
  children -->|installs| operator
  children -->|installs| corecharts
  corecharts -->|emit| pkgcr
  appcharts -->|emit| pkgcr
  operator -->|watches| pkgcr
  operator -->|generates| generated
```

Core packages install in waves. Each HelmRelease `dependsOn` every enabled
package in a lower wave, so a wave starts only when the one before is Ready:

```mermaid
flowchart LR
  w0["Wave 0<br/>bigbang-operator<br/>prometheus-operator-crds<br/>istio-crds<br/>gateway-api*"]
  w1["Wave 1<br/>istiod<br/>istio-cni*, ztunnel*<br/>kyverno"]
  w2["Wave 2<br/>istio-gateway<br/>kyverno-policies<br/>istio-egress-gateway (alpha)"]
  w3["Wave 3<br/>monitoring, loki<br/>grafana, alloy"]
  w0 --> w1 --> w2 --> w3
```

\* Ambient mode only (the default). The `minimal` profile drops kyverno,
kyverno-policies and wave 3. App packages are not part of the waves: they are
installed with Helm once core is up.

## How it fits together

- **[`core/`](https://github.com/rjferguson21/bigbang-core/blob/main/core/README.md)** is a Helm chart that renders one Flux
  `HelmRelease` per core package, sequenced by `wave` (operator and CRDs
  first, then istiod and kyverno, then the gateway and policies, then
  monitoring, loki, grafana and alloy). `core/bigbang-core.yaml` holds the
  `GitRepository` and the parent `HelmRelease` that sources the chart.
- **`packages/`** holds one wrapper chart per app. Every chart carries a
  `bigbangPackage` values block (istio, networkPolicies, routes, in the
  bb-common shapes) that becomes the Package CR, and an `upstream` block
  passed to the vendored upstream chart. Each package has its own README.
- **The operator** (published OCI chart, wave 0) must be running before
  anything else, since every chart in both trees emits a Package CR. Core renders
  an `OCIRepository` for the pinned chart and a HelmRelease with `chartRef`;
  the published chart installs the operator and its CRD. Configure the URL and
  tag through `packages.bigbang-operator.oci` and deployment settings through
  `.values`. Other packages continue using local `chart` paths. The Zarf bundle
  includes the operator chart as an OCI artifact alongside its image, so its
  agent can redirect the OCIRepository to the bundled registry.

## Repo layout

```
core/              # Flux parent chart + local core packages (Istio, Kyverno, observability)
packages/          # app packages (keycloak, gitlab, kiali, logging, security tools, …)
dev/values/        # overlays for the dev/CI clusters (upstream-images, per-package tweaks)
tests/             # shared end-to-end suite, run against a deployed cluster
Taskfile.yml       # dev harness: k3d cluster, core via Flux, packages via helm
.github/workflows/ # CI: k3d cluster + minimal profile on upstream images
deps.md            # the umbrella's HelmRelease dependency graph, for reference
```

## Ambient mode

Istio ambient is the default mesh mode (`istio.ambient.enabled: true`): the
`istio-cni` and `ztunnel` packages deploy, istiod runs with ambient/HBONE,
`istio.ambient.enabled` is set on every Package CR (so the operator generates
HBONE-aware policies and drops the sidecar resources), and mesh namespaces are
labeled `istio.io/dataplane-mode=ambient` instead of `istio-injection=enabled`.

Set `istio.ambient.enabled: false` for classic sidecar mode (istiod injects an
istio-proxy sidecar into mesh pods; `istio-cni`/`ztunnel` are not deployed).
Ambient mode also deploys the `gateway-api` package (standard-channel Gateway
API CRDs), which Istio waypoints are built on.

## Egress gateway (alpha)

`istio.egressGateway.enabled: true` (ambient only) routes package egress
through one shared [waypoint](https://istio.io/latest/docs/ambient/usage/waypoint/):

- The `istio-egress-gateway` package deploys the `egress-waypoint` Gateway in
  the `istio-egress` namespace, with a default-deny AuthorizationPolicy on it.
  It runs at wave 2, before any workload binds to it.
- The parent chart sets the operator's global egress waypoint
  (`globalConfig.routes.defaults.outbound.egressGateway`) to
  `istio-egress/<waypoint.name>`, derived from that package's values so the
  two can't drift.
- The operator then binds every ambient Package's outbound routes to the
  waypoint: the ServiceEntry gets the `istio.io/use-waypoint` labels, an ALLOW
  AuthorizationPolicy admits the Package's namespace (or the route's `from`
  sources) at the waypoint, and a NetworkPolicy allows HBONE (15008) to the
  waypoint pods. A route or `routes.defaults.outbound` opts out with
  `egressGateway: false`.

The waypoint only sees traffic that reaches it. Ambient has no
`REGISTRY_ONLY` equivalent, so any egress NetworkPolicy wide enough to reach
the internet directly (the shared `sso`/`storage-subnets` definitions are
`0.0.0.0/0`, and several packages ship broad egress rules) is a path around
it. Tighten those before relying on the waypoint for enforcement.

A waypoint keeps one ServiceEntry per hostname, so the operator renders bound
routes cluster-wide in the waypoint namespace: one ServiceEntry per host with
every Package's ports, and one AuthorizationPolicy per route. Packages that
disagree on a shared host's protocol, location or resolution fail with
`EgressConflict`. Before operator 0.8.0 each Package had its own ServiceEntry
and only one Package per host could reach it.

## Shared ingress configuration

The operator global ConfigMap defines the default public ingress gateway and
its pod selector and ServiceAccount identity. Configure these under
`packages.bigbang-operator.values.globalConfig.routes` and `.gateways` in
`core/values.yaml`. Monitoring, Grafana, Loki, and Policy Reporter inherit the
gateway list; route-specific `gateways` and Package
`routes.defaults.inbound.gateways` override the shared default. Standalone
installs of these charts need one of those defaults or an explicit route list.
Gateway definitions also apply to packages that retain explicit gateway lists.
Egress waypoint configuration is covered under
[Egress gateway](#egress-gateway-alpha).

## Helm hook networking

Monitoring renders NetworkPolicy hooks for its admission create/patch Jobs and
metrics-upgrade Job. Twistlock renders one for its volume-upgrade Job. Each
policy selects only its Job pods in the release and runs before the Job using
a lower hook weight. The charts render their regular Package CR directly;
Job policies do not depend on the operator Helm library or cleanup markers.

Policies follow the Job enablement settings and require both
`bigbangPackage.enabled` and `bigbangPackage.networkPolicies.enabled`.
`hookNetworkPolicies.egress` in each chart supplies the egress rules: private
API endpoints on TCP 443/6443, cluster DNS on UDP/TCP 53, and istiod on TCP 15012.
Override this list for other API addresses/ports, NodeLocal DNS, or a different
mesh control-plane location. These rules render offline and are independent
of the operator's global network definitions.

Policies use `before-hook-creation` so Helm replaces them at the next matching
hook execution. They remain after the Jobs finish and may remain after
uninstall or disabling the Jobs; remove them manually when retiring the
release. Their selectors restrict access to the corresponding hook pods.

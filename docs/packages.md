# Packages

## Core packages

Deployed by Flux from `core/` in install order. Enable or disable them in
`core/values.yaml`.

| Package | What it installs |
|---|---|
| bigbang-operator | The operator and `packages.bigbang.dev` CRD ([docs](https://rjferguson21.github.io/bigbang-operator/)) |
| prometheus-operator-crds | ServiceMonitor and other Prometheus Operator CRDs |
| istio-crds | Istio CRDs |
| gateway-api | Gateway API CRDs (ambient waypoints) |
| [istiod](reference/core/istiod.md) | Istio control plane |
| [istio-gateway](reference/core/istio-gateway.md) | Ingress gateways |
| istio-egress-gateway | Shared egress waypoint (alpha, `istio.egressGateway.enabled`) |
| istio-cni | Istio CNI node agent (ambient only) |
| ztunnel | Per-node L4 mTLS proxy (ambient only) |
| [kyverno](reference/core/kyverno.md) | Kyverno policy engine |
| [kyverno-policies](reference/core/kyverno-policies.md) | Big Bang's Kyverno policy set |
| [monitoring](reference/core/monitoring.md) | kube-prometheus-stack |
| [loki](reference/core/loki.md) | Grafana Loki |
| [grafana](reference/core/grafana.md) | Grafana |
| [alloy](reference/core/alloy.md) | Grafana Alloy telemetry collector |

## App packages

Installed with Helm on top of core, from `packages/`.

| Package | What it installs |
|---|---|
| [eck-operator](reference/packages/eck-operator.md) | Elastic Cloud on Kubernetes operator |
| [elasticsearch-kibana](reference/packages/elasticsearch-kibana.md) | Elasticsearch and Kibana via ECK |
| [fluentbit](reference/packages/fluentbit.md) | Fluent Bit log forwarder |
| [gitlab](reference/packages/gitlab.md) | GitLab (external postgres, object storage and redis in dev) |
| [keycloak](reference/packages/keycloak.md) | Keycloak identity provider |
| [kiali](reference/packages/kiali.md) | Kiali service mesh observability |
| [kyverno-reporter](reference/packages/kyverno-reporter.md) | Policy Reporter (Kyverno policy reports UI/metrics) |
| [neuvector](reference/packages/neuvector.md) | NeuVector container security |
| [tempo](reference/packages/tempo.md) | Grafana Tempo tracing |
| [twistlock](reference/packages/twistlock.md) | Prisma Cloud Compute |

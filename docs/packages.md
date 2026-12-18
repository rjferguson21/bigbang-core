# Packages

App packages (under `packages/`):

| Package | Upstream |
|---|---|
| eck-operator | Elastic Cloud on Kubernetes operator |
| elasticsearch-kibana | Elasticsearch and Kibana via ECK |
| fluentbit | Fluent Bit log forwarder |
| gitlab | GitLab (external postgres, object storage and redis in dev) |
| keycloak | Keycloak identity provider |
| kiali | Kiali service mesh observability |
| kyverno-reporter | Policy Reporter (Kyverno policy reports UI/metrics) |
| neuvector | NeuVector container security |
| tempo | Grafana Tempo tracing |
| twistlock | Prisma Cloud Compute |

Core packages (under `core/`): bigbang-operator, prometheus-operator-crds,
istio-crds, istiod, istio-gateway, istio-cni, ztunnel, gateway-api,
istio-egress-gateway (alpha, `istio.egressGateway.enabled`), kyverno,
kyverno-policies, monitoring, loki, grafana, alloy.

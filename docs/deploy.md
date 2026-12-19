# Deploy in your environment

The [dev quickstart](index.md#dev-quickstart) builds a throwaway k3d cluster.
This page covers installing bigbang-core on a cluster you already run. The
steps are the ones `task core:deploy` automates, done by hand.

!!! warning "Prototype"
    bigbang-core is a prototype. Its defaults target the k3d dev cluster, so
    a real install has to override a few of them (step 2).

For an airgapped cluster, use the [Zarf package](https://github.com/rjferguson21/bigbang-core/blob/main/zarf/README.md)
instead; it mirrors the repo and images and wires the same pieces up for you.

## Prerequisites

- A Kubernetes cluster, plus `kubectl` and `helm` pointed at it.
- **Flux** source-controller and helm-controller, e.g. `flux install`.
- **A git URL the cluster can reach** with this repo on it: a fork, or a
  mirror in your own git server. Flux reads the charts from there.
- **Registry access.** Core images come from `registry1.dso.mil` (Iron Bank
  credentials needed). The operator comes from `ghcr.io`.
- **A LoadBalancer** for the ingress gateway Service (cloud LB or MetalLB).
- **A TLS certificate** for `*.<your domain>`.

## 1. Create the namespace and secrets

The parent HelmRelease lives in the Flux namespace (`flux-system` below).

```bash
NS=flux-system

# Registry1 pull secret; the core chart copies it into every package namespace
kubectl -n $NS create secret docker-registry private-registry \
  --docker-server=registry1.dso.mil \
  --docker-username="$REGISTRY1_USERNAME" --docker-password="$REGISTRY1_PASSWORD"

# Gateway TLS: the public gateway serves credentialName public-cert
kubectl create namespace istio-gateway
kubectl label namespace istio-gateway istio-injection=enabled
kubectl -n istio-gateway create secret tls public-cert --cert=tls.crt --key=tls.key
```

!!! note "Istio images"
    The Istio charts (istiod, istio-cni, ztunnel, gateways) don't reference
    the `private-registry` secret yet. Give your nodes registry1 credentials
    (or a registry mirror) so they can pull them.

## 2. Write your values

Start from this and adjust. Each block overrides a k3d-specific default in
[`core/values.yaml`](https://github.com/rjferguson21/bigbang-core/blob/main/core/values.yaml):

```yaml title="my-values.yaml"
domain: example.com

imagePullSecret:
  copyFromReleaseNamespace: true

packages:
  istio-gateway:
    values:
      upstream:
        service:
          annotations:
            # Drop the k3d MetalLB IP pin; add your LB annotations here
            metallb.io/loadBalancerIPs: null

  # Only on non-k3s nodes: k3s keeps CNI files under /var/lib/rancher/k3s
  istio-cni:
    values:
      upstream:
        cniConfDir: /etc/cni/net.d
        cniBinDir: /opt/cni/bin

  bigbang-operator:
    values:
      globalConfig:
        ingressDefinitions:
          # Narrow these to your node / LB subnets (default: all RFC 1918)
          control-plane-subnets:
            from:
              - ipBlock:
                  cidr: 10.0.0.0/16
          load-balancer-subnets:
            from:
              - ipBlock:
                  cidr: 10.0.0.0/16
```

Other knobs worth knowing:

| Value | Default | Use |
|---|---|---|
| `profile` | `""` | `minimal` installs only the operator, CRDs and Istio |
| `groups.policy.enabled` | `true` | Kyverno and its policies |
| `groups.observability.enabled` | `true` | monitoring, loki, grafana, alloy |
| `istio.ambient.enabled` | `true` | `false` for sidecar mode |
| `istio.egressGateway.enabled` | `false` | [Shared egress waypoint](architecture.md#egress-gateway-alpha) (alpha) |
| `packages.<name>.enabled` | `true` | Turn off a single package |
| `packages.<name>.values` | | Helm values for that package's chart |

The [core chart README](https://github.com/rjferguson21/bigbang-core/blob/main/core/README.md#values) lists every value.

Load the file into the ConfigMap the parent HelmRelease reads:

```bash
kubectl -n $NS create configmap bigbang-core-values --from-file=values.yaml=my-values.yaml
```

## 3. Apply the parent release

[`core/bigbang-core.yaml`](https://github.com/rjferguson21/bigbang-core/blob/main/core/bigbang-core.yaml)
holds the `GitRepository` and the parent `HelmRelease`:

```bash
export REPO_URL=https://github.com/<you>/bigbang-core TARGET_REVISION=main FLUX_NAMESPACE=$NS
envsubst < core/bigbang-core.yaml | kubectl apply -f -
```

For a private repo, add a `secretRef` to the `GitRepository` (see the
[Flux docs](https://fluxcd.io/flux/components/source/gitrepositories/#secret-reference)).

## 4. Watch it converge

The parent creates one HelmRelease per package, and they install in
[waves](architecture.md#components):

```bash
kubectl -n $NS get helmreleases -w
kubectl get packages -A
```

The full stack takes several minutes. If a HelmRelease stays not Ready,
`kubectl -n $NS describe helmrelease <name>` shows why; later waves wait on it.

## 5. App packages (optional)

App packages install with Helm on top of core, one release per package:

```bash
kubectl create namespace kiali
kubectl -n kiali create secret docker-registry private-registry \
  --docker-server=registry1.dso.mil \
  --docker-username="$REGISTRY1_USERNAME" --docker-password="$REGISTRY1_PASSWORD"
helm upgrade --install kiali packages/kiali/chart -n kiali \
  --set domain=example.com \
  --set bigbangPackage.istio.enabled=true \
  --set bigbangPackage.networkPolicies.enabled=true
```

See [Packages](packages.md#app-packages) for the list and each package's values.

## Updating and removing

- **Update:** push to the branch the `GitRepository` tracks, or change the
  ConfigMap; Flux reconciles within a minute. `flux reconcile helmrelease
  bigbang-core -n $NS --with-source` forces it.
- **Remove:** `kubectl -n $NS delete helmrelease bigbang-core` uninstalls the
  child releases, then delete the `GitRepository` and ConfigMap.

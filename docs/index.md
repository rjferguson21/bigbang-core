# bigbang-core

A Big Bang built on the [bigbang-operator](https://rjferguson21.github.io/bigbang-operator/)
instead of `bb-common`. Each package chart wraps its upstream chart and emits a
`bigbang.dev/v1alpha1 Package` custom resource; the operator reconciles it into
the Istio and NetworkPolicy resources Big Bang would otherwise render at
template time. Flux deploys the core stack from this repo; app packages are
installed with Helm on top.

## Dev quickstart

Needs docker, [k3d](https://k3d.io), [Task](https://taskfile.dev), helm,
kubectl, [yq](https://github.com/mikefarah/yq) v4, envsubst and rsync.

```bash
git clone https://github.com/rjferguson21/bigbang-core && cd bigbang-core

# No Iron Bank creds: minimal core (operator, CRDs, Istio) on public images
task core:up UPSTREAM_IMAGES=true PROFILE=minimal CORE_VALUES=dev/values/upstream-images.yaml

# With REGISTRY1_USERNAME / REGISTRY1_PASSWORD set: the full core stack
task core:up

task status   # operator pods + Package CRs
task down     # delete the cluster
```

App packages are a separate step once core is up: `task packages:deploy`
installs all of them, or `task package:deploy PKG=kiali RELEASE=kiali NS=kiali`
installs one. See [Dev workflow](dev-workflow.md) for profiles, redeploys and
the rest of the Taskfile, and [Architecture](architecture.md) for how the
pieces fit together.

## Where to next

- [Deploy in your environment](deploy.md): install core on a cluster you already run
- [Core packages](packages.md#core-packages): what the core stack installs
- [App packages](packages.md#app-packages): packages deployed on top of core
- [bigbang-operator docs](https://rjferguson21.github.io/bigbang-operator/): the `Package` CR, Istio, network policies and routes
- [Architecture](architecture.md): how the operator, core chart and packages fit together

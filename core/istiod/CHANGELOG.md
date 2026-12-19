# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

## [1.32.1-bb.1] (2026-12-18)

### Fixed

- Allow istio-cni-node egress to the Kubernetes API; the namespace default deny blocked it, which hung the istio-cni repair controller on startup

## [1.32.1-bb.0] (2026-12-18)

### Changed

- Update istiod subchart from 1.30.4 to 1.32.1
- Update pilot image from `registry1.dso.mil/ironbank/opensource/istio/pilot:1.30.4` to `registry1.dso.mil/ironbank/opensource/istio/pilot:1.32.1`
- Update proxyv2 image from `registry1.dso.mil/ironbank/opensource/istio/proxyv2:1.30.4` to `registry1.dso.mil/ironbank/opensource/istio/proxyv2:1.32.1`

## [1.30.4-bb.2] (2026-10-16)

### Changed

- Reference the operator's shared `control-plane-subnets` ingress definition for the webhook ports (`:443,15017`) instead of inlining `0.0.0.0/0`.

## [1.30.4-bb.1] (2026-09-27)

### Added

- Initial chart based on repo1 istiod 1.30.4-bb.1, with a bigbang.dev/v1alpha1 Package CR replacing the bb-common dependency for Istio and NetworkPolicy configuration

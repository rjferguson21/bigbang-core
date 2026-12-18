{{/*
Effective enablement of a package. On when ALL hold:
  - the package's own `enabled` is true;
  - it isn't gated out of a disabled `group` (group enabled defaults true);
  - if ambient-only (`requiresAmbient`, e.g. istio-cni/ztunnel), ambient is on;
  - if `requiresEgressGateway` (istio-egress-gateway), istio.egressGateway is on.
Args: dict "pkg" <package values> "istio" <istio values> "groups" <groups map>
Returns "true" when the package should be rendered, "" otherwise.
*/}}
{{- define "core.pkgEnabled" -}}
{{- $pkg := .pkg -}}
{{- $groups := .groups | default dict -}}
{{- $istio := .istio | default dict -}}
{{- $groupOn := true -}}
{{- with $pkg.group -}}{{- $groupOn = ne (dig . "enabled" true $groups) false -}}{{- end -}}
{{- $ambientOn := or (not $pkg.requiresAmbient) (dig "ambient" "enabled" false $istio) -}}
{{- $egressOn := or (not $pkg.requiresEgressGateway) (dig "egressGateway" "enabled" false $istio) -}}
{{- if and $pkg.enabled $groupOn $ambientOn $egressOn -}}true{{- end -}}
{{- end -}}

{{/*
The operator's global egress waypoint (`<namespace>/<name>`), derived from the
istio-egress-gateway package so the binding and the waypoint can't drift.
Empty unless that package is deployed. Args: merged values.
*/}}
{{- define "core.egressWaypoint" -}}
{{- $pkg := get .packages "istio-egress-gateway" | default dict -}}
{{- if eq (include "core.pkgEnabled" (dict "pkg" $pkg "istio" .istio "groups" .groups)) "true" -}}
{{- printf "%s/%s" $pkg.namespace (dig "waypoint" "name" "egress-waypoint" ($pkg.values | default dict)) -}}
{{- end -}}
{{- end -}}

{{/*
Effective chart values with profile support. When .Values.profile is set,
core/profiles/<name>.yaml is read via .Files.Get and merged OVER .Values — so
the profile wins over both the chart defaults and the user's values on the keys
it sets. Keys the profile doesn't mention stay as-is (deep merge), so they
remain user-customizable. Returns YAML; consumers do
`fromYaml (include "core.merged" .)`.
*/}}
{{- define "core.merged" -}}
{{- $values := deepCopy .Values -}}
{{- $name := .Values.profile -}}
{{- if $name -}}
{{- $file := .Files.Get (printf "profiles/%s.yaml" $name) -}}
{{- if not $file -}}{{- fail (printf "core: unknown profile %q (expected core/profiles/%s.yaml)" $name $name) -}}{{- end -}}
{{- $values = mergeOverwrite $values (fromYaml $file) -}}
{{- end -}}
{{- toYaml $values -}}
{{- end -}}

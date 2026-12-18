#!/usr/bin/env python3
"""Finish an updatecli branch the way package changes are made by hand.

For every chart whose Chart.yaml or values.yaml updatecli changed: bump the
chart version (`<upstream>-bb.0` when the upstream subchart or appVersion moved,
otherwise `-bb.N+1`), re-vendor subcharts, refresh the Gateway API CRDs, add a
CHANGELOG entry, and rebuild zarf/zarf.yaml's image list. An operator bump
in core/values.yaml bumps the core chart's patch version. READMEs are
regenerated separately (`task readme`).

Everything is derived from the base branch, so re-running on a finalized
branch changes nothing.

Usage: finalize_update.py [BASE]   (default: origin/main)
"""

import datetime
import pathlib
import re
import subprocess
import sys
import urllib.request

import yaml

BASE = sys.argv[1] if len(sys.argv) > 1 else "origin/main"
CHART_FILE = re.compile(r"^((?:core|packages)/[^/]+/chart)/(?:Chart|values)\.yaml$")
GATEWAY_API_CRDS = "https://github.com/kubernetes-sigs/gateway-api/releases/download/v{}/standard-install.yaml"


def git(*args):
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


def at_base(path):
    try:
        return git("show", f"{BASE}:{path}")
    except subprocess.CalledProcessError:
        return None


def deps(chart):
    return {d.get("alias") or d["name"]: d for d in chart.get("dependencies") or []}


def images(chart):
    raw = (chart.get("annotations") or {}).get("helm.sh/images")
    return {i["name"]: i["image"] for i in yaml.safe_load(raw) or []} if raw else {}


def add_changelog(path, version, lines):
    if not path.exists():
        return
    text = path.read_text()
    if re.search(rf"^## \[{re.escape(version)}\]", text, re.M):
        return
    entry = f"## [{version}] ({datetime.date.today().isoformat()})\n\n### Changed\n\n"
    entry += "".join(f"- {line}\n" for line in lines) + "\n"
    i = text.find("\n## [")
    text = text + "\n" + entry if i < 0 else text[: i + 1] + entry + text[i + 1 :]
    path.write_text(text)


def set_version(path, version):
    text = path.read_text()
    path.write_text(re.sub(r"(?m)^version: .*$", f"version: {version}", text, count=1))


def finalize_chart(chart_dir):
    chart_path = chart_dir / "Chart.yaml"
    base_text = at_base(str(chart_path))
    if base_text is None:
        return False
    base, head = yaml.safe_load(base_text), yaml.safe_load(chart_path.read_text())

    changes, upstream = [], None
    m = re.fullmatch(r"(.+)-bb\.(\d+)", str(base["version"]))
    if not m:
        print(f"skip {chart_dir}: version {base['version']} isn't <upstream>-bb.N", file=sys.stderr)
        return False
    prefix, n = m.group(1), int(m.group(2))

    base_deps, head_deps = deps(base), deps(head)
    moved_deps = [k for k in head_deps if k in base_deps and base_deps[k]["version"] != head_deps[k]["version"]]
    for k in moved_deps:
        old, new = base_deps[k]["version"], head_deps[k]["version"]
        changes.append(f"Update {head_deps[k]['name']} subchart from {old} to {new}")
        if old == prefix:
            upstream = new
    if str(base.get("appVersion")) != str(head.get("appVersion")):
        changes.append(f"Update appVersion from {base.get('appVersion')} to {head.get('appVersion')}")
        if str(base.get("appVersion")) == prefix:
            upstream = str(head["appVersion"])
    base_images, head_images = images(base), images(head)
    for name, ref in head_images.items():
        old = base_images.get(name)
        if old and old != ref:
            changes.append(f"Update {name} image from `{old}` to `{ref}`")
    values = str(chart_dir / "values.yaml")
    if not changes and at_base(values) != pathlib.Path(values).read_text():
        changes.append("Update image tags in values.yaml")
    if not changes:
        return False

    version = f"{upstream}-bb.0" if upstream else f"{prefix}-bb.{n + 1}"
    set_version(chart_path, version)
    if moved_deps:
        for k in moved_deps:
            for old in (chart_dir / "charts").glob(f"{head_deps[k]['name']}-*.tgz"):
                old.unlink()
        subprocess.run(["helm", "dependency", "update", str(chart_dir)], check=True)
        if at_base(str(chart_dir / "Chart.lock")) is None:
            (chart_dir / "Chart.lock").unlink(missing_ok=True)
    if chart_dir == pathlib.Path("core/gateway-api/chart") and upstream:
        with urllib.request.urlopen(GATEWAY_API_CRDS.format(upstream)) as r:
            (chart_dir / "files" / "standard-install.yaml").write_bytes(r.read())
    add_changelog(chart_dir.parent / "CHANGELOG.md", version, changes)
    print(f"{chart_dir}: {base['version']} -> {version}")
    return True


def zarf_images(text, images):
    """Rebuild zarf.yaml's registry1 image entries as `images`, sorted. The list
    is the union of the core charts' helm.sh/images annotations, so swapping
    one tag in place would drop images other charts still use. Comments and
    other entries (the operator) stay where they are."""
    lines = text.splitlines(keepends=True)
    start = next(i for i, line in enumerate(lines) if line.rstrip() == "    images:") + 1
    end = start
    while end < len(lines) and re.match(r"      (- |#)", lines[end]):
        end += 1
    kept = [line for line in lines[start:end] if not line.startswith("      - registry1.dso.mil/")]
    entries = [f"      - {image}\n" for image in sorted(images)]
    return "".join(lines[:start] + kept + entries + lines[end:])


def core_images():
    out = set()
    for chart in sorted(pathlib.Path("core").glob("*/chart/Chart.yaml")):
        out.update(i for i in images(yaml.safe_load(chart.read_text())).values() if i.startswith("registry1.dso.mil/"))
    return out


def operator_tag(text):
    m = re.search(r"url: oci://ghcr\.io/rjferguson21/charts/bigbang-operator\n\s+tag: (\S+)", text or "")
    return m.group(1) if m else None


def finalize_core():
    old, new = operator_tag(at_base("core/values.yaml")), operator_tag(pathlib.Path("core/values.yaml").read_text())
    if old == new:
        return False
    major, minor, patch = yaml.safe_load(at_base("core/Chart.yaml"))["version"].split(".")
    version = f"{major}.{minor}.{int(patch) + 1}"
    set_version(pathlib.Path("core/Chart.yaml"), version)
    add_changelog(pathlib.Path("core/CHANGELOG.md"), version, [f"Bump bigbang-operator from {old} to {new}"])
    print(f"core: bigbang-operator {old} -> {new}, chart {version}")
    return True


def main():
    changed = git("diff", "--name-only", f"{BASE}...HEAD").split()
    chart_dirs = sorted({m.group(1) for f in changed if (m := CHART_FILE.match(f))})
    touched = [finalize_chart(pathlib.Path(d)) for d in chart_dirs]
    touched.append(finalize_core())
    if any(d.startswith("core/") for d in chart_dirs):
        path = pathlib.Path("zarf/zarf.yaml")
        path.write_text(zarf_images(path.read_text(), core_images()))
    if any(touched):
        print("charts changed; regenerate READMEs with `task readme`")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Print a starting updatecli values file for a package: scaffold.py <package dir>...

Every Iron Bank image in the chart (helm.sh/images and values.yaml) becomes an
image tracking the newest tag of the same shape within its major version, with
the values.yaml keys and files that hold its tag. Mark the ones that must match
an upstream chart release with `from:` by hand (see docs/updatecli.md).
"""
import re
import sys
from pathlib import Path

import yaml

REGISTRY = "registry1.dso.mil/"
REF = re.compile(r"registry1\.dso\.mil/[\w./-]+:[\w.-]+")


def _walk(node, path, fn):
    if isinstance(node, dict):
        fn(node, path)
        for k, v in node.items():
            _walk(v, path + [k], fn)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            _walk(v, path + [i], fn)


def _keypath(path):
    return "$" + "".join(f"[{p}]" if isinstance(p, int) else f".{p}" for p in path)


def tag_keys(values):
    """{image: [tag key paths]} for mappings with a registry1 repository and a tag."""
    found = {}

    def visit(node, path):
        repo = node.get("repository")
        if not isinstance(repo, str) or "tag" not in node:
            return
        registry = node.get("registry") or node.get("defaultRegistry") or ""
        full = f"{registry}/{repo}" if registry and not repo.startswith(registry) else repo
        if full.startswith(REGISTRY) or registry.startswith("registry1.dso.mil"):
            image = full if full.startswith(REGISTRY) else REGISTRY + full
            found.setdefault(image, []).append(_keypath(path + ["tag"]))

    _walk(values, [], visit)
    return found


def discover(pkg):
    """{image: {"tag": tag, "keys": {file: [keys]}, "refs": [files]}} for a package."""
    chart_dir = Path(pkg) / "chart"
    chart_file, values_file = chart_dir / "Chart.yaml", chart_dir / "values.yaml"
    images = {}
    for f in (chart_file, values_file):
        for ref in REF.findall(f.read_text()):
            image, tag = ref.rsplit(":", 1)
            entry = images.setdefault(image, {"tag": tag, "keys": {}, "refs": []})
            if str(f) not in entry["refs"]:
                entry["refs"].append(str(f))
    values = yaml.safe_load(values_file.read_text())
    for image, keys in tag_keys(values).items():
        entry = images.setdefault(image, {"tag": None, "keys": {}, "refs": []})
        entry["keys"][str(values_file)] = keys
    for image, entry in images.items():
        if entry["tag"] is None:
            node = values
            for part in re.findall(r"\.([^.\[]+)|\[(\d+)\]", entry["keys"][str(values_file)][0]):
                node = node[part[0]] if part[0] else node[int(part[1])]
            entry["tag"] = str(node)
    return images


def shape(tag):
    """Regex for tags shaped like `tag` (v1.37 stays two-part, -ubi keeps its suffix)."""
    return "^" + re.sub(r"\d+", lambda _: r"\d+", re.escape(tag)) + "$"


def major(tag):
    m = re.search(r"\d+", tag)
    return f"^{m.group(0)}" if m else "*"


def scaffold(pkg):
    chart_dir = Path(pkg) / "chart"
    chart = yaml.safe_load((chart_dir / "Chart.yaml").read_text())
    out = {"name": Path(pkg).name, "charts": {}, "images": {}}
    for i, dep in enumerate(chart.get("dependencies") or []):
        if str(dep.get("repository", "")).startswith(("http", "oci")):
            out["charts"][dep["name"]] = {
                "repo": dep["repository"],
                "name": dep["name"],
                "versions": major(str(dep["version"])),
                "targets": [{"file": str(chart_dir / "Chart.yaml"), "dependency": i}],
            }
    for image, entry in sorted(discover(pkg).items()):
        image_id = image.rsplit("/", 1)[-1]
        while image_id in out["images"]:
            image_id += "-2"
        out["images"][image_id] = {
            "image": image,
            "track": major(entry["tag"]),
            "tagfilter": shape(entry["tag"]),
            "keys": entry["keys"],
            "refs": entry["refs"],
        }
    return out


if __name__ == "__main__":
    for pkg in sys.argv[1:]:
        print(yaml.safe_dump(scaffold(pkg), sort_keys=False, width=200), end="---\n")

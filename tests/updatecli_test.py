"""updatecli coverage checks: python3 -m unittest discover -s tests -p '*_test.py'.

updatecli only updates what its values files declare, so these fail when a
chart gains an Iron Bank image, a tag location or a subchart nobody declared.
"""
from pathlib import Path
import importlib.util
import re
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]
# Package directories updatecli is responsible for.
COVERED = ["core"]

spec = importlib.util.spec_from_file_location("scaffold", ROOT / "updatecli" / "scaffold.py")
scaffold = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scaffold)


def declared():
    images, charts = {}, set()
    for values in sorted((ROOT / "updatecli" / "values").glob("*.yaml")):
        spec = yaml.safe_load(values.read_text())
        for image in spec.get("images", {}).values():
            entry = images.setdefault(image["image"], {"keys": set(), "refs": set()})
            entry["keys"] |= {(f, k) for f, keys in image.get("keys", {}).items() for k in keys}
            entry["refs"] |= set(image.get("refs", []))
        for chart in spec.get("charts", {}).values():
            charts |= {(t["file"], t["dependency"]) for t in chart["targets"]}
    return images, charts


def packages():
    for top in COVERED:
        for chart in sorted((ROOT / top).glob("*/chart/Chart.yaml")):
            yield chart.parent.parent.relative_to(ROOT)


class UpdatecliCoverageTest(unittest.TestCase):
    def setUp(self):
        self.images, self.charts = declared()

    def test_every_image_location_is_declared(self):
        for pkg in packages():
            for image, entry in scaffold.discover(ROOT / pkg).items():
                with self.subTest(package=str(pkg), image=image):
                    self.assertTrue(image in self.images, f"{image} isn't in any updatecli/values file (updatecli/scaffold.py helps)")
                    mine = self.images[image]
                    for f, keys in entry["keys"].items():
                        for k in keys:
                            self.assertTrue((str(Path(f).relative_to(ROOT)), k) in mine["keys"], f"{image}: undeclared key {k} in {f}")
                    for f in entry["refs"]:
                        self.assertTrue(str(Path(f).relative_to(ROOT)) in mine["refs"], f"{image}: undeclared reference in {f}")

    def test_every_subchart_is_declared(self):
        for pkg in packages():
            chart_file = pkg / "chart" / "Chart.yaml"
            for i, dep in enumerate(yaml.safe_load((ROOT / chart_file).read_text()).get("dependencies") or []):
                if str(dep.get("repository", "")).startswith(("http", "oci")):
                    with self.subTest(chart=str(chart_file), dependency=dep["name"]):
                        self.assertTrue((str(chart_file), i) in self.charts, f"{chart_file}: subchart {dep['name']} isn't in any updatecli/values file")

    def test_declared_locations_exist(self):
        for image, entry in self.images.items():
            for f, key in entry["keys"]:
                with self.subTest(file=f, key=key):
                    node = yaml.safe_load((ROOT / f).read_text())
                    for name, index in re.findall(r"\.([^.\[]+)|\[(\d+)\]", key):
                        node = node[name] if name else node[int(index)]
            for f in entry["refs"]:
                with self.subTest(file=f, image=image):
                    self.assertIn(image + ":", (ROOT / f).read_text())


if __name__ == "__main__":
    unittest.main()

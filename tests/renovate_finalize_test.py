"""scripts/renovate_finalize.py checks: python3 -m unittest discover -s tests -p '*_test.py'."""
from pathlib import Path
import importlib.util
import unittest

spec = importlib.util.spec_from_file_location(
    "renovate_finalize", Path(__file__).resolve().parents[1] / "scripts" / "renovate_finalize.py"
)
finalize = importlib.util.module_from_spec(spec)
spec.loader.exec_module(finalize)

ZARF = """\
components:
  - name: bigbang-core
    images:
      # operator chart
      - ghcr.io/rjferguson21/bigbang-operator:0.8.0
      - registry1.dso.mil/ironbank/opensource/grafana/loki:3.7.1
      - registry1.dso.mil/ironbank/opensource/kubernetes/kubectl:v1.34
      - registry1.dso.mil/ironbank/opensource/kubernetes/kubectl:v1.34.6
  - name: next
"""


class ZarfImagesTest(unittest.TestCase):
    def test_rebuilds_registry1_entries_only(self):
        images = {
            "registry1.dso.mil/ironbank/opensource/grafana/loki:3.7.11",
            "registry1.dso.mil/ironbank/opensource/kubernetes/kubectl:v1.34.6",
        }
        out = finalize.zarf_images(ZARF, images)
        self.assertEqual(out, """\
components:
  - name: bigbang-core
    images:
      # operator chart
      - ghcr.io/rjferguson21/bigbang-operator:0.8.0
      - registry1.dso.mil/ironbank/opensource/grafana/loki:3.7.11
      - registry1.dso.mil/ironbank/opensource/kubernetes/kubectl:v1.34.6
  - name: next
""")
        self.assertEqual(out, finalize.zarf_images(out, images))


if __name__ == "__main__":
    unittest.main()

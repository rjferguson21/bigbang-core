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
      - registry1.dso.mil/ironbank/opensource/grafana/loki:3.7.1
      - registry1.dso.mil/ironbank/opensource/kubernetes/kubectl:v1.34
      - registry1.dso.mil/ironbank/opensource/kubernetes/kubectl:v1.34.6
"""


class ReplaceImagesTest(unittest.TestCase):
    def test_tag_that_extends_the_old_one(self):
        pairs = [("registry1.dso.mil/ironbank/opensource/grafana/loki:3.7.1",
                  "registry1.dso.mil/ironbank/opensource/grafana/loki:3.7.11")]
        once = finalize.replace_images(ZARF, pairs)
        self.assertIn("loki:3.7.11\n", once)
        self.assertEqual(once, finalize.replace_images(once, pairs))

    def test_only_whole_references(self):
        pairs = [("registry1.dso.mil/ironbank/opensource/kubernetes/kubectl:v1.34",
                  "registry1.dso.mil/ironbank/opensource/kubernetes/kubectl:v1.37")]
        out = finalize.replace_images(ZARF, pairs)
        self.assertIn("kubectl:v1.37\n", out)
        self.assertIn("kubectl:v1.34.6\n", out)


if __name__ == "__main__":
    unittest.main()

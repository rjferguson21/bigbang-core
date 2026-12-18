"""updatecli/renovate split checks: python3 -m unittest discover -s tests -p '*_test.py'."""
from pathlib import Path
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]


class UpdatecliTest(unittest.TestCase):
    def test_renovate_leaves_updatecli_dependencies_alone(self):
        renovate = (ROOT / "renovate.json5").read_text()
        for values in sorted((ROOT / "updatecli" / "values").glob("*.yaml")):
            spec = yaml.safe_load(values.read_text())
            for name in [spec["chart"]["name"], *(i["image"] for i in spec["images"].values())]:
                with self.subTest(values=values.name, dependency=name):
                    self.assertIn(f"'{name}'", renovate, "disable it in renovate.json5 so the two tools don't compete")


if __name__ == "__main__":
    unittest.main()

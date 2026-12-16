import csv
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def table(name):
    with (ROOT / "data" / name).open(newline="", encoding="utf-8") as handle:
        return [{key: float(value) for key, value in row.items()}
                for row in csv.DictReader(handle)]


class PortfolioTests(unittest.TestCase):
    def test_delay_conditions(self):
        rows = table("e02_delay.csv")
        self.assertEqual([r["delay_ms"] for r in rows], [0, 10, 20, 50, 100])
        for row in rows:
            self.assertEqual(row["input_only_rmse_m"], row["output_only_rmse_m"])
            self.assertGreaterEqual(row["both_paths_rmse_m"], 0)

    def test_quantization_values_are_positive(self):
        rows = table("e05_quantization.csv")
        self.assertEqual([r["resolution_bits"] for r in rows], [8, 12, 16])
        for row in rows:
            self.assertTrue(all(v > 0 for v in row.values()))

    def test_occupancies_are_percentages(self):
        windows = table("e09_windows.csv")
        self.assertEqual([r["window_ms"] for r in windows], [10, 50, 100, 200])
        candidates = table("e10_candidates.csv")
        self.assertEqual({(r["window_ms"], r["threshold_mps"]) for r in candidates},
                         {(100, 0.25), (100, 0.75), (200, 0.25), (200, 0.75)})
        for row in windows + candidates:
            self.assertTrue(all(0 <= value <= 100 for key, value in row.items()
                                if key.endswith("_pct")))

    def test_assets_exist_and_are_well_formed(self):
        for name in ("architecture", "e02_delay", "e05_quantization", "e09_windows"):
            self.assertTrue((ROOT / "figures" / f"{name}.png").read_bytes()
                            .startswith(b"\x89PNG\r\n\x1a\n"))
            self.assertTrue(ET.parse(ROOT / "figures" / f"{name}.svg")
                            .getroot().tag.endswith("svg"))
        self.assertTrue((ROOT / "VAHB_Portfolio_Summary.pdf").read_bytes()
                        .startswith(b"%PDF-"))


if __name__ == "__main__":
    unittest.main()

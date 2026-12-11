import importlib.util
import unittest
from pathlib import Path
from datetime import date

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "analizar.py"
SPEC = importlib.util.spec_from_file_location("sharbis_analytics", SCRIPT)
ANALYTICS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ANALYTICS)

class AnalyticsTests(unittest.TestCase):
    def test_parse_rss_date(self):
        self.assertEqual(ANALYTICS.parse_date({"published":"Tue, 10 Nov 2026 08:00:00 GMT"}), date(2026, 11, 10))
    def test_parse_iso_date(self):
        self.assertEqual(ANALYTICS.parse_date({"detected_at":"2026-12-11T12:00:00+00:00"}), date(2026, 12, 11))
    def test_missing_date_is_unknown(self):
        self.assertIsNone(ANALYTICS.parse_date({}))
    def test_analytics_limits_are_explicit(self):
        result = ANALYTICS.build(date(2026, 12, 11))
        self.assertEqual(len(result["signals_by_month"]), 12)
        self.assertEqual(len(result["signals_last_30_days"]), 30)
        self.assertIn("limitations", result)
        self.assertIn("rss_channels", result["inventory"])

if __name__ == "__main__":
    unittest.main()

import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "geointeligencia.py"
SPEC = importlib.util.spec_from_file_location("sharbis_geointeligencia", SCRIPT)
GEO = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(GEO)


class GeoIntelligenceTests(unittest.TestCase):
    def test_distance_zero(self):
        self.assertAlmostEqual(GEO.distance_km(-38.6, -68.3, -38.6, -68.3), 0, places=5)

    def test_weather_filters_neuquen_and_radius(self):
        rows = [
            {"name": "Cercana", "province": "Neuquén", "lat": "-38.7", "lon": "-68.4", "weather": {"temp": 25}},
            {"name": "Lejana", "province": "Neuquén", "lat": "-40.0", "lon": "-70.0"},
            {"name": "Otra provincia", "province": "Río Negro", "lat": "-38.7", "lon": "-68.4"}
        ]
        result = GEO.parse_weather(rows)
        self.assertEqual([x["name"] for x in result], ["Cercana"])
        self.assertEqual(result[0]["weather"]["temp"], 25)

    def test_aic_parser_reads_published_values_and_date(self):
        page = "<html><body>Altura Río/Lago 1.92 m Caudal Medio Diario 446 m3/s (última actualización: 11/12/2026)</body></html>"
        result = GEO.parse_aic(page)
        self.assertEqual(result["level_m"], 1.92)
        self.assertEqual(result["mean_daily_flow_m3s"], 446)
        self.assertEqual(result["source_updated"], "11/12/2026")

    def test_aic_parser_does_not_invent_missing_values(self):
        result = GEO.parse_aic("<html><body>Datos en mantenimiento</body></html>")
        self.assertIsNone(result["level_m"])
        self.assertIsNone(result["mean_daily_flow_m3s"])


if __name__ == "__main__":
    unittest.main()

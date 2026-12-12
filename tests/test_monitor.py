import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "monitor.py"
SPEC = importlib.util.spec_from_file_location("sharbis_monitor", SCRIPT)
MONITOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MONITOR)

class MonitorTests(unittest.TestCase):
    def test_normalize_url_removes_tracking(self):
        self.assertEqual(
            MONITOR.normalize_url("https://Example.com/story/?utm_source=x#section"),
            "https://example.com/story"
        )

    def test_gastronomy_does_not_trigger_gas_network_tag(self):
        tags = MONITOR.classify("Sunset Malma con vinos, gastronomía y música entre viñedos")
        self.assertIn("turismo_cultura", tags)
        self.assertNotIn("servicios_movilidad", tags)
        self.assertIn("servicios_movilidad", MONITOR.classify("Anuncian red de gas para nuevos lotes"))

    def test_classify_detects_multiple_topics(self):
        tags = MONITOR.classify("Productores locales y sala de elaboración de alimentos")
        self.assertIn("produccion_rural", tags)

    def test_classify_detects_education_and_infrastructure(self):
        tags = MONITOR.classify("Avance de obra del edificio EPET 26")
        self.assertIn("educacion_empleo", tags)
        self.assertIn("vivienda_territorio", tags)

    def test_classify_detects_robotics(self):
        tags = MONITOR.classify("Aula de Robótica y tecnología educativa")
        self.assertIn("educacion_empleo", tags)

    def test_classify_ignores_accents(self):
        tags = MONITOR.classify("Inauguración de la sala de elaboración de alimentos")
        self.assertIn("produccion_rural", tags)


    def test_feed_urls_are_ascii_encoded(self):
        import json
        feeds_path = Path(__file__).resolve().parents[1] / "data" / "fuentes.json"
        feeds = json.loads(feeds_path.read_text(encoding="utf-8"))["feeds"]
        self.assertGreaterEqual(len(feeds), 20)
        self.assertEqual(len({feed["id"] for feed in feeds}), len(feeds))
        for feed in feeds:
            feed["url"].encode("ascii")

    def test_police_and_accident_content_is_excluded(self):
        self.assertTrue(MONITOR.is_excluded_content("Allanamiento por venta de drogas y detenidos"))
        self.assertTrue(MONITOR.is_excluded_content("Choque fatal en Ruta 7"))
        self.assertFalse(MONITOR.is_excluded_content("Inauguran sala comunitaria de alimentos"))

    def test_local_business_services_are_classified(self):
        self.assertIn("economia_microempresas", MONITOR.classify("Lavadero textil local recibe pedidos y entrega de indumentaria"))

    def test_climate_is_classified_without_river_false_positive(self):
        self.assertIn("ambiente_riesgos", MONITOR.classify("Alerta por viento y heladas en la región"))
        self.assertNotIn("turismo_cultura", MONITOR.classify("Operativo en Río Negro por una banda delictiva"))

    def test_emergency_terms_bypass_editorial_exclusion(self):
        text = "Incendio rural y evacuación preventiva en San Patricio del Chañar"
        self.assertTrue(MONITOR.is_emergency_content(text))
        self.assertIn("emergencias", MONITOR.classify(text))

    def test_emergency_signal_categories(self):
        self.assertIn("incendios", MONITOR.classify_emergency("Bomberos controlan incendio rural"))
        self.assertIn("inundaciones", MONITOR.classify_emergency("Crecida e inundación"))
        self.assertIn("servicios_criticos", MONITOR.classify_emergency("Corte de energía y agua"))
        self.assertIn("incidentes_viales", MONITOR.classify_emergency("Accidente en ruta con corte de tránsito"))
        self.assertIn("riesgo_geologico", MONITOR.classify_emergency("Sismo registrado en la región"))

    def test_unknown_local_event_is_not_discarded(self):
        import importlib.util
        import sys
        scripts_dir = str(Path(__file__).resolve().parents[1] / "scripts")
        if scripts_dir not in sys.path:
            sys.path.insert(0, scripts_dir)
        spec = importlib.util.spec_from_file_location("sharbis_emergencias", Path(scripts_dir) / "emergencias.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        result = module.build([{"id":"x","title":"Novedad inesperada en San Patricio del Chañar","locality_match":"confirmada_en_texto"}])
        self.assertEqual(result["count"], 1)
        self.assertIn("evento_no_clasificado", result["items"][0]["event_types"])
        opportunity = module.classify_opportunity("Abren convocatoria de financiamiento para emprendedores locales")
        self.assertIn("financiamiento", opportunity)
        self.assertIn("desarrollo_productivo", opportunity)

    def test_locality_match_requires_full_local_name(self):
        self.assertEqual(MONITOR.locality_match("San Patricio del Chañar"), "confirmada_en_texto")
        self.assertEqual(MONITOR.locality_match("Bodega El Chañar"), "posible_referencia")
        self.assertEqual(MONITOR.locality_match("Río Negro"), "sin_mencion_local_clara")

    def test_old_pubdate_is_filtered(self):
        reference = MONITOR.datetime(2026, 12, 11, tzinfo=MONITOR.timezone.utc)
        self.assertFalse(MONITOR.is_recent_pubdate("Tue, 10 Nov 2020 08:00:00 GMT", reference))
        self.assertTrue(MONITOR.is_recent_pubdate("Tue, 10 Nov 2026 08:00:00 GMT", reference))

    def test_report_does_not_call_no_news_when_all_sources_fail(self):
        report = MONITOR.build_report(
            {"localidad_prioritaria": "San Patricio del Chañar"},
            [{"feed_id": "demo", "name": "Demo", "status": "error", "items": 0, "elapsed_seconds": 0.1, "error": "timeout"}],
            [], [], [], 0, [{"feed_id": "demo", "name": "Demo", "status": "error", "items": 0, "elapsed_seconds": 0.1, "error": "timeout"}],
            "2026-12-11T00:00:00+00:00",
            {"opportunities": []},
            {"projects": []}
        )
        self.assertIn("Vigilancia incompleta", report)
        self.assertNotIn("Sin novedades nuevas en las fuentes disponibles", report)
        self.assertIn("Evaluación automática preliminar de oportunidades", report)

if __name__ == "__main__":
    unittest.main()

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import agent_context


class AgentContextTests(unittest.TestCase):
    def test_parse_date_accepts_iso_and_rfc822(self):
        self.assertIsNotNone(agent_context.parse_date("2026-12-26T12:00:00Z"))
        self.assertIsNotNone(agent_context.parse_date("Sat, 26 Dec 2026 12:00:00 GMT"))
        self.assertIsNone(agent_context.parse_date("not-a-date"))

    def test_age_minutes_does_not_invent_missing_timestamp(self):
        from datetime import datetime, timezone
        now = datetime(2026, 12, 26, 12, 0, tzinfo=timezone.utc)
        self.assertIsNone(agent_context.age_minutes(None, now))
        self.assertEqual(agent_context.age_minutes("2026-12-26T11:00:00Z", now), 60.0)

    def test_builds_evidence_labelled_context_from_local_files(self):
        fixture = {
            "geointeligencia.json": {
                "locality": {"name": "San Patricio del Chañar", "lat": -38.6, "lon": -68.3},
                "hourly_rule": {"max_age_minutes": 75},
                "weather": {"status": "unavailable", "items": [], "source_url": "https://ws.smn.gob.ar/map_items/weather"},
                "hydrology": {"status": "complementary_not_hourly"},
                "satellite": {"status": "excluded_from_hourly"}
            },
            "observaciones.json": {"updated_at": "2026-12-26T11:00:00Z", "items": []},
            "observaciones-por-verificar.json": {"updated_at": "2026-12-26T11:00:00Z", "items": []},
            "eventos-emergentes.json": {"generated_at": "2026-12-26T11:00:00Z", "items": [], "notice": "No es alerta oficial."},
            "fuentes.json": {"feeds": [{"id": "rss"}], "fuentes_documentales": [{"id": "municipio", "nombre": "Municipio", "url": "https://example.org"}]},
            "fuentes-especializadas.json": {"sources": [{"id": "smn", "name": "SMN", "url": "https://example.org/smn", "use": "Alertas oficiales"}]},
            "territorio-fuentes.json": {"updated_at": "2026-12-26", "scope_rule": "Cobertura demostrable", "records": [{"id": "SPC-1", "category": "AGUA", "variable": "Nivel", "source": "AIC", "url": "https://example.org/aic", "coverage": "Estación", "status": "Diario", "caveat": "No es horario."}]},
            "instituciones.json": {"as_of": "2021", "status": "historical_seed_pending_verification", "records": [{"id": "INS-1", "name": "Hospital", "sector": "salud", "status": "verify_current"}]},
            "zonas.json": {"updated_at": "2026-12-26", "scope_note": "Referencias, no límites", "zones": []},
            "proyectos.json": {"projects": []},
            "oportunidades.json": {"opportunities": []},
            "indicadores.json": {"updated_at": "2026-12-26", "indicators": []},
            "territorio.json": {"territory": "San Patricio del Chañar", "facts": [{"id": "TERR-1", "topic": "historia", "claim": "Hecho local documentado", "source_id": "fuente_1", "source_date": "2026", "evidence_type": "official", "confidence": "high", "validity": "documentary", "limits": "Verificar original"}], "research_gaps": ["Falta verificar archivo local"]},
            "efemerides.json": {"territory": "San Patricio del Chañar", "method": "Solo fechas documentadas", "items": [{"id": "EF-1", "date": "1973-05-21", "title": "Fundación", "source_url": "https://example.org"}], "sources_note": "Citar fuente"}
        }
        with tempfile.TemporaryDirectory() as temp:
            data_dir = Path(temp) / "data"
            data_dir.mkdir()
            for name, value in fixture.items():
                (data_dir / name).write_text(json.dumps(value), encoding="utf-8")
            output = Path(temp) / "agent-context.json"
            with patch.object(agent_context, "DATA", data_dir), patch.object(agent_context, "OUT", output):
                agent_context.main()
            result = json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(result["territory"]["primary"], "San Patricio del Chañar, Neuquén, Argentina")
        self.assertEqual(result["freshness_and_quality"]["feed_channels_configured"], 1)
        self.assertEqual(result["source_catalogue"][0]["name"], "SMN")
        self.assertEqual(result["operational_weather"]["status"], "unavailable")
        self.assertEqual(result["local_news_discovery"]["status"], "discovery_only_not_verified")
        self.assertEqual(result["local_knowledge"]["facts"][0]["id"], "TERR-1")
        self.assertEqual(result["local_efemerides"]["items"][0]["date"], "1973-05-21")


if __name__ == "__main__":
    unittest.main()

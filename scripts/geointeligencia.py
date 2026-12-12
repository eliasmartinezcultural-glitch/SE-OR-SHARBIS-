#!/usr/bin/env python3
"""Sincroniza observaciones meteorológicas e hidrológicas públicas para el mapa SHARBIS.

Los datos son referencias de estaciones, no mediciones de cada barrio ni alertas oficiales.
"""
from __future__ import annotations

import html
import json
import math
import re
import time
import urllib.request
from urllib.error import HTTPError, URLError
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "geointeligencia.json"
CITY = {"name": "San Patricio del Chañar", "lat": -38.625782, "lon": -68.298646,
        "coordinate_source": "Gobiernos Locales · Obras Públicas de la Nación"}
AIC = {"name": "Compensador El Chañar", "lat": -38.599587, "lon": -68.389558,
       "url": "https://www.aic.gob.ar/sitio/estaciones-detalle?a=37&z=1840266588"}
SMN_URL = "https://ws.smn.gob.ar/map_items/weather"
SMN_FORECAST_URL = "https://ws.smn.gob.ar/map_items/forecast/1"
AIC_URL = AIC["url"]
USER_AGENT = "SHARBIS-Territorial-Intelligence/1.0 (public data research)"


class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        if data and data.strip():
            self.parts.append(data.strip())


def page_text(source: str) -> str:
    parser = TextExtractor()
    parser.feed(source)
    return " ".join(parser.parts)


def fetch(url: str, timeout: int = 18) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json,text/html,*/*"})
    last_error = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return response.read()
        except HTTPError as exc:
            last_error = exc
            if exc.code not in {429, 500, 502, 503, 504} or attempt == 2:
                raise
        except (URLError, TimeoutError) as exc:
            last_error = exc
            if attempt == 2:
                raise
        time.sleep(2 * (attempt + 1))
    raise RuntimeError(str(last_error))


def fetch_json(url: str):
    return json.loads(fetch(url).decode("utf-8-sig"))


def distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    radius = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * radius * math.asin(min(1.0, math.sqrt(a)))


def parse_weather(payload, city=CITY, radius_km=150):
    if not isinstance(payload, list):
        raise ValueError("La respuesta meteorológica no es una lista.")
    result = []
    for item in payload:
        if not isinstance(item, dict):
            continue
        if str(item.get("province", "")).strip().casefold() not in {"neuquén", "neuquen"}:
            continue
        try:
            lat, lon = float(item.get("lat")), float(item.get("lon"))
        except (TypeError, ValueError):
            continue
        distance = distance_km(city["lat"], city["lon"], lat, lon)
        if distance > radius_km:
            continue
        result.append({
            "id": str(item.get("_id") or item.get("lid") or item.get("name") or "smn"),
            "name": str(item.get("name") or "Estación SMN"),
            "province": str(item.get("province") or "Neuquén"),
            "lat": lat, "lon": lon, "distance_km": round(distance, 1),
            "updated": item.get("updated"),
            "weather": item.get("weather") if isinstance(item.get("weather"), dict) else {},
            "source_url": SMN_URL
        })
    result.sort(key=lambda x: x["distance_km"])
    return result[:20]


def parse_forecast(payload, city=CITY):
    if not isinstance(payload, list):
        return []
    matches = []
    for item in payload:
        if not isinstance(item, dict):
            continue
        if str(item.get("province", "")).strip().casefold() not in {"neuquén", "neuquen"}:
            continue
        name = str(item.get("name", "")).casefold()
        if "chañar" in name or "chanar" in name:
            matches.append({
                "name": item.get("name"), "lat": item.get("lat"), "lon": item.get("lon"),
                "updated": item.get("updated"), "weather": item.get("weather", {}),
                "source_url": SMN_FORECAST_URL
            })
    return matches[:5]


def parse_aic(source: str):
    text = page_text(source)
    def number(pattern):
        match = re.search(pattern, text, re.IGNORECASE)
        if not match:
            return None
        return float(match.group(1).replace(",", "."))
    level = number(r"Altura\s+R[ií]o/Lago\s*[:|]?\s*([0-9]+(?:[.,][0-9]+)?)\s*m")
    flow = number(r"Caudal\s+Medio\s+Diario\s*[:|]?\s*([0-9]+(?:[.,][0-9]+)?)\s*m(?:3|³)/s")
    updated = None
    match = re.search(r"última\s+actualización\s*:\s*(\d{1,2}/\d{1,2}/\d{4})", text, re.IGNORECASE)
    if match:
        updated = match.group(1)
    return {"level_m": level, "mean_daily_flow_m3s": flow, "source_updated": updated,
            "source_url": AIC_URL, "station": AIC["name"]}


def read_previous():
    try:
        return json.loads(OUTPUT.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def main():
    previous = read_previous()
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    result = {
        "schema_version": 1, "generated_at": now, "locality": CITY,
        "method": "Consultas automáticas a servicios públicos. Se conservan las últimas lecturas válidas si una fuente falla y se marcan como desactualizadas.",
        "weather": {"status": "unavailable", "items": [], "source_url": SMN_URL, "retrieved_at": None, "error": None},
        "forecast": {"status": "unavailable", "items": [], "source_url": SMN_FORECAST_URL, "retrieved_at": None, "error": None},
        "hydrology": {"status": "unavailable", "station": AIC, "reading": None, "retrieved_at": None, "error": None},
        "satellite": {"status": "external_wms", "provider": "CONAE", "product": "Focos de calor VIIRS · últimas 24 horas",
                      "service": "https://geoservicios.conae.gov.ar/geoserver/GeoServiciosCONAE/wms",
                      "layer": "GeoServiciosCONAE:FocosDeCalorVIIRS",
                      "catalog_url": "https://catalogos.conae.gov.ar/catalogo/catalogoGeoServiciosOGC.html"},
        "roads": {"status": "on_demand_osm", "provider": "OpenStreetMap", "note": "Red cartográfica comunitaria; no informa cortes ni transitabilidad en tiempo real."},
        "exposure": {"status": "geometries_pending", "geocoded_assets": 0, "note": "No se calculan personas o bienes expuestos hasta incorporar geometrías y ubicaciones verificadas."}
    }
    old = previous if isinstance(previous, dict) else {}

    try:
        weather = parse_weather(fetch_json(SMN_URL))
        result["weather"].update({"status": "ok" if weather else "no_nearby_stations",
                                  "items": weather, "retrieved_at": now})
    except Exception as exc:
        old_weather = old.get("weather", {})
        result["weather"].update({"status": "stale" if old_weather.get("items") else "unavailable",
                                  "items": old_weather.get("items", []),
                                  "retrieved_at": old_weather.get("retrieved_at"),
                                  "error": str(exc)[:240]})

    try:
        forecast = parse_forecast(fetch_json(SMN_FORECAST_URL))
        result["forecast"].update({"status": "ok" if forecast else "no_local_forecast",
                                   "items": forecast, "retrieved_at": now})
    except Exception as exc:
        old_forecast = old.get("forecast", {})
        result["forecast"].update({"status": "stale" if old_forecast.get("items") else "unavailable",
                                   "items": old_forecast.get("items", []),
                                   "retrieved_at": old_forecast.get("retrieved_at"),
                                   "error": str(exc)[:240]})

    try:
        reading = parse_aic(fetch(AIC_URL).decode("utf-8", errors="replace"))
        if reading["level_m"] is None and reading["mean_daily_flow_m3s"] is None:
            raise ValueError("La página respondió, pero no se pudo interpretar la lectura.")
        result["hydrology"].update({"status": "ok", "reading": reading, "retrieved_at": now})
    except Exception as exc:
        old_hydro = old.get("hydrology", {})
        result["hydrology"].update({"status": "stale" if old_hydro.get("reading") else "unavailable",
                                    "reading": old_hydro.get("reading"),
                                    "retrieved_at": old_hydro.get("retrieved_at"),
                                    "error": str(exc)[:240]})

    zones = json.loads((ROOT / "data" / "zonas.json").read_text(encoding="utf-8"))
    institutions = json.loads((ROOT / "data" / "instituciones.json").read_text(encoding="utf-8"))
    result["exposure"]["reference_zones_pending_georeference"] = len(zones.get("zones", []))
    result["exposure"]["institution_records_pending_georeference"] = len(institutions.get("records", []))
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("SHARBIS geointeligencia:", result["weather"]["status"], result["hydrology"]["status"],
          "estaciones SMN:", len(result["weather"]["items"]), "AIC:", result["hydrology"]["status"])


if __name__ == "__main__":
    main()

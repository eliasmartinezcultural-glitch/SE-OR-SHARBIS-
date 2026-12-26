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
OPEN_METEO_URL = ("https://api.open-meteo.com/v1/forecast?latitude=-38.625782&longitude=-68.298646"
                  "&current=temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,rain,showers,weather_code,cloud_cover,pressure_msl,wind_speed_10m,wind_direction_10m,wind_gusts_10m"
                  "&hourly=temperature_2m,precipitation_probability,precipitation,wind_speed_10m,wind_gusts_10m"
                  "&forecast_days=3&timezone=America%2FArgentina%2FBuenos_Aires")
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


def parse_observation_time(value):
    """Convierte la marca de observación del SMN a UTC; no inventa horas."""
    if value is None:
        return None
    try:
        raw = str(value).strip()
        if re.fullmatch(r"-?\d+(?:\.\d+)?", raw):
            stamp = float(raw)
            if stamp > 1_000_000_000_000:
                stamp /= 1000.0
            if stamp < 1_000_000_000:
                return None
            return datetime.fromtimestamp(stamp, tz=timezone.utc)
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed.astimezone(timezone.utc)
    except (ValueError, TypeError, OverflowError, OSError):
        return None


def age_weather_items(items, now=None, max_age_minutes=75):
    now = now or datetime.now(timezone.utc)
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    result = []
    for item in items if isinstance(items, list) else []:
        row = dict(item)
        observed = parse_observation_time(row.get("updated") or row.get("observed_at"))
        age = (now - observed).total_seconds() / 60 if observed else None
        row["observed_at"] = observed.isoformat(timespec="seconds") if observed else None
        row["age_minutes"] = round(age, 1) if age is not None else None
        row["fresh"] = bool(age is not None and -5 <= age <= max_age_minutes)
        result.append(row)
    return result


def parse_weather(payload, city=CITY, radius_km=150, now=None, max_age_minutes=75):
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
    return age_weather_items(result[:20], now=now, max_age_minutes=max_age_minutes)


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
    now_dt = datetime.now(timezone.utc)
    now = now_dt.isoformat(timespec="seconds")
    old = previous if isinstance(previous, dict) else {}

    # Único flujo observado admitido en el tablero horario: estaciones SMN
    # con marca de observación verificable y antigüedad máxima de 90 minutos.
    result = {
        "schema_version": 2,
        "generated_at": now,
        "locality": CITY,
        "method": "Monitoreo horario de observaciones medidas. Solo se consideran estaciones cercanas con marca temporal verificable; pronósticos y datos de frecuencia diaria quedan fuera de las lecturas operativas.",
        "hourly_rule": {"max_age_minutes": 75, "future_tolerance_minutes": 5, "territory_radius_km": 150},
        "weather": {"status": "unavailable", "items": [], "fresh_count": 0, "stale_count": 0,
                    "source_url": SMN_URL, "retrieved_at": None, "error": None},
        "forecast": {"status": "excluded_non_observation", "items": [],
                     "note": "Los pronósticos no son muestras observadas y no integran el tablero horario."},
        "model_weather": {"status": "unavailable", "provider": "Open-Meteo", "source_url": OPEN_METEO_URL,
                          "retrieved_at": None, "model_time": None, "current": {}, "hourly_next_12": [],
                          "note": "Modelo meteorológico complementario; no es una observación de estación ni una alerta oficial."},
        "hydrology": {"status": "complementary_not_hourly", "station": AIC,
                      "reading": old.get("hydrology", {}).get("reading"),
                      "retrieved_at": old.get("hydrology", {}).get("retrieved_at"),
                      "source_url": AIC_URL,
                      "note": "Dato complementario AIC. La fuente consultada no acredita actualización horaria; no integra las lecturas operativas."},
        "satellite": {"status": "excluded_from_hourly", "provider": "CONAE",
                      "product": "Focos de calor VIIRS · últimas 24 horas",
                      "service": "https://geoservicios.conae.gov.ar/geoserver/GeoServiciosCONAE/wms",
                      "layer": "GeoServiciosCONAE:FocosDeCalorVIIRS",
                      "catalog_url": "https://catalogos.conae.gov.ar/catalogo/catalogoGeoServiciosOGC.html",
                      "note": "Producto de ventana temporal; no se presenta como muestra horaria local."},
        "roads": {"status": "excluded_from_hourly", "provider": "OpenStreetMap",
                  "note": "Cartografía comunitaria; no informa cortes ni transitabilidad en tiempo real."},
        "exposure": {"status": "geometries_pending", "geocoded_assets": 0,
                     "note": "No se calculan personas o bienes expuestos hasta incorporar geometrías y ubicaciones verificadas."}
    }

    try:
        weather = parse_weather(fetch_json(SMN_URL), now=now_dt)
        fresh_count = sum(1 for item in weather if item.get("fresh"))
        stale_count = len(weather) - fresh_count
        status = "ok" if fresh_count else ("stale" if weather else "unavailable")
        result["weather"].update({
            "status": status, "items": weather, "fresh_count": fresh_count,
            "stale_count": stale_count, "retrieved_at": now
        })
    except Exception as exc:
        old_weather = old.get("weather", {})
        old_items = age_weather_items(old_weather.get("items", []), now=now_dt)
        # Una consulta fallida nunca conserva una muestra como vigente.
        for item in old_items:
            item["fresh"] = False
        result["weather"].update({
            "status": "stale" if old_items else "unavailable",
            "items": old_items, "fresh_count": 0, "stale_count": len(old_items),
            "retrieved_at": old_weather.get("retrieved_at"),
            "error": str(exc)[:240]
        })

    # Modelo meteorológico secundario: mantiene una referencia de tiempo actual
    # aunque el feed observacional del SMN esté temporalmente fuera de servicio.
    # Nunca se mezcla con las observaciones de estaciones.
    try:
        model_payload = fetch_json(OPEN_METEO_URL)
        current = model_payload.get("current") if isinstance(model_payload, dict) else None
        if not isinstance(current, dict) or not current.get("time"):
            raise ValueError("Open-Meteo no devolvió un bloque current con hora.")
        hourly = model_payload.get("hourly", {}) if isinstance(model_payload, dict) else {}
        hourly_rows = []
        times = hourly.get("time", []) if isinstance(hourly, dict) else []
        for index, hour in enumerate(times[:12]):
            row = {"time": hour}
            for key in ("temperature_2m", "precipitation_probability", "precipitation", "wind_speed_10m", "wind_gusts_10m"):
                values = hourly.get(key, [])
                if index < len(values):
                    row[key] = values[index]
            hourly_rows.append(row)
        result["model_weather"].update({
            "status": "ok", "retrieved_at": now, "model_time": current.get("time"),
            "timezone": model_payload.get("timezone"),
            "current_units": model_payload.get("current_units", {}),
            "hourly_units": model_payload.get("hourly_units", {}),
            "current": current, "hourly_next_12": hourly_rows
        })
    except Exception as exc:
        result["model_weather"].update({"status": "unavailable", "retrieved_at": now, "error": str(exc)[:240]})

    # AIC se conserva como contexto hidrológico complementario: la media diaria
    # no se etiqueta como lectura instantánea ni se usa para emitir alertas.
    try:
        aic_html = fetch(AIC_URL).decode("utf-8", errors="replace")
        aic_reading = parse_aic(aic_html)
        if aic_reading.get("level_m") is None and aic_reading.get("mean_daily_flow_m3s") is None:
            raise ValueError("La página AIC respondió sin variables hidrológicas interpretables.")
        result["hydrology"].update({
            "status": "available_daily_context", "reading": aic_reading,
            "retrieved_at": now, "error": None
        })
    except Exception as exc:
        result["hydrology"].update({
            "status": "stale_or_unavailable", "error": str(exc)[:240],
            "note": "No se pudo actualizar AIC. Cualquier valor conservado corresponde a una consulta anterior y no debe presentarse como actual."
        })

    zones = json.loads((ROOT / "data" / "zonas.json").read_text(encoding="utf-8"))
    institutions = json.loads((ROOT / "data" / "instituciones.json").read_text(encoding="utf-8"))
    result["exposure"]["reference_zones_pending_georeference"] = len(zones.get("zones", []))
    result["exposure"]["institution_records_pending_georeference"] = len(institutions.get("records", []))
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("SHARBIS horario:", result["weather"]["status"],
          "muestras vigentes:", result["weather"]["fresh_count"],
          "muestras atrasadas:", result["weather"]["stale_count"])


if __name__ == "__main__":
    main()

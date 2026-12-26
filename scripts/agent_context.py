#!/usr/bin/env python3
"""Build a compact, evidence-labelled context snapshot for the SHARBIS voice agent.

This file is a public read-only briefing. It contains no credentials or private data.
It does not turn RSS discovery into verified facts or stale measurements into live data.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = DATA / "agent-context.json"


def load(name: str, fallback=None):
    try:
        return json.loads((DATA / name).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return fallback if fallback is not None else {}


def parse_date(value):
    if not value:
        return None
    try:
        if isinstance(value, (int, float)):
            return datetime.fromtimestamp(value, tz=timezone.utc)
        raw = str(value).strip()
        try:
            dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        except ValueError:
            dt = parsedate_to_datetime(raw)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    except (ValueError, TypeError, OverflowError, OSError):
        return None


def age_minutes(value, now):
    dt = parse_date(value)
    return round((now - dt).total_seconds() / 60, 1) if dt else None


def compact_source(item):
    return {
        "id": item.get("id"),
        "name": item.get("nombre") or item.get("name"),
        "url": item.get("url"),
        "type": item.get("tipo") or item.get("source_level") or item.get("tipo_fuente"),
        "topics": item.get("temas") or item.get("domain"),
        "use": str(item.get("use") or item.get("nota") or item.get("verification") or "")[:160],
        "coverage": item.get("coverage"),
    }


def main():
    now = datetime.now(timezone.utc)
    geo = load("geointeligencia.json")
    routes = load("rutas-neuquen.json")
    local_territory = load("territorio.json")
    efemerides = load("efemerides.json")
    obs = load("observaciones.json")
    review = load("observaciones-por-verificar.json")
    events = load("eventos-emergentes.json")
    feeds = load("fuentes.json")
    specialized = load("fuentes-especializadas.json")
    territory = load("territorio-fuentes.json")
    institutions = load("instituciones.json")
    zones = load("zonas.json")
    projects = load("proyectos.json")
    opportunities = load("oportunidades.json")
    indicators = load("indicadores.json")

    weather = geo.get("weather", {})
    weather_age = age_minutes(weather.get("retrieved_at"), now)
    weather_items = []
    for item in weather.get("items", []):
        wx = item.get("weather") or {}
        weather_items.append({
            "station": item.get("name"),
            "distance_km": item.get("distance_km"),
            "observed_at": item.get("observed_at"),
            "age_minutes": item.get("age_minutes"),
            "fresh": bool(item.get("fresh")),
            "lat": item.get("lat"),
            "lon": item.get("lon"),
            "measurements": {
                "temperature_c": wx.get("temp", wx.get("temperature")),
                "humidity_pct": wx.get("humidity", wx.get("hum")),
                "wind_speed_kmh": wx.get("wind_speed", wx.get("windSpeed", wx.get("windspeed"))),
                "wind_direction": wx.get("wind_dir", wx.get("wind_direction")),
                "description": wx.get("description", wx.get("weather_desc", wx.get("desc"))),
            },
        })

    # RSS entries are discovery leads, not verified facts. Keep only explicitly local mentions.
    recent_news = []
    for item in obs.get("items", []):
        if item.get("locality_match") != "confirmada_en_texto":
            continue
        published = item.get("published")
        age = age_minutes(published, now)
        if age is not None and age > 45 * 24 * 60:
            continue
        recent_news.append({
            "title": item.get("title"),
            "publisher": item.get("publisher") or item.get("feed_name"),
            "published": published,
            "detected_at": item.get("detected_at"),
            "summary": (item.get("summary") or "")[:180],
            "topics": item.get("tags", []),
            "discovery_url": item.get("url") if "news.google.com/rss/articles" not in str(item.get("url") or "") else None,
            "publisher_home": item.get("publisher_home"),
            "verification": "unverified_discovery_lead",
            "locality_match": item.get("locality_match"),
        })
    recent_news.sort(key=lambda x: parse_date(x.get("published")) or datetime.min.replace(tzinfo=timezone.utc), reverse=True)

    event_items = []
    for item in events.get("items", [])[:3]:
        event_items.append({
            "title": item.get("title"),
            "summary": (item.get("summary") or "")[:260],
            "types": item.get("event_types", []),
            "priority": item.get("review_priority"),
            "published": item.get("published"),
            "source": item.get("source_name"),
            "url": item.get("source_url"),
            "verification": item.get("verification", "pending_human_review"),
            "locality_match": item.get("locality_match"),
        })

    docs = feeds.get("fuentes_documentales", [])
    feed_list = feeds.get("feeds", [])
    specialized_list = specialized.get("sources", [])
    source_catalog = [compact_source(x) for x in specialized_list + docs]
    source_catalog = [x for x in source_catalog if x.get("url")][:22]

    freshness = {
        "generated_at": now.isoformat(timespec="seconds"),
        "weather_retrieved_at": weather.get("retrieved_at"),
        "weather_snapshot_age_minutes": weather_age,
        "weather_status": weather.get("status", "unknown"),
        "news_registry_updated_at": obs.get("updated_at"),
        "news_registry_age_minutes": age_minutes(obs.get("updated_at"), now),
        "news_leads_included": len(recent_news[:6]),
        "review_queue_updated_at": review.get("updated_at"),
        "emerging_events_generated_at": events.get("generated_at"),
        "emerging_events_count": len(event_items),
        "route_snapshot_status": routes.get("status", "not_generated"),
        "route_snapshot_retrieved_at": routes.get("retrieved_at"),
        "route_part_date": routes.get("part_date"),
        "feed_channels_configured": len(feed_list),
        "documentary_sources_catalogued": len(docs),
        "specialized_sources_catalogued": len(specialized_list),
    }

    result = {
        "schema_version": 1,
        "product": "SEÑOR SHARBIS · agente de inteligencia territorial",
        "generated_at": now.isoformat(timespec="seconds"),
        "purpose": "Briefing público de solo lectura para orientar respuestas del agente. No es una base exhaustiva ni una alerta oficial.",
        "territory": {
            "primary": "San Patricio del Chañar, Neuquén, Argentina",
            "coordinates": geo.get("locality", {}),
            "priority_order": ["San Patricio del Chañar", "entorno regional de Neuquén", "Argentina"],
            "geographic_rule": "No atribuir a San Patricio del Chañar un dato provincial, regional o de otra localidad. Decir expresamente cuál es la cobertura.",
        },
        "freshness_and_quality": freshness,
        "operational_weather": {
            "status": weather.get("status", "unknown"),
            "source": weather.get("source_url", "https://ws.smn.gob.ar/map_items/weather"),
            "max_age_minutes_for_fresh_sample": geo.get("hourly_rule", {}).get("max_age_minutes", 75),
            "retrieved_at": weather.get("retrieved_at"),
            "error": weather.get("error"),
            "stations": weather_items,
            "interpretation": "Estaciones cercanas no equivalen a medición dentro de cada barrio. Si no hay observación reciente, informar SIN DATO; no inferir normalidad.",
        },
        "modeled_weather_context": geo.get("model_weather", {
            "status": "not_generated",
            "note": "No se ha generado una consulta de modelo meteorológico."
        }),
        "hydrology_context": geo.get("hydrology", {}),
        "satellite_context": geo.get("satellite", {}),
        "road_context": {
            "status": routes.get("status", "not_generated"),
            "provider": routes.get("provider", "Dirección Provincial de Vialidad del Neuquén"),
            "primary_source": routes.get("source_url", "https://w2.dpvneuquen.gov.ar/ultimoparte.php"),
            "retrieved_at": routes.get("retrieved_at"),
            "part_date": routes.get("part_date"),
            "items": routes.get("items", []),
            "error": routes.get("error"),
            "provincial_portal": "https://www.dpvneuquen.gov.ar/",
            "national_source": "https://www.argentina.gob.ar/obras-publicas/vialidad-nacional",
            "rule": "El parte DPV es una publicación oficial con fecha propia. Identificar ruta y tramo exactos. OpenStreetMap es cartografía y no informa cortes ni transitabilidad.",
        },
        "local_news_discovery": {
            "status": "discovery_only_not_verified",
            "registry_updated_at": obs.get("updated_at"),
            "items": recent_news[:30],
            "rule": "RSS and news aggregators only discover leads. Open the original publisher and preferably corroborate with the responsible authority before stating a claim as confirmed.",
        },
        "emerging_signals_for_human_review": {
            "generated_at": events.get("generated_at"),
            "notice": events.get("notice", "Signals are not official alerts."),
            "items": event_items,
        },
        "territorial_catalogue": {
            "updated_at": territory.get("updated_at"),
            "scope_rule": territory.get("scope_rule"),
            "record_count": len(territory.get("records", [])),
            "records": [{k: r.get(k) for k in ("id", "category", "variable", "source", "url", "coverage", "status", "caveat")} for r in territory.get("records", [])[:8]],
        },
        "local_knowledge": {
            "territory": local_territory.get("territory"),
            "facts": [{
                "id": fact.get("id"), "topic": fact.get("topic"),
                "claim": str(fact.get("claim") or "")[:240],
                "source_id": fact.get("source_id"), "source_date": fact.get("source_date"),
                "evidence_type": fact.get("evidence_type"), "confidence": fact.get("confidence"),
                "validity": fact.get("validity"), "limits": str(fact.get("limits") or "")[:140]
            } for fact in local_territory.get("facts", [])[:12]],
            "research_gaps": [str(gap)[:160] for gap in local_territory.get("research_gaps", [])[:6]]
        },
        "local_efemerides": {
            "territory": efemerides.get("territory"),
            "method": efemerides.get("method"),
            "items": efemerides.get("items", []),
            "sources_note": efemerides.get("sources_note")
        },
        "institutional_references": {
            "as_of": institutions.get("as_of"),
            "status": institutions.get("status"),
            "records": [{k: r.get(k) for k in ("id", "name", "sector")} for r in institutions.get("records", [])[:18]],
            "warning": "Historical seed records must be reconfirmed before giving current phone numbers, hours, addresses or availability.",
        },
        "named_areas": {
            "updated_at": zones.get("updated_at"),
            "scope_note": zones.get("scope_note"),
            "records": zones.get("zones", []),
        },
        "projects_and_opportunities": {
            "projects": [{k: p.get(k) for k in ("id", "name", "stage", "progress_date")} for p in projects.get("projects", [])[:5]],
            "opportunities": [{k: p.get(k) for k in ("id", "title", "domain", "state", "priority_for_research", "next_step")} for p in opportunities.get("opportunities", [])[:5]],
            "rule": "A project announcement is not proof of completion. An opportunity hypothesis is not demonstrated demand.",
        },
        "statistical_indicators": {
            "updated_at": indicators.get("updated_at"),
            "items": indicators.get("indicators", [])[:8],
            "rule": "Always state year, statistical universe, geography and methodology. Regional figures are not municipal estimates.",
        },
        "source_catalogue": source_catalog,
        "agent_operating_rules": [
            "Answer in Spanish rioplatense, naturally and clearly.",
            "For current questions, consult the live tool or freshest available snapshot; never answer from stale memory as if it were live.",
            "Separate observed fact, forecast, official warning, news report, hypothesis and opinion.",
            "Every current claim should carry source, publication or observation time, geographic coverage and freshness.",
            "If a source fails, say it failed. A failed query is not evidence that nothing is happening.",
            "For weather alerts, use the official SMN warning for the exact area and validity period. Do not create or escalate official alert levels.",
            "For river and basin conditions, use AIC/INA with station, variable and observation date. Daily means are not instantaneous readings.",
            "For weather, distinguish SMN station observations from Open-Meteo model output. A model is not an official warning.",
            "For routes, consult the timestamped DPV route bulletin snapshot and report the exact route and segment; if stale or unavailable, say so.",
            "For routes, use DPV/DNV official status and exact route segment. OSM is not a traffic or closure source.",
            "For health, emergencies and essential services, direct users to the competent official agency. Do not dispatch, diagnose or promise service availability.",
            "Do not invent phone numbers, addresses, schedules, institutions, events, statistics or local coverage.",
            "When evidence is incomplete, ask one precise question or state what remains unverified.",
            "A detected satellite thermal anomaly is not automatically a confirmed fire.",
            "No political-party campaigning, police blotter or sensational incident reporting.",
            "For local anniversaries and historical dates, use local_efemerides and local_knowledge. State the source and distinguish a published historical account from the original legal instrument.",
        ],
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("SHARBIS agent context:", len(source_catalog), "sources;", len(recent_news[:30]), "local discovery leads;", len(event_items), "signals for review.")


if __name__ == "__main__":
    main()

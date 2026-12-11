#!/usr/bin/env python3
"""Construye métricas descriptivas reproducibles para el observatorio SHARBIS."""
from __future__ import annotations
import json
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
def read(name, default):
    path = DATA / name
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default

def parse_date(item):
    raw = item.get("published") or item.get("detected_at") or ""
    try:
        return parsedate_to_datetime(raw).date()
    except (TypeError, ValueError, OverflowError):
        try:
            return datetime.fromisoformat(raw.replace("Z", "+00:00")).date()
        except (TypeError, ValueError):
            return None

def build(now=None):
    today = now or datetime.now(ZoneInfo("America/Argentina/Buenos_Aires")).date()
    feeds = read("fuentes.json", {}).get("feeds", [])
    sources = read("fuentes.json", {}).get("fuentes_documentales", [])
    active = read("observaciones.json", {}).get("items", [])
    review = read("observaciones-por-verificar.json", {}).get("items", [])
    archive = read("observaciones-historicas.json", {}).get("items", [])
    opportunities = read("oportunidades.json", {}).get("opportunities", [])
    projects = read("proyectos.json", {}).get("projects", [])
    businesses = read("empresas-emprendimientos.json", {}).get("records", [])
    institutions = read("instituciones.json", {}).get("records", [])
    indicators = read("indicadores.json", {}).get("indicators", [])
    zones = read("zonas.json", {}).get("zones", [])
    all_signals = active + archive
    tags = Counter(tag for item in all_signals for tag in item.get("tags", []))
    publishers = Counter(item.get("publisher") or item.get("feed_name") or "Sin identificar" for item in all_signals)
    monthly = Counter()
    daily = Counter()
    for item in all_signals:
        day = parse_date(item)
        if day:
            monthly[day.strftime("%Y-%m")] += 1
            daily[day.isoformat()] += 1
    last_months = []
    first_month = (today.replace(day=1) - timedelta(days=330)).replace(day=1)
    cursor = first_month
    for _ in range(12):
        key = cursor.strftime("%Y-%m")
        last_months.append({"period": key, "count": monthly.get(key, 0)})
        cursor = (cursor.replace(day=28) + timedelta(days=4)).replace(day=1)
    last_days = [{"date": (today - timedelta(days=i)).isoformat(), "count": daily.get((today - timedelta(days=i)).isoformat(), 0)} for i in range(29, -1, -1)]
    result = {
        "schema_version": 1,
        "generated_on": today.isoformat(),
        "method": "Conteos descriptivos sobre registros documentados; no son estimaciones de demanda ni de población afectada.",
        "inventory": {
            "rss_channels": len(feeds), "documentary_sources": len(sources),
            "active_signals": len(active), "review_items": len(review), "archived_signals": len(archive),
            "opportunities": len(opportunities), "projects": len(projects),
            "business_records": len(businesses), "institution_records": len(institutions),
            "indicators": len(indicators), "territorial_references": len(zones)
        },
        "signals_by_topic": [{"topic": key, "count": value} for key, value in tags.most_common()],
        "signals_by_month": last_months,
        "signals_last_30_days": last_days,
        "top_publishers": [{"name": key, "count": value} for key, value in publishers.most_common(10)],
        "opportunities_by_state": [{"state": key, "count": value} for key, value in Counter(x.get("state", "sin_estado") for x in opportunities).most_common()],
        "projects_by_stage": [{"stage": key, "count": value} for key, value in Counter(x.get("stage", "sin_etapa") for x in projects).most_common()],
        "limitations": [
            "Los resultados RSS son señales documentales, no hechos verificados.",
            "La cantidad de publicaciones no mide gravedad, prevalencia ni demanda.",
            "Los registros institucionales y empresariales requieren actualización en terreno.",
            "Las fuentes agregadoras no equivalen a fuentes primarias independientes."
        ]
    }
    return result

def main():
    result = build()
    output = DATA / "analitica.json"
    encoded = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if not output.exists() or output.read_text(encoding="utf-8") != encoded:
        output.write_text(encoded, encoding="utf-8")
    series_path = DATA / "series-historicas.json"
    series = json.loads(series_path.read_text(encoding="utf-8")) if series_path.exists() else {"schema_version": 1, "snapshots": []}
    snapshot = {
        "date": result["generated_on"],
        "active_signals": result["inventory"]["active_signals"],
        "review_items": result["inventory"]["review_items"],
        "archived_signals": result["inventory"]["archived_signals"],
        "topics": result["signals_by_topic"]
    }
    snapshots = series.get("snapshots", [])
    if snapshots and snapshots[-1].get("date") == snapshot["date"]:
        snapshots[-1] = snapshot
    else:
        snapshots.append(snapshot)
    series = {"schema_version": 1, "updated_on": result["generated_on"], "snapshots": snapshots[-365:]}
    encoded_series = json.dumps(series, ensure_ascii=False, indent=2) + "\n"
    if not series_path.exists() or series_path.read_text(encoding="utf-8") != encoded_series:
        series_path.write_text(encoded_series, encoding="utf-8")

if __name__ == "__main__":
    main()

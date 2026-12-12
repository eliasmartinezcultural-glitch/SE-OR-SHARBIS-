#!/usr/bin/env python3
"""Construye un registro de señales emergentes para revisión humana.

No es un sistema de despacho, alerta oficial ni verificación automática de emergencias.
"""
from __future__ import annotations
import json
from datetime import datetime, timezone
from pathlib import Path
from monitor import classify_emergency, clean_text

ROOT = Path(__file__).resolve().parents[1]
INPUTS = [ROOT / "data" / "observaciones.json", ROOT / "data" / "observaciones-por-verificar.json"]
OUTPUT = ROOT / "data" / "eventos-emergentes.json"
REPORT = ROOT / "reports" / "eventos-emergentes.md"

URGENT_REVIEW = {"incendios", "inundaciones", "meteorologia_severa", "incidentes_industriales", "salud_publica", "incidentes_viales"}
OPPORTUNITY_KEYWORDS = {
    "financiamiento": ["convocatoria", "financiamiento", "subsidio", "fondo concursable", "credito productivo", "aporte no reintegrable"],
    "inversion": ["inversion", "inversiones", "inversor", "inversores", "parque industrial", "nuevo establecimiento"],
    "proyecto_nuevo": ["nuevo proyecto", "proyecto presentado", "licitacion", "adjudicacion", "obra anunciada", "nuevo servicio"],
    "desarrollo_productivo": ["emprendimiento", "emprendedores", "exportacion", "agregado de valor", "polo productivo", "cooperativa"]
}

def classify_opportunity(text: str) -> list[str]:
    import re
    import unicodedata
    normalized = unicodedata.normalize("NFKD", clean_text(text))
    normalized = "".join(char for char in normalized if not unicodedata.combining(char)).lower()
    return [tag for tag, words in OPPORTUNITY_KEYWORDS.items() if any(re.search(r"\b" + re.escape(word) + r"\b", normalized) for word in words)]

def build(items=None, now=None):
    stamp = (now or datetime.now(timezone.utc)).isoformat(timespec="seconds")
    by_id = {}
    for item in items or []:
        title = clean_text(item.get("title", ""))
        summary = clean_text(item.get("summary", ""))
        text_blob = title + " " + summary
        tags = classify_emergency(text_blob)
        opportunity_tags = classify_opportunity(text_blob)
        locality = item.get("locality_match", "sin_verificar")
        if not tags and not opportunity_tags and locality in {"confirmada_en_texto", "posible_referencia"}:
            tags = ["evento_no_clasificado"]
        if not tags and not opportunity_tags:
            continue
        key = item.get("id") or item.get("url") or title
        by_id.setdefault(key, {
            "id": key,
            "title": title or "Evento sin título",
            "summary": summary[:1000],
            "event_types": tags or (["oportunidad_emergente"] if opportunity_tags else []),
            "opportunity_signals": opportunity_tags,
            "record_type": "emergencia" if tags and "evento_no_clasificado" not in tags else ("oportunidad" if opportunity_tags else "señal_nueva"),
            "review_priority": "prioritaria" if set(tags) & URGENT_REVIEW else ("oportunidad" if opportunity_tags else ("exploratoria" if "evento_no_clasificado" in tags else "normal")),
            "verification": "pendiente_de_revision_humana",
            "locality_match": locality,
            "source_name": item.get("publisher") or item.get("feed_name") or "Fuente no identificada",
            "source_url": item.get("url", ""),
            "published": item.get("published", ""),
            "detected_at": item.get("detected_at", ""),
            "feed_id": item.get("feed_id", "")
        })
    priority_rank = {"prioritaria": 0, "oportunidad": 1, "exploratoria": 2, "normal": 3}
    ordered = sorted(by_id.values(), key=lambda x: x.get("published") or x.get("detected_at") or "", reverse=True)
    ordered.sort(key=lambda x: priority_rank.get(x["review_priority"], 3))
    return {
        "schema_version": 1,
        "generated_at": stamp,
        "count": len(ordered),
        "method": "Clasificación por palabras clave y reglas reproducibles sobre publicaciones. No confirma eventos, ubicación, daños ni severidad.",
        "notice": "SEÑALES PARA REVISIÓN. No es una alerta oficial ni sustituye a Defensa Civil, Bomberos, Salud, SMN, AIC o autoridades competentes.",
        "items": ordered[:100]
    }

def write(result):
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# SHARBIS · Señales de eventos emergentes", "",
        f"- Generado: {result['generated_at']}",
        f"- Señales clasificadas: {result['count']}", "",
        "> " + result["notice"], "",
        "> La prioridad indica orden de revisión, no gravedad confirmada.", ""
    ]
    if not result["items"]:
        lines += ["No hay señales clasificadas en los registros consultados. Esto no demuestra ausencia de eventos.", ""]
    for item in result["items"]:
        lines += [
            f"## {item['title']}",
            f"- Tipo preliminar: {', '.join(item['event_types'])}",
            f"- Revisión: {item['review_priority']} · Verificación: pendiente",
            f"- Localidad en texto: {item['locality_match']}",
            f"- Fuente: {item['source_name']} · Fecha: {item['published'] or 'no informada'}",
            f"- Enlace: {item['source_url']}",
            f"- Extracto: {item['summary'] or 'sin extracto'}", ""
        ]
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")

def main():
    items = []
    for path in INPUTS:
        if path.exists():
            items.extend(json.loads(path.read_text(encoding="utf-8")).get("items", []))
    result = build(items)
    write(result)
    print(f"SHARBIS: {result['count']} señales emergentes para revisión humana.")

if __name__ == "__main__":
    main()

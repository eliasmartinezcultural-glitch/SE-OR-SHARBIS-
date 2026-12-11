#!/usr/bin/env python3
"""Monitor inicial de señales públicas para SEÑOR SHARBIS.
No usa IA ni confirma necesidades: descubre novedades RSS y las clasifica por reglas.
"""
from __future__ import annotations
import hashlib
import json
import os
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from html import unescape

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "data" / "fuentes.json"
STATE = ROOT / "data" / "observaciones.json"
LATEST = ROOT / "reports" / "ultimo-informe.md"
RUN_REPORT = ROOT / "reports" / "run-report.md"

KEYWORDS = {
    "produccion_rural": ["productor", "chacra", "agricultura", "riego", "cosecha", "hortaliza", "bodega", "fruticultura", "ganadería"],
    "servicios_movilidad": ["transporte", "colectivo", "movilidad", "conectividad", "internet", "servicio", "agua", "gas", "energía", "electricidad"],
    "vivienda_territorio": ["vivienda", "lote", "barrio", "urbanización", "obra", "infraestructura", "crecimiento"],
    "turismo_cultura": ["turismo", "cultura", "festival", "bodega", "circuito", "visitantes", "patrimonio"],
    "educacion_empleo": ["escuela", "educación", "formación", "capacitación", "empleo", "trabajo"],
    "gestion_digital": ["digital", "trámite", "sistema", "plataforma", "aplicación", "software", "inteligencia artificial"]
}

def now_iso():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def clean_text(value: str) -> str:
    value = unescape(re.sub(r"<[^>]+>", " ", value or ""))
    return re.sub(r"\s+", " ", value).strip()

def classify(text: str) -> list[str]:
    normalized = text.lower()
    return [tag for tag, words in KEYWORDS.items() if any(word in normalized for word in words)]

def fetch_feed(feed: dict) -> tuple[list[dict], str | None]:
    request = urllib.request.Request(
        feed["url"],
        headers={"User-Agent": "SenorSharbis/0.1 (public-interest research; contact: repository owner)"}
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            payload = response.read(2_000_000)
        root = ET.fromstring(payload)
        items = []
        for item in root.findall(".//item"):
            title = clean_text(item.findtext("title", ""))
            link = clean_text(item.findtext("link", ""))
            description = clean_text(item.findtext("description", ""))
            pub_date = clean_text(item.findtext("pubDate", ""))
            guid = clean_text(item.findtext("guid", "")) or link or title
            if not title or not link:
                continue
            fingerprint = hashlib.sha256((guid + "|" + link).encode("utf-8")).hexdigest()
            items.append({
                "id": fingerprint,
                "feed_id": feed["id"],
                "feed_name": feed["nombre"],
                "title": title,
                "url": link,
                "summary": description[:1200],
                "published": pub_date,
                "detected_at": now_iso(),
                "tags": classify(title + " " + description),
                "status": "SEÑAL — requiere verificación de fuente original",
                "source_type": feed.get("tipo", "rss"),
                "source_reliability_initial": feed.get("confiabilidad_inicial", "sin evaluar")
            })
        return items, None
    except Exception as exc:
        return [], f"{feed['id']}: {type(exc).__name__}: {exc}"

def main():
    config = json.loads(SOURCES.read_text(encoding="utf-8"))
    old = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {"items": []}
    known = {item.get("id") for item in old.get("items", [])}
    found, errors = [], []
    for feed in config.get("feeds", []):
        items, error = fetch_feed(feed)
        found.extend(items)
        if error:
            errors.append(error)

    new_items = [item for item in found if item["id"] not in known]
    combined = (new_items + old.get("items", []))[:1000]
    stamp = now_iso()
    RUN_REPORT.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        "# SEÑOR SHARBIS — Parte de vigilancia",
        "",
        f"- Ejecución UTC: {stamp}",
        "- Alcance: fuentes RSS públicas configuradas.",
        f"- Fuentes consultadas: {len(config.get('feeds', []))}",
        f"- Elementos recibidos: {len(found)}",
        f"- Novedades nuevas: {len(new_items)}",
        "",
        "> Este parte detecta publicaciones, no prueba que exista un problema ni que haya demanda de software.",
        ""
    ]
    if new_items:
        lines += ["## Novedades detectadas", ""]
        for item in new_items:
            tags = ", ".join(item["tags"]) if item["tags"] else "sin categoría automática"
            lines += [
                f"### {item['title']}",
                f"- Fuente agregadora: {item['feed_name']}",
                f"- Publicación: {item['published'] or 'fecha no informada'}",
                f"- Categorías preliminares: {tags}",
                f"- Estado: {item['status']}",
                f"- Enlace: {item['url']}",
                f"- Resumen: {item['summary'] or 'Sin resumen disponible'}",
                ""
            ]
    else:
        lines += ["## Sin novedades nuevas", "", "Las fuentes respondieron, pero no se detectaron publicaciones nuevas desde la última observación guardada.", ""]

    if errors:
        lines += ["## Fuentes con errores", ""] + [f"- {error}" for error in errors] + [""]
    lines += [
        "## Próximo paso humano",
        "",
        "Abrir la fuente original, verificar fecha y contenido, identificar actores afectados y buscar si ya existe una solución local o comparable.",
        ""
    ]
    RUN_REPORT.write_text("\n".join(lines), encoding="utf-8")

    if new_items:
        STATE.parent.mkdir(parents=True, exist_ok=True)
        STATE.write_text(json.dumps({
            "version": 1,
            "updated_at": stamp,
            "count": len(combined),
            "items": combined
        }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        LATEST.write_text("\n".join(lines), encoding="utf-8")

    print(f"SHARBIS: {len(new_items)} novedades; {len(errors)} errores de fuente.")
    if errors:
        print("\n".join(errors))

if __name__ == "__main__":
    main()

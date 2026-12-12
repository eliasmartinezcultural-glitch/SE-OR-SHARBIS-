#!/usr/bin/env python3
"""Vigilancia pública de señales territoriales para SEÑOR SHARBIS.

Este proceso descubre publicaciones RSS y las clasifica por reglas.
No verifica por sí mismo la verdad de una noticia ni confirma demanda de software.
"""
from __future__ import annotations

import hashlib
import json
import re
import email.utils
import time
from concurrent.futures import ThreadPoolExecutor
import unicodedata
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from html import unescape
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "data" / "fuentes.json"
STATE = ROOT / "data" / "observaciones.json"
REVIEW = ROOT / "data" / "observaciones-por-verificar.json"
ARCHIVE = ROOT / "data" / "observaciones-historicas.json"
LATEST = ROOT / "reports" / "ultimo-informe.md"
RUN_REPORT = ROOT / "reports" / "run-report.md"
OPPORTUNITIES = ROOT / "data" / "oportunidades.json"
PROJECTS = ROOT / "data" / "proyectos.json"
MAX_HISTORY = 1500
MAX_ARCHIVE = 10000
RECENCY_DAYS = 180
EXCLUDED_TERMS = ["condenado", "condenados", "narco", "microtrafico", "droga", "drogas", "cocaina", "estupefaciente", "allanamiento", "detenido", "demorado", "policial", "policiales", "policia", "robo", "homicidio", "crimen", "delito", "delitos", "imputado", "imputada", "choque", "accidente", "fatal", "muerte", "fallecio", "arma", "amenazas", "disparo", "herido", "violencia"]
USER_AGENT = "SenorSharbis/0.2 (public-interest territorial research)"

EMERGENCY_KEYWORDS = {
    "incendios": ["incendio", "incendios", "humo", "foco de calor", "fuego forestal", "fuego rural", "bomberos"],
    "inundaciones": ["inundacion", "inundaciones", "crecida", "desborde", "anegamiento", "inundado"],
    "meteorologia_severa": ["alerta meteorologica", "temporal", "tormenta", "granizo", "rafaga", "viento extremo", "ola de calor", "ola de frio", "helada", "nevadas", "lluvia intensa"],
    "servicios_criticos": ["corte de luz", "corte de agua", "corte de gas", "corte de energia", "corte electrico", "apagon", "sin energia", "sin suministro", "sin agua", "sin conectividad", "caida de telecomunicaciones", "corte de ruta", "ruta intransitable"],
    "incidentes_industriales": ["derrame", "fuga de gas", "explosion", "incidente industrial", "sustancia peligrosa", "contaminacion del agua"],
    "salud_publica": ["brote", "epidemia", "alerta sanitaria", "alerta epidemiologica", "intoxicacion masiva", "mortandad animal", "emergencia sanitaria"],
    "incidentes_viales": ["accidente", "choque", "colision", "vuelco", "ruta cortada", "corte de ruta", "derrumbe", "colapso estructural"],
    "riesgo_agroambiental": ["sequia", "deficit hidrico", "plaga", "helada tardia", "perdida de cosecha"],\n    "riesgo_geologico": ["sismo", "terremoto", "deslizamiento"],\n    "ciberincidentes": ["ciberataque", "ransomware", "filtracion de datos", "caida de sistema", "indisponibilidad de plataforma"]
}

def classify_emergency(text: str) -> list[str]:
    normalized = unicodedata.normalize("NFKD", clean_text(text))
    normalized = "".join(char for char in normalized if not unicodedata.combining(char)).lower()
    return [tag for tag, words in EMERGENCY_KEYWORDS.items() if any(re.search(r"\b" + re.escape(word) + r"\b", normalized) for word in words)]

def is_emergency_content(text: str) -> bool:
    return bool(classify_emergency(text))

KEYWORDS = {
    "produccion_rural": ["productor", "productores", "chacra", "agricultura", "riego", "cosecha", "hortaliza", "fruticultura", "manzana", "pera", "pelon", "alimento", "alimentos", "sala de elaboracion", "bodega", "bodegas"],
    "servicios_movilidad": ["transporte", "colectivo", "movilidad", "camino", "pavimentacion", "asfalto", "conectividad", "internet", "agua", "gas", "energia", "electricidad", "cloaca", "residuo", "riego"],
    "vivienda_territorio": ["vivienda", "viviendas", "lote", "lotes", "barrio", "urbanizacion", "obra", "obras", "infraestructura", "crecimiento", "servicio publico"],
    "turismo_cultura": ["turismo", "festival", "feria", "evento", "circuito", "visitante", "patrimonio", "aves", "dique", "recreacion", "avistaje", "kayak", "pesca deportiva", "agenda cultural", "centro cultural", "biblioteca", "museo", "vino", "vinos", "vinedo", "vinedos", "gastronomia", "musica", "artesania"],
    "educacion_empleo": ["escuela", "epet", "cpem", "educacion", "formacion", "capacitacion", "empleo", "estudiante", "robotica", "aula", "tecnologia educativa"],
    "salud_comunidad": ["hospital", "salud", "centro de dia", "centro de salud", "salud mental", "discapacidad", "accesibilidad"],
    "deporte_organizacion": ["deporte", "club", "cef", "gimnasio", "centro deportivo", "cooperativa", "camara"],
    "gestion_digital": ["digital", "tramite", "plataforma", "aplicacion", "software", "inteligencia artificial", "sanpi"],
    "ambiente_riesgos": ["clima", "viento", "lluvia", "helada", "heladas", "incendio", "sequia", "ambiente", "biodiversidad", "fauna", "flora", "residuos", "contaminacion"],
    "economia_microempresas": ["lavadero", "lavanderia", "textil", "indumentaria", "proveedor", "microempresa", "emprendimiento", "cotizacion", "orden de trabajo", "pedido", "entrega", "comercio", "empresa local"]
}

def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def clean_text(value: str) -> str:
    value = unescape(re.sub(r"<[^>]+>", " ", value or ""))
    return re.sub(r"\s+", " ", value).strip()

def normalize_url(value: str) -> str:
    """Remove tracking query and fragment for a stable fingerprint."""
    try:
        parts = urlsplit(value.strip())
        return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), parts.path.rstrip("/"), "", ""))
    except Exception:
        return value.strip()

def parse_pubdate(value: str):
    try:
        parsed = email.utils.parsedate_to_datetime(value)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed.astimezone(timezone.utc)
    except (TypeError, ValueError, OverflowError):
        return None

def is_recent_pubdate(value: str, now=None) -> bool:
    parsed = parse_pubdate(value)
    if parsed is None:
        return True
    reference = now or datetime.now(timezone.utc)
    return parsed >= reference - timedelta(days=RECENCY_DAYS)

def is_excluded_content(text: str) -> bool:
    normalized = unicodedata.normalize("NFKD", clean_text(text))
    normalized = "".join(char for char in normalized if not unicodedata.combining(char)).lower()
    return any(term in normalized for term in EXCLUDED_TERMS)

def locality_match(text: str) -> str:
    normalized = unicodedata.normalize("NFKD", clean_text(text))
    normalized = "".join(char for char in normalized if not unicodedata.combining(char)).lower()
    if "san patricio del chanar" in normalized:
        return "confirmada_en_texto"
    if re.search(r"\bchanar\b", normalized):
        return "posible_referencia"
    return "sin_mencion_local_clara"

def classify(text: str) -> list[str]:
    normalized = unicodedata.normalize("NFKD", clean_text(text))
    normalized = "".join(char for char in normalized if not unicodedata.combining(char)).lower()
    tags = [tag for tag, words in KEYWORDS.items() if any(re.search(r"\b" + re.escape(word) + r"\b", normalized) for word in words)]
    if is_emergency_content(normalized):
        tags.append("emergencias")
    return tags

def fetch_feed(feed: dict) -> tuple[list[dict], dict]:
    started = time.monotonic()
    result = {
        "feed_id": feed.get("id", "sin_id"),
        "name": feed.get("nombre", "Fuente sin nombre"),
        "status": "error",
        "items": 0,
        "filtered_old": 0,
        "filtered_excluded": 0,
        "elapsed_seconds": 0,
        "error": None
    }
    request = urllib.request.Request(feed["url"], headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=18) as response:
            payload = response.read(2_500_000)
        root = ET.fromstring(payload)
        parsed = []
        for item in root.findall(".//item"):
            title = clean_text(item.findtext("title", ""))
            link = clean_text(item.findtext("link", ""))
            description = clean_text(item.findtext("description", ""))
            pub_date = clean_text(item.findtext("pubDate", ""))
            if not is_recent_pubdate(pub_date):
                result["filtered_old"] += 1
                continue
            source_node = item.find("source")
            publisher = clean_text(source_node.text if source_node is not None else "")
            publisher_home = source_node.attrib.get("url", "") if source_node is not None else ""
            guid = clean_text(item.findtext("guid", "")) or link or title
            if not title or not link:
                continue
            if is_excluded_content(title + " " + description):
                result["filtered_excluded"] += 1
                continue
            stable_url = normalize_url(link)
            fingerprint = hashlib.sha256((stable_url or guid).encode("utf-8")).hexdigest()
            parsed.append({
                "id": fingerprint,
                "feed_id": feed["id"],
                "feed_name": feed.get("nombre", feed["id"]),
                "title": title,
                "url": link,
                "publisher": publisher,
                "publisher_home": publisher_home,
                "summary": description[:1600],
                "published": pub_date,
                "detected_at": now_iso(),
                "tags": classify(title + " " + description),
                "locality_match": locality_match(title + " " + description),
                "status": "senal_requiere_verificacion",
                "source_type": feed.get("tipo", "rss"),
                "source_reliability_initial": feed.get("confiabilidad_inicial", "sin evaluar")
            })
        result.update({"status": "ok", "items": len(parsed)})
        return parsed, result
    except Exception as exc:
        result["error"] = f"{type(exc).__name__}: {exc}"
        return [], result
    finally:
        result["elapsed_seconds"] = round(time.monotonic() - started, 2)

def build_report(config: dict, feed_health: list[dict], found: list[dict], new_items: list[dict], review_items: list[dict], review_count: int, errors: list[dict], stamp: str, opportunities: dict, projects: dict) -> str:
    ok_count = sum(1 for item in feed_health if item["status"] == "ok")
    total = len(feed_health)
    lines = [
        "# SEÑOR SHARBIS — Parte de vigilancia",
        "",
        f"- Ejecución UTC: {stamp}",
        f"- Territorio prioritario: {config.get('localidad_prioritaria', 'No definido')}",
        f"- Fuentes RSS consultadas: {total}",
        f"- Fuentes que respondieron: {ok_count}",
        f"- Fuentes con errores: {len(errors)}",
        f"- Publicaciones recibidas: {len(found)}",
        f"- Señales locales confirmadas en texto: {len(new_items)}",
        f"- Nuevos resultados pendientes de revisión: {len(review_items)}",
        f"- Elementos actualmente en bandeja de revisión: {review_count}",
        f"- Ventana de actualidad: últimos {RECENCY_DAYS} días",
        f"- Publicaciones antiguas omitidas: {sum(item.get('filtered_old', 0) for item in feed_health)}",
        f"- Publicaciones policiales/accidentes excluidas: {sum(item.get('filtered_excluded', 0) for item in feed_health)}",
        "",
        "> La vigilancia descubre publicaciones. No confirma automáticamente hechos, problemas, demanda ni inexistencia de soluciones.",
        ""
    ]
    if errors:
        lines += ["## Fuentes con errores", ""]
        for item in errors:
            lines.append(f"- **{item['name']}** ({item['feed_id']}): {item['error']}")
        lines.append("")
    lines += ["## Estado de fuentes", "", "| Fuente | Estado | Elementos | Antiguos | Excluidos | Segundos |", "|---|---:|---:|---:|---:|---:|"]
    for item in feed_health:
        lines.append(f"| {item['name']} | {item['status']} | {item['items']} | {item.get('filtered_old', 0)} | {item.get('filtered_excluded', 0)} | {item['elapsed_seconds']} |")
    lines.append("")
    if new_items:
        lines += ["## Señales locales confirmadas", ""]
        for item in new_items:
            tags = ", ".join(item["tags"]) if item["tags"] else "sin categoría automática"
            lines += [
                f"### {item['title']}",
                f"- Canal de descubrimiento: {item['feed_name']}",
                f"- Publicador detectado: {item['publisher'] or 'No identificado'}",
                f"- Fecha de publicación: {item['published'] or 'No informada'}",
                f"- Categorías preliminares: {tags}",
                f"- Enlace encontrado: {item['url']}",
                f"- Resumen RSS: {item['summary'] or 'Sin resumen disponible'}",
                ""
            ]
    if review_items:
        lines += ["## Resultados pendientes de revisión", "", "> Incluye resultados sin mención textual inequívoca de la localidad o sin categoría temática útil. No se consideran señales locales confirmadas.", ""]
        for item in review_items[:20]:
            lines += [
                f"- **{item['title']}** — {item.get('publisher') or 'Publicador no identificado'}",
                f"  - Fecha: {item.get('published') or 'No informada'} · Localidad: {item.get('locality_match', 'sin verificar')} · Categorías: {', '.join(item.get('tags', [])) or 'sin categoría'}",
                f"  - Enlace: {item['url']}",
                ""
            ]
    if not new_items and ok_count:
        lines += ["## Sin nuevas señales locales confirmadas", "", "Esto no significa que no existan problemas ni que el territorio esté sin cambios. Revisar resultados pendientes y fuentes primarias.", ""]
    elif not ok_count:
        lines += ["## Vigilancia incompleta", "", "Ninguna fuente RSS respondió correctamente. No interpretar este resultado como ausencia de novedades.", ""]
    lines += [
        "## Evaluación automática preliminar de oportunidades",
        "",
        "> Esta lectura aplica coincidencias temáticas a las señales locales confirmadas. No mide demanda, no valida problemas y no reemplaza entrevistas ni auditoría de soluciones existentes.",
        ""
    ]
    tag_map = {
        "produccion_rural": ["produccion_rural"],
        "servicios_territoriales": ["servicios_movilidad"],
        "infraestructura": ["vivienda_territorio", "servicios_movilidad"],
        "turismo_cultura": ["turismo_cultura"],
        "deporte_cultura": ["deporte_organizacion", "turismo_cultura"],
        "educacion_tecnica": ["educacion_empleo"],
        "servicios_a_empresas": ["economia_microempresas"],
        "servicios_digitales": ["gestion_digital"]
    }
    opportunity_items = opportunities.get("opportunities", [])
    for opportunity in opportunity_items:
        tags = tag_map.get(opportunity.get("domain"), [])
        matches = [item for item in new_items if item.get("locality_match") == "confirmada_en_texto" and any(tag in item.get("tags", []) for tag in tags)]
        lines.append(f"### {opportunity.get('id')} — {opportunity.get('title')}")
        lines.append(f"- Estado de investigación: {opportunity.get('state', 'sin estado')}")
        lines.append(f"- Prioridad de investigación: {opportunity.get('priority_for_research', 'sin definir')}")
        lines.append(f"- Novedades nuevas relacionadas por tema: {len(matches)}")
        if matches:
            for match in matches[:5]:
                lines.append(f"  - {match['title']} ({match['url']})")
        else:
            lines.append("- No se detectaron novedades nuevas relacionadas en esta ejecución; esto no descarta la oportunidad.")
        lines.append(f"- Próxima validación: {opportunity.get('next_step', 'Definir próximo paso')}")
        lines.append("")
    project_items = projects.get("projects", [])
    if project_items:
        lines += ["## Proyectos locales bajo seguimiento documental", ""]
        for project in project_items:
            lines.append(f"- **{project.get('name')}** — etapa registrada: {project.get('stage')}; última referencia: {project.get('progress_date', 'sin fecha')}.")
            lines.append(f"  - Verificación pendiente: {project.get('next_check', 'Revisar fuente original')}")
        lines.append("")
    lines += [
        "## Próximo paso de investigación",
        "",
        "1. Abrir la publicación original y verificar quién la emitió.",
        "2. Registrar fecha del hecho y fecha de publicación por separado.",
        "3. Identificar el ámbito geográfico exacto.",
        "4. Contrastar con documento oficial, estadística o actor directo.",
        "5. Investigar qué proceso concreto podría mejorarse y qué soluciones ya existen.",
        ""
    ]
    return "\n".join(lines)

def main() -> None:
    config = json.loads(SOURCES.read_text(encoding="utf-8"))
    old = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {"items": []}
    archive = json.loads(ARCHIVE.read_text(encoding="utf-8")) if ARCHIVE.exists() else {"items": []}
    review = json.loads(REVIEW.read_text(encoding="utf-8")) if REVIEW.exists() else {"items": []}
    archived_by_id = {}
    archive_items = archive.get("items", [])
    archived_by_id = {}
    for item in archive_items:
        text_blob = item.get("title", "") + " " + item.get("summary", "")
        item["locality_match"] = locality_match(text_blob)
        item["tags"] = classify(text_blob)
        if (not is_excluded_content(text_blob) or is_emergency_content(text_blob)) and item["locality_match"] == "confirmada_en_texto" and item["tags"] and item.get("id"):
            archived_by_id[item["id"]] = item
    archive_cleaned = len(archived_by_id) != len(archive_items)

    active_old = []
    review_by_id = {}
    moved_to_archive = []
    moved_to_review = []
    excluded_pruned = False
    for item in old.get("items", []):
        text_blob = item.get("title", "") + " " + item.get("summary", "")
        item["tags"] = classify(text_blob)
        item["locality_match"] = locality_match(text_blob)
        if is_excluded_content(text_blob) and not is_emergency_content(text_blob):
            excluded_pruned = True
            continue
        if is_recent_pubdate(item.get("published", "")):
            if item["locality_match"] == "confirmada_en_texto" and item["tags"]:
                active_old.append(item)
            elif item.get("id"):
                review_by_id[item["id"]] = item
                moved_to_review.append(item)
        elif item["locality_match"] == "confirmada_en_texto" and item.get("tags") and item.get("id"):
            archived_by_id[item["id"]] = item
            moved_to_archive.append(item)

    review_pruned = False
    for item in review.get("items", []):
        text_blob = item.get("title", "") + " " + item.get("summary", "")
        item["tags"] = classify(text_blob)
        item["locality_match"] = locality_match(text_blob)
        if (is_excluded_content(text_blob) and not is_emergency_content(text_blob)) or not is_recent_pubdate(item.get("published", "")) or (item["locality_match"] == "confirmada_en_texto" and item.get("tags")):
            review_pruned = True
        elif item.get("id"):
            review_by_id[item["id"]] = item
    known_local = {item.get("id") for item in active_old}
    known_local.update(archived_by_id.keys())
    known_review = set(review_by_id.keys())
    found: list[dict] = []
    feed_health: list[dict] = []
    feeds = config.get("feeds", [])
    # Consultar canales en paralelo: evita que un RSS lento consuma todo el intervalo.
    with ThreadPoolExecutor(max_workers=min(8, max(1, len(feeds)))) as pool:
        results = list(pool.map(fetch_feed, feeds))
    for items, health in results:
        found.extend(items)
        feed_health.append(health)

    # De-duplicate items across feeds by normalized URL hash.
    unique = {}
    for item in found:
        unique.setdefault(item["id"], item)
    found = list(unique.values())
    new_items = [item for item in found if item["id"] not in known_local and item.get("locality_match") == "confirmada_en_texto" and item.get("tags")]
    new_review_items = [item for item in found if item["id"] not in known_local and item["id"] not in known_review and (item.get("locality_match") != "confirmada_en_texto" or not item.get("tags"))]
    combined_by_id = {item.get("id"): item for item in active_old if item.get("id")}
    for item in new_items:
        combined_by_id[item["id"]] = item
        review_by_id.pop(item["id"], None)
    for item in new_review_items:
        review_by_id[item["id"]] = item
    combined = sorted(combined_by_id.values(), key=lambda x: x.get("detected_at", ""), reverse=True)[:MAX_HISTORY]
    stamp = now_iso()
    errors = [item for item in feed_health if item["status"] != "ok"]
    opportunities = json.loads(OPPORTUNITIES.read_text(encoding="utf-8")) if OPPORTUNITIES.exists() else {"opportunities": []}
    projects = json.loads(PROJECTS.read_text(encoding="utf-8")) if PROJECTS.exists() else {"projects": []}

    RUN_REPORT.parent.mkdir(parents=True, exist_ok=True)
    report = build_report(config, feed_health, found, new_items, new_review_items, len(review_by_id), errors, stamp, opportunities, projects)
    RUN_REPORT.write_text(report, encoding="utf-8")

    # Keep active signals recent; move older records to a separate historical archive.
    if new_items or new_review_items or moved_to_archive or moved_to_review or archive_cleaned or review_pruned or excluded_pruned:
        STATE.parent.mkdir(parents=True, exist_ok=True)
        STATE.write_text(json.dumps({
            "schema_version": 2,
            "updated_at": stamp,
            "count": len(combined),
            "items": combined
        }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if moved_to_archive or archive_cleaned:
            archived = sorted(archived_by_id.values(), key=lambda x: parse_pubdate(x.get("published", "")) or datetime.min.replace(tzinfo=timezone.utc), reverse=True)[:MAX_ARCHIVE]
            ARCHIVE.write_text(json.dumps({
                "schema_version": 1,
                "updated_at": stamp,
                "count": len(archived),
                "items": archived
            }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if new_review_items or moved_to_review or review_pruned or new_items:
            review_items_sorted = sorted(review_by_id.values(), key=lambda x: x.get("detected_at", ""), reverse=True)[:MAX_HISTORY]
            REVIEW.write_text(json.dumps({
                "schema_version": 1,
                "updated_at": stamp,
                "count": len(review_items_sorted),
                "items": review_items_sorted
            }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        LATEST.write_text(report, encoding="utf-8")

    print(f"SHARBIS: {len(new_items)} señales locales confirmadas; {len(new_review_items)} resultados por verificar; {len(errors)}/{len(feed_health)} fuentes con error.")
    for error in errors:
        print(f"FUENTE ERROR [{error['feed_id']}]: {error['error']}")

if __name__ == "__main__":
    main()

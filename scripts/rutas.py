#!/usr/bin/env python3
"""Obtiene el parte público de rutas de la DPV Neuquén.

El parte es una publicación oficial con fecha propia. La consulta no transforma
cartografía en transitabilidad y conserva los datos como no vigentes si falla.
"""
from __future__ import annotations

import json
import re
import time
import urllib.request
from datetime import datetime, timezone, timedelta
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "rutas-neuquen.json"
URL = "https://w2.dpvneuquen.gov.ar/ultimoparte.php"
USER_AGENT = "SenorSharbis/1.0 (public-interest route-status research)"
RELEVANT_ROUTES = {"7", "8", "17"}


class TableParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows = []
        self.row = None
        self.cell = None
        self.parts = []

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        if tag == "tr":
            self.row = []
        elif tag in {"td", "th"} and self.row is not None:
            self.cell = tag
            self.parts = []

    def handle_data(self, data):
        if self.cell is not None and data.strip():
            self.parts.append(data.strip())

    def handle_endtag(self, tag):
        tag = tag.lower()
        if tag in {"td", "th"} and self.cell is not None and self.row is not None:
            self.row.append(" ".join(self.parts).strip())
            self.cell = None
            self.parts = []
        elif tag == "tr" and self.row is not None:
            if self.row:
                self.rows.append(self.row)
            self.row = None


def clean(value):
    return re.sub(r"\s+", " ", str(value or "")).strip()


def route_number(value):
    match = re.search(r"\d+", clean(value))
    return str(int(match.group(0))) if match else ""


def extract_part_date(text):
    patterns = [
        r"Última\s+Actualización\s*:\s*(\d{1,2}/\d{1,2}/\d{4})\s*[-·]?\s*(\d{1,2}:\d{2})?",
        r"Información\s+Actualizada\s+a\s+las\s+(\d{1,2}:\d{2})\s*hs?\.?\s*del\s*(\d{1,2}/\d{1,2}/\d{4})"
    ]
    for index, pattern in enumerate(patterns):
        match = re.search(pattern, text, re.IGNORECASE)
        if not match:
            continue
        if index == 0:
            date, clock = match.group(1), match.group(2) or ""
        else:
            clock, date = match.group(1), match.group(2)
        try:
            day, month, year = [int(x) for x in date.split("/")]
            hour, minute = [int(x) for x in clock.split(":")] if clock else [0, 0]
            return datetime(year, month, day, hour, minute, tzinfo=timezone(timedelta(hours=-3))).isoformat(timespec="minutes")
        except (ValueError, TypeError):
            return date + (" " + clock if clock else "")
    return None


def parse_routes(html):
    parser = TableParser()
    parser.feed(html)
    rows = parser.rows
    result = []
    header_index = None
    header = []
    for index, row in enumerate(rows):
        lowered = [clean(x).casefold() for x in row]
        if any("ruta" in x for x in lowered) and any("tramo" in x for x in lowered):
            header_index = index
            header = lowered
            break

    for row in rows[(header_index + 1 if header_index is not None else 0):]:
        cells = [clean(x) for x in row]
        if len(cells) < 4:
            continue
        if header:
            def pick(*terms, fallback=None):
                for term in terms:
                    for idx, name in enumerate(header):
                        if term in name and idx < len(cells):
                            return cells[idx]
                return cells[fallback] if fallback is not None and fallback < len(cells) else ""
            route = pick("ruta", fallback=0)
            segment = pick("tramo", fallback=1)
            state = pick("transitabilidad", "estado", fallback=2)
            surface = pick("calzada", "tipo", fallback=3)
            km = pick("long.", "km", fallback=4)
            notes = pick("observaciones", fallback=5)
        else:
            route, segment, state, surface = cells[:4]
            km = cells[4] if len(cells) > 4 else ""
            notes = cells[5] if len(cells) > 5 else ""
        number = route_number(route)
        if number not in RELEVANT_ROUTES:
            continue
        result.append({
            "route": "RP " + number,
            "route_number": number,
            "segment": segment,
            "official_status": state,
            "surface": surface,
            "length_km": km,
            "observations": notes,
            "local_relevance": "corredor_regional_a_verificar_en_tramo" if number in {"7", "8"} else "contexto_regional_no_local",
            "source_url": URL
        })
    # De-duplicate repeated rows without losing different route segments.
    unique = {}
    for item in result:
        unique[(item["route_number"], item["segment"], item["official_status"])] = item
    return list(unique.values())


def fetch_page():
    request = urllib.request.Request(URL, headers={"User-Agent": USER_AGENT, "Accept": "text/html"})
    with urllib.request.urlopen(request, timeout=10) as response:
        content = response.read(3 * 1024 * 1024 + 1)
        if len(content) > 3 * 1024 * 1024:
            raise ValueError("El parte excede el límite de lectura de 3 MB.")
        return content.decode("utf-8", errors="replace")


def main():
    now = datetime.now(timezone.utc)
    previous = {}
    try:
        previous = json.loads(OUTPUT.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        pass

    result = {
        "schema_version": 1,
        "provider": "Dirección Provincial de Vialidad del Neuquén",
        "source_url": URL,
        "retrieved_at": now.isoformat(timespec="seconds"),
        "part_date": None,
        "status": "unavailable",
        "items": [],
        "note": "El parte diario es una fuente oficial provincial. Verificar siempre fecha, ruta y tramo; no inferir el estado de accesos o calles no listados."
    }
    try:
        html = fetch_page()
        text = clean(re.sub(r"<[^>]+>", " ", html))
        items = parse_routes(html)
        if not items:
            raise ValueError("La página respondió, pero no se pudo interpretar una tabla de rutas.")
        part_date = extract_part_date(text)
        result.update({
            "status": "ok" if part_date else "ok_unstamped",
            "part_date": part_date,
            "items": items
        })
    except Exception as exc:
        result.update({
            "status": "stale" if previous.get("items") else "unavailable",
            "part_date": previous.get("part_date"),
            "items": previous.get("items", []),
            "previous_retrieved_at": previous.get("retrieved_at"),
            "error": f"{type(exc).__name__}: {exc}"[:260],
            "note": "No se pudo consultar el parte en esta ejecución. Los registros conservados son anteriores y no deben presentarse como estado actual."
        })
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("SHARBIS rutas:", result["status"], "registros relevantes:", len(result["items"]), "parte:", result["part_date"] or "sin fecha")


if __name__ == "__main__":
    main()

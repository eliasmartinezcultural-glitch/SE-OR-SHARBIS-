#!/usr/bin/env python3
"""Valida integridad referencial y campos mínimos de la base SHARBIS."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'

def load(name, default=None):
    path = DATA / name
    if not path.exists():
        if default is not None: return default
        raise ValueError(f'Falta archivo requerido: {name}')
    return json.loads(path.read_text(encoding='utf-8'))

def unique_ids(records, label):
    ids = [x.get('id') for x in records]
    if None in ids: raise ValueError(f'{label}: registro sin id')
    if len(ids) != len(set(ids)): raise ValueError(f'{label}: identificadores duplicados')
    return set(ids)

def main():
    sources_data = load('fuentes.json')
    docs = sources_data.get('fuentes_documentales', [])
    feeds = sources_data.get('feeds', [])
    source_ids = unique_ids(docs, 'fuentes_documentales') | unique_ids(feeds, 'feeds')
    territory = load('territorio.json').get('facts', [])
    fact_ids = unique_ids(territory, 'hechos territoriales')
    projects = load('proyectos.json').get('projects', [])
    project_ids = unique_ids(projects, 'proyectos')
    indicators = load('indicadores.json').get('indicators', [])
    unique_ids(indicators, 'indicadores')
    opportunities = load('oportunidades.json').get('opportunities', [])
    opportunity_ids = unique_ids(opportunities, 'oportunidades')
    institutions = load('instituciones.json', {'records': []}).get('records', [])
    zones = load('zonas.json', {'zones': []}).get('zones', [])
    businesses = load('empresas-emprendimientos.json', {'records': []}).get('records', [])
    sectors = load('sectores-economicos.json', {'sectors': []}).get('sectors', [])
    tasks = load('agenda-investigacion.json', {'tasks': []}).get('tasks', [])
    errors = []
    for fact in territory:
        if fact.get('source_id') not in source_ids: errors.append(f"{fact.get('id')}: fuente inexistente")
        for field in ('claim', 'source_date', 'confidence', 'limits'):
            if not fact.get(field): errors.append(f"{fact.get('id')}: falta {field}")
    for collection, label in ((projects, 'proyecto'), (indicators, 'indicador'), (institutions, 'institución'), (zones, 'zona')):
        for item in collection:
            source_id = item.get('source_id') or item.get('seed_source')
            if source_id and source_id not in source_ids: errors.append(f"{item.get('id')}: fuente inexistente ({label})")
    for business in businesses:
        for source_id in business.get('source_ids', []):
            if source_id not in source_ids: errors.append(f"{business.get('id')}: fuente inexistente ({source_id})")
        for fact_id in business.get('facts', []):
            if fact_id not in fact_ids: errors.append(f"{business.get('id')}: hecho inexistente ({fact_id})")
    for opportunity in opportunities:
        for evidence in opportunity.get('evidence', []):
            if evidence.get('fact_id') not in fact_ids: errors.append(f"{opportunity.get('id')}: hecho inexistente ({evidence.get('fact_id')})")
    for sector in sectors:
        for fact_id in sector.get('evidence', []):
            if fact_id not in fact_ids: errors.append(f"{sector.get('id')}: hecho inexistente ({fact_id})")
    valid_dependencies = source_ids | fact_ids | project_ids | opportunity_ids
    for task in tasks:
        for dependency in task.get('depends_on', []):
            if dependency not in valid_dependencies and not (ROOT / dependency).exists() and not (ROOT / 'docs' / dependency).exists(): errors.append(f"{task.get('id')}: dependencia inexistente ({dependency})")
    if errors:
        raise SystemExit('VALIDACIÓN FALLIDA:\\n- ' + '\\n- '.join(errors))
    print(f'BASE OK: {len(feeds)} canales RSS; {len(docs)} fuentes documentales; {len(territory)} hechos; {len(projects)} proyectos; {len(indicators)} indicadores; {len(opportunities)} oportunidades; {len(businesses)} actores productivos; {len(tasks)} tareas.')

if __name__ == '__main__':
    main()

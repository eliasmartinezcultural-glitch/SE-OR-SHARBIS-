# SHARBIS · Mapa de inteligencia geográfica

## Objetivo
Relacionar observaciones ambientales, hidrológicas, satelitales y viales con elementos territoriales de San Patricio del Chañar. El mapa es una herramienta de análisis y no un sistema oficial de emergencias.

## Fuentes y alcance

- **Meteorología:** API pública del Servicio Meteorológico Nacional. El proceso descarga observaciones de estaciones y conserva las estaciones de Neuquén dentro de 150 km del centro de referencia. Una estación distante no representa las condiciones exactas del pueblo. La API publica pronóstico por localidad, pero solo se muestra un pronóstico local si la respuesta identifica una localidad coincidente.
- **Hidrología:** estación AIC Compensador El Chañar. Se consulta su ficha pública y se extraen altura y caudal medio diario cuando el sitio los publica. Los promedios diarios no son telemetría instantánea ni umbrales de inundación.
- **Satélite:** capa WMS de CONAE para focos de calor VIIRS de las últimas 24 horas. Una detección térmica no confirma por sí sola un incendio. El WMS se solicita desde el navegador y puede fallar por disponibilidad/CORS del proveedor.
- **Vialidad:** red de calles y caminos de OpenStreetMap mediante Overpass, a demanda. Es cartografía colaborativa; no acredita estado, corte, seguridad ni transitabilidad. El mapa base IGN/Argenmap aporta contexto cartográfico.
- **Exposición:** inventario local de instituciones y referencias territoriales. Sus ubicaciones no se dibujan hasta validar coordenadas y límites. No se estiman personas, viviendas, establecimientos ni servicios expuestos sin geometrías confiables.

## Referencias geográficas
- Centro de gobierno local: -38.625782, -68.298646, ficha de Gobiernos Locales de Obras Públicas de la Nación.
- Estación Compensador El Chañar: -38.599587, -68.389558, listado de estaciones AIC.

## Método de exposición
Una vez incorporadas capas oficiales, cada evento deberá intersectarse con:
1. polígonos administrativos y barrios validados;
2. puntos públicos de salud, educación, bomberos y servicios;
3. red vial y puentes;
4. áreas productivas, canales, captaciones y equipamiento;
5. población y viviendas agregadas por unidad censal, nunca datos personales.

Cada resultado informará geometría, fuente, fecha, escala, método espacial, distancia o intersección, vigencia y confianza. No se debe inferir población expuesta por proximidad simple ni convertir una alerta regional en afectación local.

## Límites operativos
- GitHub Actions se ejecuta de manera programada, no como servicio de misión crítica.
- Las fuentes pueden publicar con demoras, cambiar sus formatos o quedar fuera de servicio.
- La ausencia de datos no significa ausencia de amenaza.
- Las señales y análisis no emiten alertas, órdenes, rutas de evacuación ni despacho de recursos.
- Para uso operativo se requieren validación territorial, convenios de datos, responsables humanos y coordinación con autoridades competentes.

## Fuentes originales
- SMN: https://ws.smn.gob.ar/map_items/weather
- Documentación API SMN: https://smn.argentina.apidocs.ar/
- AIC estaciones: https://www.aic.gob.ar/sitio/estaciones
- AIC Compensador El Chañar: https://www.aic.gob.ar/sitio/estaciones-detalle?a=37&z=1840266588
- CONAE catálogo WMS/WFS: https://catalogos.conae.gov.ar/catalogo/catalogoGeoServiciosOGC.html
- IGN geoservicios: https://www.ign.gob.ar/NuestrasActividades/InformacionGeoespacial/ServiciosOGC
- Geovisor provincial Neuquén: https://www.estadisticaneuquen.gob.ar/apps/visor/
- Rutas nacionales GeoJSON: https://datos.transporte.gob.ar/dataset/rutas-nacionales
- OSM Overpass: https://overpass-api.de/

# SHARBIS · Fuentes, casos de referencia y capacidades emergentes

Fecha de incorporación: 12 de diciembre de 2026.

## Fuentes incorporadas

Se creó un catálogo de 27 portales y referencias técnicas, agrupados en:
- gobierno local, datos abiertos y boletines oficiales;
- estadísticas, planificación y geoinformación;
- meteorología, hidrología, rutas y servicios;
- manejo del fuego, satélites y focos de calor;
- producción rural, sanidad agroalimentaria y salud pública;
- gestión integral del riesgo, centros de operaciones e inteligencia de fuentes abiertas.

El inventario está en `data/fuentes-especializadas.json`. Las cuatro nuevas consultas RSS de descubrimiento se incorporaron a `data/fuentes.json`.

## Casos documentados

### Río Negro · Alerthor
El Gobierno de Río Negro informó una integración de focos de calor satelitales y alertas geolocalizadas a municipios y cuarteles. Lección: la señal debe llegar a un responsable operativo definido y combinarse con protocolos existentes.
Fuente: https://rionegro.gov.ar/articulo/47330/rio-negro-cuenta-con-el-primer-sistema-de-alerta-automatica-de-incendios

### Viña del Mar · detección temprana
La municipalidad informó una alerta efectiva con cámaras e IA, verificación humana y coordinación con Bomberos y CONAF. Lección: la IA detecta; la central verifica; los organismos competentes responden.
Fuente: https://www.munivina.cl/noticias/sistema-de-deteccion-temprana-automatica-de-incendios-forestales-en-vina-del-mar-demuestra-su-eficacia/

### CONAF · Lago Peñuelas
Piloto con sensores ambientales, cámaras visibles/infrarrojas y comunicaciones satelitales. Lección: combinar fuentes distintas y mantener conectividad redundante para zonas remotas.
Fuente: https://www.conaf.cl/implementan-nueva-tecnologia-para-detectar-incendios-en-reserva-nacional-lago-penuelas/

### UNDRR · acción anticipatoria comunitaria
Casos en Filipinas, Bangladesh y Ecuador muestran la importancia de cartografía participativa, alertas localizadas y métodos manuales en zonas con baja conectividad.
Fuente: https://www.undrr.org/resource/case-study/community-led-approaches-anticipatory-action

### OMS · EIOS
Ejemplo de agrupamiento de publicaciones, detección de anomalías, seguimiento de eventos y trazabilidad a la fuente original.
Fuente: https://www.who.int/initiatives/eios/eios-collaboration

### FEMA · centros de operaciones
Guía all-hazards sobre coordinación, comunicaciones, información, geodatos, recursos y continuidad.
Fuente: https://www.fema.gov/sites/default/files/documents/fema_eoc-quick-reference-guide.pdf

## Criterios de implementación

1. Una publicación no es un hecho confirmado.
2. Un foco satelital no es automáticamente un incendio confirmado.
3. Una alerta meteorológica no equivale a un impacto local.
4. Los artículos duplicados no son corroboraciones independientes.
5. La falta de datos no prueba ausencia de riesgo.
6. Los datos vencidos deben mostrarse como vencidos, no como actuales.
7. Las señales de emergencia se priorizan para revisión, nunca para emitir órdenes.
8. Lo que no encaja en categorías conocidas se conserva como evento local no clasificado.

## Límites actuales

El monitor programado consulta RSS públicos; no dispone de acceso directo a SINAME si está restringido, ni de sensores propios, cámaras, despacho, radio de emergencias o telemetría municipal. Los ciclos de GitHub Actions pueden retrasarse y no equivalen a un SLA de 15 minutos. El sistema no es una plataforma de misión crítica.

Para el siguiente nivel se necesitan acuerdos de acceso a datos, integración validada de APIs (SMN/AIC/DPV/CONAE), mapas base locales, responsables de validación, protocolos acordados y pruebas de continuidad sin Internet.

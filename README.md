# SEÑOR SHARBIS
### Mano derecha digital de Elías Martínez · Universo Ocarina

**Misión:** investigar San Patricio del Chañar de forma continua, detectar necesidades y procesos mejorables, estudiar soluciones existentes en otras localidades y producir informes verificables sobre oportunidades de software.

SEÑOR SHARBIS no es un chatbot municipal ni un agregador de noticias. Es un observatorio de oportunidades tecnológicas con prioridad local.

## Principios
1. Evidencia antes que ocurrencia.
2. Una noticia no demuestra una necesidad.
3. No afirmar que una solución no existe sin buscar y documentar.
4. Diferenciar hechos, indicios, hipótesis y recomendaciones.
5. Priorizar problemas concretos, población afectada y utilidad demostrable.
6. No duplicar servicios digitales existentes: SANPI es una herramienta municipal ya documentada.
7. No publicar datos personales, sensibles o privados.
8. Toda ficha debe incluir fuente, fecha, confiabilidad, límites y próximo paso de validación.

## Primera automatización
GitHub Actions ejecuta un monitor de fuentes públicas cada 15 minutos. El monitor consulta canales RSS de noticias, detecta elementos nuevos, clasifica señales mediante reglas y genera un parte de ejecución. Los hallazgos nuevos se guardan en el repositorio; los partes de cada ejecución se conservan como artefactos de Actions.

**Importante:** el monitor inicial es una vigilancia automatizada basada en reglas. No es todavía un agente de IA que comprende toda la web ni confirma por sí mismo la existencia de demanda. Las oportunidades deben validarse con personas y fuentes primarias.

## Estructura
- `docs/diagnostico-inicial.md`: contexto territorial y líneas de investigación.
- `data/fuentes.json`: registro de fuentes y consultas monitoreadas.
- `data/observaciones.json`: novedades detectadas.
- `scripts/monitor.py`: monitor RSS, deduplicación y clasificación inicial.
- `.github/workflows/sharbis-15m.yml`: ejecución programada.
- `reports/ultimo-informe.md`: último informe con novedades confirmadas como señales, no como demandas probadas.

## Frecuencia
- Vigilancia: cada 15 minutos.
- Informe: cada ejecución produce un parte descargable; solo se actualiza el registro permanente cuando hay novedades.
- Análisis profundo: siguiente etapa, una vez comprobada la estabilidad del monitor y ampliada la biblioteca documental.

## Privacidad y costos
Este repositorio es público. Solo debe almacenar información pública y resultados de investigación no sensibles. No guardar claves, tokens, datos personales ni información confidencial. GitHub Actions puede tener límites de uso y los horarios programados pueden retrasarse.

## Autoría
Un desarrollo de Universo Ocarina · Elías Martínez.

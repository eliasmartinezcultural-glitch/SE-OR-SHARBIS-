# SEÑOR SHARBIS
### Mano derecha digital de Elías Martínez · Universo Ocarina

**Misión:** investigar San Patricio del Chañar de forma continua, detectar necesidades y procesos mejorables, estudiar soluciones existentes y producir informes verificables sobre oportunidades tecnológicas.

SHARBIS es un observatorio de inteligencia territorial y oportunidades de software. No es un chatbot municipal ni un simple agregador de noticias.

## Casa del agente
La página raíz es la experiencia conversacional de SEÑOR SHARBIS. El observatorio territorial se conserva en `observatorio.html`.
- `index.html`: casa del agente y espacio principal de conversación.
- `sharbis-home.css`: diseño de la experiencia conversacional.
- `sharbis-home.js`: estados de carga, inicio de sesión y eventos del agente.

El inicio de una sesión se produce mediante un gesto explícito del usuario para respetar los permisos de micrófono del navegador. El widget no simula una conversación ni declara una sesión activa antes de recibir el evento correspondiente.

## Observatorio territorial
El tablero web se encuentra en `observatorio.html`:
- `index.html`: interfaz principal.
- `sharbis.css`: diseño adaptable a móvil y escritorio.
- `sharbis.js`: consulta datos públicos del repositorio y el historial de GitHub Actions.

Para publicarlo con GitHub Pages: **Settings → Pages → Deploy from a branch → main → /(root)**. La URL esperada será `https://eliasmartinezcultural-glitch.github.io/SE-OR-SHARBIS-/` una vez habilitado el servicio.

## Base de conocimiento
- `data/fuentes.json`: registro de fuentes y consultas RSS.
- `data/territorio.json`: hechos territoriales documentados, fecha, fuente, confianza y límites.
- `data/instituciones.json`: inventario institucional semilla; requiere verificación actual.
- `data/oportunidades.json`: ocho líneas de investigación con evidencias, riesgos, preguntas y próximos pasos.
- `data/observaciones.json`: señales locales con mención textual inequívoca y categoría útil.
- `data/observaciones-por-verificar.json`: resultados con localidad ambigua o sin clasificación temática.
- `data/observaciones-historicas.json`: archivo separado de señales locales antiguas.
- `data/indicadores.json`: indicadores censales y regionales con alcance geográfico explícito.
- `data/proyectos.json`: obras y proyectos locales con etapa, fecha y próximo control.
- `data/zonas.json`: referencias territoriales nombradas, sin pretender ser un mapa o catastro oficial.
- `data/empresas-emprendimientos.json`: actores productivos locales documentados y preguntas de investigación.
- `data/sectores-economicos.json`: mapa de sectores y líneas de investigación económica.
- `data/areas-investigacion.json`: 16 dominios de investigación territorial.
- `data/modelo-evaluacion.json`: matriz multidimensional de evidencia, problema, alternativas, usuarios, economía, tecnología e impacto.
- `data/analitica.json`: métricas descriptivas y gráficos generados por el motor.
- `data/series-historicas.json`: snapshots diarios de evolución del inventario.
- `data/agenda-investigacion.json`: tareas priorizadas para profundizar la investigación.
- `scripts/analizar.py`: motor de análisis descriptivo, series temporales e inventario.
- `scripts/validar_datos.py`: control de integridad referencial antes de cada vigilancia.
- `data/validaciones.json`: estructura para registrar resultados agregados de validación, sin datos personales.

## Asistente conversacional de voz

La interfaz incorpora el widget oficial de ElevenLabs Agents y un módulo de diagnóstico del navegador:
- `sharbis-voice.js`: disponibilidad del componente, conectividad local y reintento de carga.
- `docs/integracion-elevenlabs.md`: arquitectura, configuración de seguridad, límites actuales y pruebas de aceptación.

**Importante:** la conversación de voz no recibe automáticamente los datos dinámicos del tablero. Para habilitar consultas sobre mediciones, eventos o ejecuciones se deben crear herramientas de lectura con un backend seguro. No publicar API Keys ni tokens en GitHub Pages.

## Evolución del asistente conversacional

- `docs/identidad-sonora-y-prompt-sharbis.md`: identidad de voz elegida, prompt para Voice Design, texto de prueba y ajustes iniciales.
- `docs/arquitectura-asistente-conversacional-v2.md`: arquitectura funcional, inventario real de datos, herramientas propuestas, reglas de evidencia, seguridad y etapas de implementación.

**Estado:** la identidad y la arquitectura están documentadas. La voz todavía debe seleccionarse en ElevenLabs y las herramientas aún no están conectadas. No afirmar que el agente consulta clima, rutas, efemérides o noticias en vivo hasta completar y probar esas integraciones.

## Investigación y método
- `reports/investigacion-base-2026-12-11.md`: investigación documental inicial ampliada.
- `docs/diagnostico-inicial.md`: diagnóstico preliminar y preguntas de investigación.
- `docs/inventario-institucional-historico-2021.md`: actores e instituciones citados en un documento técnico de 2021; no es un directorio vigente.
- `docs/metodologia-y-modelo-de-datos.md`: jerarquía de fuentes, estados de evidencia y modelo de datos.
- `docs/guia-validacion-territorial.md`: entrevistas y validación de problemas.
- `docs/lectura-estadistica-y-alcance-geografico.md`: lectura de datos y diferencias entre gobierno local, región y departamento.
- `docs/registro-de-proyectos-locales.md`: criterios para seguir obras sin confundir anuncio con finalización.
- `docs/arquitectura-del-observatorio.md`: arquitectura, flujo de datos, controles y límites operativos.

## Vigilancia automática
GitHub Actions está programado cada 15 minutos (minutos 7, 22, 37 y 52 UTC). Consulta 21 canales RSS de descubrimiento en paralelo, deduplica publicaciones, clasifica temas, calcula métricas y genera un parte de ejecución. Cada parte se conserva como artifact durante 7 días. Los datos persistentes se actualizan cuando cambian las señales o el snapshot diario.

**Límite importante:** los RSS de Google News son canales de descubrimiento, no fuentes de confirmación. El monitor limita la búsqueda a publicaciones recientes (180 días), registra el enlace, publicador cuando está disponible, fecha, resumen y categoría. Separa las menciones locales inequívocas de resultados ambiguos y guarda estos últimos en una bandeja de revisión. El parte también informa cuántas fuentes respondieron y cuáles fallaron. Una ejecución sin novedades no equivale a ausencia de problemas.

Antes de la vigilancia, el workflow ejecuta pruebas unitarias:
`python -m unittest discover -s tests -v`.

## Principios obligatorios
1. Evidencia antes que ocurrencia.
2. Una noticia no demuestra una necesidad.
3. No afirmar que una solución no existe sin auditar el mercado local.
4. Diferenciar hechos, señales, hipótesis, validaciones y recomendaciones.
5. No mezclar ejido municipal, localidad censal y Departamento Añelo.
6. No duplicar servicios digitales existentes: SANPI ya fue anunciado como asistente municipal.
7. No publicar datos personales, sensibles, clínicos ni privados.
8. Toda afirmación debe incluir fuente, fecha, confiabilidad y límites.
9. No construir antes de identificar usuario, proceso, responsable de mantenimiento y posibilidad real de pago.
10. No recomendar un producto que dependa de soporte permanente si no existe capacidad para sostenerlo.

## Frecuencia de trabajo
- Cada 15 minutos: vigilancia de señales.
- Diario: consolidación de novedades y errores de fuentes.
- Semanal: informe de oportunidades y cambios de evidencia.
- Mensual: revisión de fuentes, datos obsoletos, duplicaciones y decisiones.

## Costos, privacidad y continuidad
Este repositorio es público: almacenar únicamente información pública y resultados no sensibles. Nunca guardar claves, tokens, contraseñas ni información confidencial. GitHub Actions puede retrasar ejecuciones programadas y está sujeto a límites de servicio. No se ha incorporado API de IA paga: el motor actual es Python con reglas explícitas.

## Autoría
Un desarrollo de Universo Ocarina · Elías Martínez.

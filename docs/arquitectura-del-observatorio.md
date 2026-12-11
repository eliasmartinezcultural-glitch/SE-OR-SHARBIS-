# Arquitectura técnica y operativa de SEÑOR SHARBIS

## 1. Qué es y qué no es
SHARBIS es un observatorio territorial con una interfaz estática y un motor programado. No es un servidor permanente, no es una IA autónoma y no convierte publicaciones en hechos confirmados.

## 2. Arquitectura actual
- Interfaz: GitHub Pages, HTML, CSS y JavaScript. Lee JSON públicos y el historial de Actions.
- Motor: runner efímero de GitHub Actions con Python 3.12.
- Programación: cron cada 15 minutos, en los minutos 7, 22, 37 y 52 UTC.
- Descubrimiento: 21 consultas RSS de Google News organizadas por tema. Son canales de búsqueda, no 21 medios independientes.
- Base documental: 40 registros de fuentes originales, oficiales, estadísticas, normativas y periodísticas.
- Procesamiento: normalización, filtro temporal, exclusiones, deduplicación, verificación textual de localidad, clasificación y bandeja de revisión.
- Análisis: scripts/analizar.py produce conteos, series de 12 meses y 30 días, distribución temática, publicadores e inventario.
- Persistencia: JSON versionado en Git cuando hay cambios; cada ejecución produce un parte como artifact de siete días.
- Pruebas: python -m unittest discover -s tests -v antes de cada ciclo.

## 3. Flujo de datos
1. Leer catálogo de fuentes.
2. Consultar canales RSS en paralelo, con timeout por canal.
3. Normalizar texto, URL y fecha.
4. Excluir contenidos ajenos al propósito del observatorio.
5. Eliminar duplicados por URL normalizada.
6. Identificar mención explícita de San Patricio del Chañar.
7. Clasificar por categorías temáticas mediante reglas transparentes.
8. Separar señales locales confirmadas de resultados pendientes de revisión.
9. Actualizar observaciones y archivo histórico.
10. Calcular métricas y series descriptivas.
11. Generar parte de ejecución con errores por canal y límites metodológicos.
12. Guardar cambios y artifact.

## 4. Modelo de datos
- fuentes.json: catálogo de canales y fuentes documentales.
- territorio.json: hechos con identificador, tema, afirmación, fuente, fecha, tipo de evidencia, confianza, vigencia y límites.
- observaciones.json: señales locales recientes.
- observaciones-por-verificar.json: menciones ambiguas o no clasificadas.
- observaciones-historicas.json: archivo de señales antiguas.
- indicadores.json: valores con unidad, año, geografía, fuente, estado y nota.
- proyectos.json: obras e iniciativas con etapa, fecha y próximo control.
- instituciones.json: inventario que requiere verificación actual.
- empresas-emprendimientos.json: actores productivos y preguntas, sin datos personales.
- oportunidades.json: hipótesis, evidencias, alternativas, usuarios, riesgos y próximos pasos.
- zonas.json: referencias territoriales no catastrales.
- analitica.json: métricas derivadas de los registros.
- series-historicas.json: snapshots diarios para observar cambios de inventario.

Los identificadores TERR, IND, PROJ, BUS y OP relacionan entidades sin copiar afirmaciones sin fuente.

## 5. Variables de evaluación
Se evalúan por separado: evidencia; frecuencia e impacto del problema; actores afectados; soluciones existentes; usuarios y compradores; presupuesto y disposición a pagar; costos de desarrollo y soporte; conectividad; accesibilidad; privacidad; seguridad; mantenimiento e impacto territorial.
No se calculan puntuaciones numéricas mientras falten datos. La cantidad de noticias no es una medida de gravedad o demanda.

## 6. Estados y puertas de avance
- Señal: publicación detectada.
- Hipótesis: posible problema a investigar.
- Validación pendiente: requiere entrevistas, observación o auditoría.
- Validada: evidencia directa y alternativas existentes revisadas.
- Piloto: alcance acotado, usuario y responsable definidos.
- En desarrollo: piloto aceptado y mantenimiento financiado.
- Descartada: no hay problema, comprador, diferenciación o viabilidad.

## 7. Calidad y seguridad
- Mantener fecha de publicación separada de fecha del hecho.
- Registrar fuente original siempre que sea posible.
- No tratar agregadores como evidencia independiente.
- Mantener discrepancias abiertas hasta consultar documentos primarios.
- No almacenar nombres de usuarios, historias clínicas, padrones, teléfonos privados ni datos comerciales confidenciales.
- No incluir secretos, tokens o credenciales en el repositorio público.
- No duplicar SANPI ni otros servicios existentes.
- Excluir noticias policiales, delitos y accidentes del radar de oportunidades.
- La información sanitaria y de discapacidad se limita a fuentes institucionales agregadas y accesibilidad.

## 8. Cadencia
- Cada 15 minutos: descubrimiento y actualización de señales.
- Cada día: snapshot de métricas.
- Cada semana: revisión humana de señales, proyectos y oportunidades.
- Cada mes: auditoría de fuentes, vigencia, duplicados y categorías.

## 9. Límites operativos
GitHub Actions no garantiza inicio exacto del cron. Puede haber retrasos o ejecuciones perdidas en períodos de alta carga; en repositorios públicos, los cron pueden deshabilitarse después de 60 días sin actividad. El monitor debe comprobarse en Actions y reactivarse si se deshabilita.
El motor no usa IA generativa ni API paga. Para sumar extracción semántica, búsqueda profunda o síntesis con modelos se deberá elegir proveedor, presupuestar su API y proteger las claves como secrets. No se necesita comprar un servidor para la etapa actual.

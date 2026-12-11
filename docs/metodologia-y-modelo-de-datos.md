# SHARBIS — Método de investigación y modelo de datos

## Propósito
Convertir fuentes públicas y validación territorial en decisiones de desarrollo de software. El sistema no debe maximizar cantidad de alertas: debe reducir incertidumbre y evitar construir productos sin demanda.

## Capas de información
1. **Fuente:** organismo, medio, dataset, documento o canal público.
2. **Observación:** publicación o dato encontrado, con URL, fecha, fecha de captura y hash.
3. **Hecho territorial:** afirmación concreta respaldada por una o más fuentes.
4. **Pregunta de investigación:** dato que falta para comprender el problema.
5. **Oportunidad:** posible solución asociada a evidencia y usuarios.
6. **Validación:** entrevista, observación o prueba con consentimiento.
7. **Decisión:** continuar, reformular, descartar o desarrollar.

## Jerarquía de fuentes
- A — Primaria oficial: INDEC, Dirección Provincial de Estadística, boletines oficiales, documentos técnicos, portales de organismos responsables.
- B — Primaria local: municipio, instituciones, cámaras, cooperativas, prestadores y productores en sus canales públicos.
- C — Periodismo local/regional: útil para descubrir señales; verificar el hecho con fuente primaria.
- D — Agregadores y redes: sirven para descubrimiento, no para confirmar hechos por sí solos.
- E — Antecedentes históricos: valiosos para formular preguntas; no describen automáticamente la situación actual.

La confiabilidad se asigna por afirmación, no por prestigio general del sitio. Una noticia oficial puede confirmar que se anunció una obra, pero no que se terminó.

## Estados de evidencia
- **Hecho documentado:** la fuente afirma directamente el hecho y está fechada.
- **Señal:** publicación o indicio que requiere contraste.
- **Hipótesis:** explicación posible, todavía no demostrada.
- **Validación pendiente:** hay que entrevistar, observar o medir.
- **Validada:** evidencia directa suficiente, triangulada y actual.
- **Descartada:** no hay brecha, ya existe solución adecuada o no es viable.

## Ficha mínima de fuente
`source_id, nombre, URL, organismo/editor, tipo, temas, periodicidad, fecha de consulta, fecha de publicación, fecha de actualización, confiabilidad, límites, método de extracción, estado de acceso`.

## Ficha mínima de observación
`observation_id, source_id, URL original, título, fecha publicación, fecha captura, resumen, tema, ubicación, texto relevante, hash, estado de verificación, observaciones`.

## Ficha mínima de hecho territorial
`fact_id, afirmación, ámbito geográfico, fecha de vigencia, fuente(s), confianza, límites, fecha de revisión`.

## Ficha mínima de oportunidad
`opportunity_id, problema/tarea, usuarios afectados, evidencia, frecuencia, impacto, soluciones existentes, brecha, alternativas, factibilidad, costos de mantenimiento, modelo de ingresos, riesgos, próxima validación, decisión`.

## Reglas de calidad
- Nunca inferir demanda de software a partir de una noticia de obra o de crecimiento poblacional.
- No confundir el ejido municipal, la localidad censal y el Departamento Añelo.
- No usar cifras de un documento de 2006 o 2010 como si fueran actuales.
- Guardar la fecha de consulta y la fecha del dato; no son lo mismo.
- Registrar errores de consulta y fuentes que no respondieron. Una ejecución sin novedades no es una ejecución sin errores.
- No deduplicar solo por título: preferir URL canónica y hash de contenido.
- Cada dato publicado debe permitir volver a su fuente.
- No copiar datos personales de vecinos, estudiantes, pacientes, trabajadores ni beneficiarios.
- No recopilar información clínica, ideológica, financiera o privada.
- Para entrevistas, registrar solo notas agregadas y consentimiento; evitar nombres si no son necesarios.
- No almacenar credenciales, tokens ni claves en un repositorio público.

## Geografía y estadística
Antes de comparar cifras, comprobar:
- unidad geográfica;
- año de referencia;
- población en viviendas particulares o población total;
- definición de hogar y vivienda;
- fuente y versión de la tabla.

El Censo 2022 tiene cuadros por gobierno local y variables de población, hogares, vivienda, educación, salud, TIC y condiciones habitacionales. La extracción debe conservar el XLSX/CSV original, metadatos y fecha de descarga.

## Cadencia recomendada
- Cada 15 minutos: monitor de señales y estado de fuentes.
- Diario: consolidación de novedades y fallas.
- Semanal: informe de oportunidades, cambios de estado y preguntas abiertas.
- Mensual: revisión de fuentes, datos obsoletos, duplicaciones y decisiones.

## Criterio económico para Ocarina
No desarrollar primero y buscar comprador después. Antes de construir, identificar:
1. quién tiene el problema;
2. quién decide;
3. quién paga;
4. qué presupuesto o ahorro justifica la compra;
5. quién mantiene el producto;
6. qué pasa si Elías deja de atenderlo.

Preferir pilotos pequeños, pagos por implementación y mantenimiento explícito. Evitar sistemas críticos que exijan guardia, soporte permanente o disponibilidad garantizada sin recursos para sostenerlos.

## Filtro de actualidad y localidad
- La vigilancia RSS busca publicaciones recientes y descarta las que superan 180 días.
- Si el texto contiene literalmente “San Patricio del Chañar” y tiene una categoría temática útil, ingresa al registro de señales locales.
- Si la localidad aparece de forma ambigua, o no hay una categoría útil, el resultado va a `data/observaciones-por-verificar.json`.
- Las señales locales que superan 180 días pasan a `data/observaciones-historicas.json`.
- Un resultado de Google News no se vuelve hecho solo porque haya aparecido en una consulta local.
- Las categorías se recalculan con reglas transparentes. Las coincidencias son indicios de tema, no clasificación editorial definitiva.

## Investigación de mercado local y modelo económico
Para cada posible software, distinguir:
- usuario operativo;
- responsable de decisión;
- comprador y fuente de presupuesto;
- frecuencia de uso;
- costo del proceso actual;
- herramientas que ya utiliza;
- integración con clientes/proveedores;
- responsable de soporte y actualización.

En microempresas, probar primero el flujo real de trabajo. No construir un portal o marketplace genérico si ya existen catálogos, webs o canales de pedidos. Un piloto B2B pago y pequeño puede ser una validación más fuerte que cientos de visitas a una página gratuita.

## Señales locales recientes
Las fuentes documentan actividad textil, lavaderos, redes de costureras, producción de alimentos y un proyecto de Parque Industrial Verde. Estas señales permiten investigar herramientas para cotizaciones, órdenes de trabajo, stock, turnos, trazabilidad y entregas, pero no demuestran por sí mismas que los negocios necesiten software.

## Contenidos fuera del radar de oportunidades
El monitor excluye publicaciones centradas en delitos, narcotráfico, allanamientos, detenciones, violencia, armas y accidentes. Esos temas no alimentan el registro de oportunidades de software. El objetivo es concentrar recursos en procesos productivos, servicios, infraestructura, formación, conectividad, ambiente y economía local. Si una investigación pública requiere estudiar seguridad o emergencias, debe diseñarse como un trabajo separado, con criterios de seguridad y privacidad.

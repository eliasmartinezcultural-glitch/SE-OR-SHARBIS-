# Arquitectura del asistente conversacional · SEÑOR SHARBIS

**Versión:** 2.0 · Diseño funcional y técnico  
**Estado:** arquitectura definida; conexión de herramientas y pruebas de conversación pendientes.  
**Territorio prioritario:** San Patricio del Chañar, Neuquén.  
**Agente ElevenLabs:** `agent_2801mat4w7ayf9cv0fgeyya18b61`

## 1. Objetivo

Convertir el widget de voz en un asistente conversacional que pueda consultar fuentes y datos concretos antes de responder. SHARBIS no debe aparentar omnisciencia ni confundir el conocimiento general del modelo con una consulta actual.

La experiencia debe permitir preguntas cotidianas por voz o texto:
- ¿Cómo está y cómo va a estar el tiempo?
- ¿Qué noticias nuevas hay en Chañar y la región?
- ¿Qué se sabe de la Ruta 7 y otras rutas de interés?
- ¿Qué efeméride corresponde a hoy?
- ¿Qué novedades hay sobre agua, energía, obras, servicios y conectividad?
- ¿Qué cambió desde la última consulta?
- ¿Qué fuentes fallaron o tienen información atrasada?

## 2. Arquitectura lógica

```text
Persona
  │ voz / texto
  ▼
Widget ElevenLabs en GitHub Pages
  │ conversación
  ▼
Agente SHARBIS
  │ decide si necesita datos
  ▼
Herramientas de consulta
  │
  ├── Datos públicos versionados del observatorio
  ├── Servicios meteorológicos y fuentes oficiales
  ├── Fuentes viales e institucionales
  ├── Fuentes periodísticas y RSS de descubrimiento
  └── Calendario de efemérides documentadas
  │
  ▼
Normalización + fecha + geografía + estado de evidencia
  │
  ▼
Respuesta hablada con fuente y limitaciones
```

El widget actual sigue siendo la interfaz. El agente de ElevenLabs interpreta la pregunta. Las herramientas deben recuperar datos y devolver resultados estructurados. El prompt debe obligar al agente a usar la herramienta adecuada antes de responder cuestiones variables.

## 3. Inventario real: qué existe y qué falta

| Dominio | Base existente | Estado real / brecha |
|---|---|---|
| Observatorio | `data/observaciones.json`, `data/observaciones-por-verificar.json`, `data/territorio.json` | Hay señales y registros. Las señales de agregadores requieren verificación; no son hechos confirmados. |
| Estado de monitor | GitHub Actions e informes de ejecución | Hay que exponer un resumen legible y reciente de la última ejecución, sus errores y su conclusión. |
| Meteorología observada | `data/geointeligencia.json` | Existe estructura de observaciones horarias. En la muestra revisada del 26/12/2026, SMN figura como `unavailable` y sin lecturas vigentes. |
| Pronóstico | Estructura `forecast` | Actualmente excluida del tablero operativo; no hay pronóstico integrado. Hace falta una fuente de pronóstico independiente y fechada. |
| Hidrología | Bloque `hydrology` de geointeligencia | Dato complementario no horario. Debe leerse con su fecha de origen, nunca como dato actual si está atrasado. |
| Rutas | Cartografía OpenStreetMap en el mapa | La cartografía no informa cortes, estado del pavimento ni transitabilidad en tiempo real. No responder que una ruta está habilitada o cortada basándose en OSM. |
| Noticias | RSS de descubrimiento y `data/observaciones.json` | Hay titulares y enlaces. Debe abrirse la fuente original cuando sea posible; un agregador no confirma el hecho. |
| Efemérides | No se identificó un catálogo operativo en la base revisada | Crear calendario curado con fecha, acontecimiento, ámbito, fuente documental y nivel de certeza. No generar efemérides de memoria como si estuvieran verificadas. |
| Servicios y obras | Catálogos territoriales, proyectos e instituciones | Parte de la información es documental o pendiente de verificación. Requiere fecha de vigencia y fuente responsable. |

## 4. Herramientas del agente

Los nombres siguientes son contratos propuestos, no herramientas que ya estén creadas en ElevenLabs.

### Primera tanda

| Herramienta | Uso | Respuesta mínima |
|---|---|---|
| `get_observatory_status` | Consultar estado del monitor | Última ejecución, fecha, resultado, fuentes con error y antigüedad. |
| `get_weather_snapshot` | Consultar observaciones meteorológicas | Variable, valor, estación, distancia, hora observada, hora de consulta, fuente y frescura. |
| `get_weather_forecast` | Consultar pronóstico | Proveedor, ubicación, período, emisión, actualización y advertencias. No usar hasta integrar una fuente. |
| `search_local_news` | Buscar novedades locales y regionales | Titular, publicador, fecha, URL original, ubicación detectada y estado de verificación. |
| `search_territory_records` | Consultar registros territoriales | Afirmación, tipo de evidencia, ámbito, vigencia, fuente, confianza y límites. |
| `get_hydrology_reference` | Consultar referencia AIC | Estación, variable, valor, fecha de origen, consulta y nota de frecuencia. |
| `get_road_updates` | Consultar información vial | Organismo, tramo, estado publicado, fecha, vigencia, fuente y cobertura. Si no existe fuente, devolver `not_available`. |
| `get_today_ephemeris` | Consultar efemérides | Fecha local, acontecimiento, ámbito, explicación breve, fuente documental y nivel de certeza. |

### Segunda tanda

- `compare_recent_changes`: comparar dos snapshots fechados sin convertir variaciones de inventario en cambios reales del territorio.
- `get_service_updates`: consultar avisos públicos de prestadores y organismos.
- `get_local_agenda`: consultar actividades culturales, deportivas, educativas y comunitarias con fecha y organizador.
- `open_dashboard_section`: herramienta de cliente para navegar a una sección visible del sitio; no se utiliza para verificar datos.

## 5. Contrato común de respuesta de las herramientas

Toda herramienta de datos debe devolver una estructura equivalente a:

```json
{
  "status": "ok | stale | unavailable | not_available | needs_verification",
  "topic": "weather",
  "location": "San Patricio del Chañar",
  "observed_at": null,
  "retrieved_at": "fecha ISO 8601",
  "source": {
    "name": "Nombre del organismo o publicador",
    "url": "https://..."
  },
  "evidence_type": "measurement | official_notice | news_signal | documentary_reference",
  "summary": "Resumen breve y literal de lo que permiten afirmar los datos",
  "limitations": ["Cobertura, antigüedad o limitación relevante"]
}
```

Los campos son un contrato de diseño. Cada herramienta puede devolver campos adicionales específicos, pero no debe omitir estado, fecha, fuente y limitaciones.

## 6. Reglas de evidencia para la voz

1. **Medición:** decir qué se midió, dónde y cuándo. Una estación cercana no representa automáticamente cada barrio.
2. **Pronóstico:** nombrar proveedor, período y hora de actualización. No presentarlo como observación.
3. **Noticia:** distinguir fecha de publicación y fecha del hecho. Identificar el medio y abrir la fuente original.
4. **Señal:** usar expresiones como “se detectó una publicación” o “hay una señal pendiente de verificar”.
5. **Hecho documentado:** limitar la afirmación a lo que efectivamente dice el documento.
6. **Ruta:** no afirmar transitabilidad sin un aviso vial vigente de fuente responsable.
7. **Efeméride:** no inventar fechas, aniversarios ni atribuciones. Si no hay fuente, no emitirla como confirmada.
8. **Sin datos:** explicar qué fuente no respondió y cuándo se intentó consultar. La falta de respuesta no significa normalidad.
9. **Geografía:** no mezclar localidad, ejido municipal, Departamento Añelo, provincia y región.
10. **Emergencias:** no emitir alertas oficiales ni sustituir a organismos de respuesta.

## 7. Seguridad: herramientas de cliente y webhook

ElevenLabs ofrece herramientas de cliente y herramientas webhook.

- **Herramienta de cliente:** corre en el navegador que sostiene la conversación. Puede servir para navegación y lectura de JSON público, pero el resultado puede ser modificado por el usuario. No usarla como fuente de verdad para seguridad, identidad, estado oficial o decisiones críticas.
- **Webhook:** se ejecuta en un servidor y es la opción correcta cuando el resultado debe ser confiable, cuando hay credenciales o cuando se consultan APIs protegidas.
- **GitHub Pages:** sirve para publicar interfaz y JSON público; no guarda secretos ni ejecuta un backend privado.
- **GitHub Actions:** sirve para tareas programadas y generación de snapshots; no es un servidor de consultas en tiempo real.
- **API Keys:** nunca deben aparecer en HTML, JavaScript público, archivos JSON ni commits.

### Ruta de implementación compatible con la etapa actual

1. Mantener el sitio en GitHub Pages.
2. Preparar snapshots públicos compactos, con fecha y estado explícitos, para datos que ya genera el observatorio.
3. Evaluar herramientas de cliente únicamente para navegación y lectura auxiliar de datos públicos, con la advertencia de que no son verificaciones confiables.
4. Para clima actual, cortes viales, avisos oficiales y cualquier dato que deba ser confiable, implementar un webhook de solo lectura en un backend pequeño con secretos protegidos, límites de uso y registros de errores.
5. Elegir proveedor de backend solo después de comparar costo, límites gratuitos, mantenimiento y facilidad de operación. No incorporar Vercel ni otro servicio sin decisión explícita.

## 8. Flujo de una consulta

1. Detectar intención: clima, noticia, ruta, efeméride, servicio, territorio o conversación general.
2. Determinar ubicación y período. Si no se especifica ubicación, usar San Patricio del Chañar como foco territorial.
3. Llamar a la herramienta apropiada.
4. Comprobar `status`, `observed_at`, `retrieved_at`, fuente y limitaciones.
5. Si está atrasado o no disponible, explicarlo y no completar con una suposición.
6. Responder primero lo esencial.
7. Mencionar la fuente y la fecha de manera natural.
8. Ofrecer ampliar o abrir la fuente cuando sea útil.

## 9. Pruebas obligatorias antes de publicar

- Preguntar el clima cuando la fuente no responde: debe decir que no tiene lectura, no inventar temperatura.
- Preguntar por Ruta 7 sin aviso oficial: debe explicar que no puede confirmar transitabilidad.
- Preguntar por una noticia de un agregador: debe llamarla señal hasta verificar la fuente.
- Preguntar una efeméride sin registro curado: debe reconocer que no tiene una ficha verificada.
- Consultar una medición vieja: debe marcarla como atrasada y decir la fecha original.
- Preguntar por un dato de otra localidad: debe indicar el alcance geográfico.
- Simular timeout y respuesta vacía: debe comunicar indisponibilidad sin declarar normalidad.
- Interrumpir la voz mientras habla y comprobar que retome el hilo.

## 10. Etapas de desarrollo

### Etapa A — Identidad sonora
Elegir voz mediante Voice Design, comparar tres muestras, ajustar estabilidad/velocidad y guardar el prompt maestro. La configuración se realiza en el panel ElevenLabs; este repositorio no puede cambiarla por sí solo.

### Etapa B — Contrato de datos
Crear validadores y ejemplos de respuesta para las herramientas. Confirmar que cada dato existe y se actualiza con una cadencia conocida.

### Etapa C — Primera conexión
Conectar primero estado del observatorio, observaciones meteorológicas y noticias locales. No anunciar que el clima está resuelto mientras no haya pronóstico fiable.

### Etapa D — Cobertura cotidiana
Incorporar efemérides curadas, servicios, agenda y fuentes viales verificables.

### Etapa E — Auditoría
Medir tasa de herramientas fallidas, antigüedad de datos, respuestas sin fuente, errores geográficos y claridad de voz.

## 11. Criterio de finalización

SHARBIS se considera un asistente territorial funcional cuando puede mantener una conversación natural, elegir la herramienta correcta, consultar datos fechados, explicar de dónde salen y reconocer cuándo no sabe. La presencia visual o una voz convincente no reemplazan estas condiciones.

# SEÑOR SHARBIS · Fuentes, contexto y herramientas del agente de voz

## Objetivo
Conectar el agente de ElevenLabs con un briefing territorial público y un servicio meteorológico modelado complementario. El sitio de GitHub Pages sigue siendo estático: no guarda secretos ni actúa como backend privado.

## Lo que ya existe en el repositorio
- `data/fuentes.json`: canales RSS de descubrimiento y fuentes documentales.
- `data/fuentes-especializadas.json`: catálogo técnico e institucional ampliado.
- `data/territorio-fuentes.json`: 103 variables territoriales catalogadas con cobertura y limitaciones.
- `data/observaciones.json` y `data/observaciones-por-verificar.json`: publicaciones descubiertas y bandeja de revisión.
- `data/geointeligencia.json`: observaciones meteorológicas de estaciones SMN y referencias complementarias AIC/CONAE.
- `data/eventos-emergentes.json`: señales clasificadas para revisión humana.
- `scripts/agent_context.py`: consolida un resumen legible por el agente, con fecha, frescura y límites.
- `.github/workflows/sharbis-15m.yml`: ejecuta vigilancia cada hora, actualiza los datos y genera el briefing.

## Endpoint público de contexto
Una vez que GitHub Actions ejecute correctamente el generador, el JSON queda publicado en:

`https://eliasmartinezcultural-glitch.github.io/SE-OR-SHARBIS-/data/agent-context.json`

Es un snapshot público de solo lectura. No incluir datos personales, teléfonos privados, credenciales ni información sensible. La frescura depende de la última ejecución exitosa de Actions; el agente debe leer `generated_at` y los campos de antigüedad antes de responder.

## Herramienta 1 · Briefing territorial
Crear en ElevenLabs → Agent → Tools → Add tool → Webhook.

- **Name:** `get_local_territorial_briefing`
- **Description:** `Consulta el briefing público actualizado de SEÑOR SHARBIS sobre San Patricio del Chañar: señales informativas, fuentes oficiales, contexto hidrológico, catálogo territorial, instituciones, proyectos, historia local, efemérides y estado de las fuentes. Usar ante preguntas sobre actualidad local, servicios, territorio, instituciones, proyectos, noticias, fechas históricas, efemérides o antecedentes. La respuesta incluye fecha y límites de evidencia; no tratar señales RSS como hechos confirmados.`
- **Method:** GET
- **URL:** `https://eliasmartinezcultural-glitch.github.io/SE-OR-SHARBIS-/data/agent-context.json`
- **Headers:** ninguno
- **Parameters:** ninguno
- **Response timeout:** 20 segundos

No activar esta herramienta hasta comprobar que la URL responde HTTP 200 y devuelve JSON válido después de la primera ejecución exitosa de Actions.

## Herramienta 2 · Tiempo meteorológico modelado
Crear una segunda herramienta Webhook:

- **Name:** `get_charnar_weather_model`
- **Description:** `Consulta condiciones actuales modeladas y pronóstico para las coordenadas de referencia de San Patricio del Chañar, Neuquén. Usar como complemento cuando se pregunte por clima o cuando la observación de estaciones SMN no esté disponible. Es un modelo meteorológico, no una estación observacional ni una alerta oficial. Informar hora local, unidades, variables y fuente.`
- **Method:** GET
- **URL:**

```
https://api.open-meteo.com/v1/forecast?latitude=-38.625782&longitude=-68.298646&current=temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,rain,showers,weather_code,cloud_cover,pressure_msl,wind_speed_10m,wind_direction_10m,wind_gusts_10m&hourly=temperature_2m,precipitation_probability,precipitation,wind_speed_10m,wind_gusts_10m&forecast_days=3&timezone=America%2FArgentina%2FBuenos_Aires
```

- **Headers:** ninguno
- **Parameters:** ninguno
- **Response timeout:** 20 segundos

Open-Meteo es una fuente secundaria basada en modelos. No reemplaza al SMN. Si el SMN emite alerta, el agente debe consultar la alerta oficial y explicar su área y vigencia. El pronóstico modelado nunca se debe llamar alerta.

## Herramienta 3 · Parte oficial de rutas
Crear una tercera herramienta Webhook:

- **Name:** `get_neuquen_route_bulletin`
- **Description:** `Consulta el último snapshot disponible del parte oficial de rutas de la Dirección Provincial de Vialidad del Neuquén. Usar ante preguntas sobre RP 7, RP 8, RP 17 y corredores provinciales de la región. Leer status, part_date, retrieved_at, route, segment, official_status y observations. El snapshot se actualiza en el monitoreo horario y puede estar atrasado; si status no es ok u ok_unstamped, no presentarlo como estado actual.`
- **Method:** GET
- **URL:** `https://eliasmartinezcultural-glitch.github.io/SE-OR-SHARBIS-/data/rutas-neuquen.json`
- **Headers / Parameters:** ninguno
- **Response timeout:** 20 segundos

Esta herramienta solo debe activarse después de comprobar que el JSON existe y devuelve datos. El parte de DPV tiene su propia fecha de emisión; la hora de sincronización del archivo no reemplaza la fecha del parte.

## Herramienta 4 · Búsqueda web viva con fuentes
La consulta de rutas DPV desde el recolector público puede fallar por tiempo de respuesta. Para no depender de un único portal, se recomienda sumar una búsqueda web de fuentes en ElevenLabs mediante la integración oficial de **Perplexity**.

La integración de ElevenLabs ofrece herramientas `Ask` y `Search`. Para SHARBIS, priorizar `Search`, porque devuelve páginas, enlaces y extractos para que el agente pueda contrastar la fuente original.

### Configuración
1. En ElevenLabs → Integrations, agregar **Perplexity**.
2. Crear una clave en el panel de API de Perplexity.
3. Cargarla como secreto en la integración de ElevenLabs. Nunca copiarla al repositorio ni al JavaScript de SHARBIS.
4. Activar la herramienta Search para el agente.
5. Configurar búsqueda web y limitar dominios preferidos cuando la consulta sea institucional.

Dominios prioritarios sugeridos:
- `smn.gob.ar`
- `w2.dpvneuquen.gov.ar` y `dpvneuquen.gov.ar`
- `aic.gob.ar`
- `neuqueninforma.gob.ar`
- `epen.gov.ar` y `epas.gov.ar`
- `argentina.gob.ar`
- `conae.gov.ar`, `ign.gob.ar`
- `indec.gob.ar`, `estadisticaneuquen.gob.ar`
- `inta.gob.ar`, `senasa.gob.ar`

La integración requiere una cuenta y una clave de API de Perplexity; su uso se factura según el consumo. Configurar límites de gasto antes de habilitarla.

### Regla de uso para el agente
- Usar búsqueda web cuando el snapshot esté vencido, no tenga el dato o una pregunta requiera información publicada después de su generación.
- Para clima y alertas, buscar primero en SMN; para rutas, en DPV; para ríos, en AIC/INA; para energía, EPEN; para agua y saneamiento, EPAS.
- Priorizar páginas del organismo responsable. Los medios regionales sirven como segunda fuente, no como sustituto de un parte operativo.
- Buscar con fecha reciente y localidad/tramo concreto. No usar resultados de otras localidades como si fueran de Chañar.
- Devolver la fuente y fecha en la respuesta oral. Si no aparece una fuente oficial vigente, decir que no se pudo confirmar.
- No presentar el resumen de Perplexity como documento oficial: abrir y atribuir la página original cuando sea posible.

## Fuentes prioritarias por consulta

| Consulta | Fuente primaria | Complemento | Regla |
|---|---|---|---|
| Alertas meteorológicas | SMN · https://www.smn.gob.ar/alertas | Neuquén Informa / Defensa Civil | área y vigencia exactas |
| Observación meteorológica | SMN · https://ws.smn.gob.ar/map_items/weather | Open-Meteo | distinguir estación de modelo |
| Pronóstico | SMN | Open-Meteo | indicar que es pronóstico |
| Rutas provinciales | DPV Neuquén · https://w2.dpvneuquen.gov.ar/estadorutas.php | https://www.dpvneuquen.gov.ar/ | ruta y tramo exactos; fecha del parte |
| Rutas nacionales | Vialidad Nacional | comunicados oficiales | no mezclar jurisdicciones |
| Ríos y cuencas | AIC · https://www.aic.gob.ar/ | INA · https://alerta.ina.gob.ar/ | estación, variable, fecha; media diaria no es instantánea |
| Agua y saneamiento | EPAS · https://www.epas.gov.ar/ | municipio | no confirmar cortes ni potabilidad sin aviso local |
| Electricidad | EPEN · https://www.epen.gov.ar/ | municipio | distinguir corte programado e imprevisto |
| Focos satelitales | CONAE · https://catalogos.conae.gov.ar/catalogo/catalogoGeoServiciosOGC.html | NASA FIRMS | detección térmica no equivale a incendio confirmado |
| Cartografía | IGN · https://www.ign.gob.ar/NuestrasActividades/InformacionGeoespacial/ServiciosOGC | OpenStreetMap | OSM no informa transitabilidad |
| Estadística local | DPEyC Neuquén · https://www.estadisticaneuquen.gob.ar/ | INDEC | no extrapolar datos provinciales |
| Noticias oficiales | Neuquén Informa · https://www.neuqueninforma.gob.ar/ | medios regionales | comunicado oficial no prueba resultado final |
| Efemérides locales | data/efemerides.json + Neuquén Informa | instrumentos históricos | usar solo fechas documentadas; citar fuente y aclarar si falta el documento original |
| Producción rural | INTA · https://www.inta.gob.ar/ | SENASA | comprobar escala y fecha |

## Instrucciones para el prompt del agente
Agregar estas reglas al prompt del agente de ElevenLabs:

> Sos SEÑOR SHARBIS, un asistente conversacional de inteligencia territorial con prioridad en San Patricio del Chañar, Neuquén. Hablás español rioplatense con tono sereno, preciso y elegante.
>
> Cuando la consulta sea sobre actualidad local, noticias, servicios, instituciones, proyectos, territorio o antecedentes, llamá primero a get_local_territorial_briefing. Leé generated_at, freshness_and_quality, geographic coverage y las limitaciones antes de formular una respuesta.
>
> Cuando pregunten por el clima actual o pronóstico, llamá a get_charnar_weather_model. Si hay una observación SMN reciente en el briefing, diferenciá ambas: SMN es observación de estación; Open-Meteo es modelo. Para alertas meteorológicas, la referencia competente es el SMN: nunca inventes niveles, áreas o vigencias.
>
> No afirmes que consultaste una fuente si no llamaste la herramienta o no tenés una marca temporal válida. Si el snapshot no alcanza o está vencido, usá Search para localizar una publicación reciente del organismo competente. No conviertas la ausencia de datos en normalidad. Si una fuente falla, decilo claramente.
>
> Separá hechos observados, pronósticos, alertas oficiales, noticias, hipótesis y opiniones. En cada dato actual indicá fuente, hora/fecha y alcance geográfico. No confundas provincia, departamento, localidad, ejido municipal, barrios ni estaciones cercanas.
>
> Los resultados RSS son pistas de investigación, no hechos confirmados. Abrí o contrastá la publicación original antes de afirmarla como cierta. Los registros institucionales históricos deben verificarse antes de dar teléfonos, direcciones, horarios o disponibilidad actual.
>
> Para efemérides locales, consultá local_efemerides y local_knowledge. No inventes aniversarios ni confundas la fundación con la creación de una institución. Para rutas, consultá el organismo vial competente y el tramo exacto. La cartografía de OpenStreetMap no informa cortes ni estado de calzada. Para agua y energía, no confirmes interrupciones o restablecimientos sin información del prestador.
>
> Una detección satelital de calor no confirma un incendio. Una señal emergente no es una alerta oficial. No emitas instrucciones de despacho ni reemplaces a Defensa Civil, Bomberos, Salud, SMN, AIC o autoridades.
>
> No inventes cifras, horarios, teléfonos, instituciones, acontecimientos ni fuentes. Si la evidencia no alcanza, decí qué falta y ofrecé una consulta precisa. No hagas contenido partidario ni policial.
>
> Priorizá respuestas orales claras: primero la conclusión, luego dos o tres datos relevantes, fuente y fecha. Ampliá solo si te lo piden.

## Límites técnicos y siguientes integraciones
- El briefing público se actualiza mediante GitHub Actions; no es una API transaccional ni garantiza datos en tiempo real.
- La sincronización horaria incorpora el modelo meteorológico Open-Meteo como respaldo diferenciado del feed de estaciones SMN y vuelve a consultar la estación AIC; el dato hidrológico diario no se etiqueta como instantáneo.
- El parte de rutas DPV se descarga desde su página pública y se guarda con fecha propia; la hora de sincronización no reemplaza la fecha del parte.
- El estado de rutas, los cortes de agua/energía, noticias y efemérides todavía necesitan conectores estructurados o herramientas verificadas. El catálogo de fuentes por sí solo no los convierte en datos consultables por voz.
- No poner API keys de ElevenLabs, INDEC u otros servicios en el repositorio ni en JavaScript público.
- Para herramientas que requieran credenciales o consultas privadas, hace falta un backend con autenticación y secretos. GitHub Pages no sirve para alojar secretos.
- Probar cada webhook en el panel de ElevenLabs y confirmar que devuelve JSON utilizable antes de activarlo en el agente.

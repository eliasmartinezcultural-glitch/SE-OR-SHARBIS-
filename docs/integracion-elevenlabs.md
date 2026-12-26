# Integración de voz · ElevenLabs

**Estado:** widget incorporado en GitHub Pages; validación de conversación real pendiente.  
**Agente:** `agent_2801mat4w7ayf9cv0fgeyya18b61`  
**Interfaz:** `index.html` · **Estilos:** `sharbis-overrides.css` · **Diagnóstico:** `sharbis-voice.js`

## 1. Arquitectura actual

La integración utiliza el widget oficial de ElevenLabs Agents:

- El elemento `<elevenlabs-convai>` carga el agente identificado por su Agent ID.
- El script oficial se descarga desde `https://unpkg.com/@elevenlabs/convai-widget-embed`.
- El widget se presenta como lanzador flotante, con textos en español y colores alineados al tablero.
- El módulo `sharbis-voice.js` comprueba conectividad del navegador, carga del script y disponibilidad del componente web.
- El diagnóstico no simula una llamada ni afirma que el agente esté atendiendo: la conversación se establece cuando el visitante inicia el widget.

No se incorpora ninguna API Key de ElevenLabs al repositorio ni al navegador.

## 2. Configuración obligatoria en ElevenLabs

El widget incrustado requiere que el agente sea público y tenga desactivada la autenticación. Revisar en el panel del agente:

1. **Security / Allowlist:** restringir el uso al host `eliasmartinezcultural-glitch.github.io`.
2. **Advanced:** confirmar que la autenticación esté desactivada para este modo de widget.
3. **Channels → Widget → Interface:** elegir el modo de interacción deseado. Para permitir voz y escritura, activar la entrada de texto; el widget puede estar configurado solo para voz.
4. Revisar idioma español, mensajes de inicio y fin, transcripción, silencio y controles de audio.
5. Revisar condiciones de uso y privacidad antes de habilitar el acceso público.

La lista de dominios permitidos debe configurarse en ElevenLabs; no puede imponerse desde este repositorio. Confirmar el host en el panel antes de publicar el uso abierto.

## 3. Diagnóstico del sitio

El panel de voz presenta estados locales:

- **Preparando:** el componente aún está cargando.
- **Componente disponible:** el navegador registró el componente `elevenlabs-convai`.
- **Sin conexión:** el navegador informa que no tiene conectividad.
- **Error de carga:** el script no pudo descargarse o el componente no quedó definido.

Estos estados solo verifican la capa del navegador. No confirman saldo, cuota, disponibilidad del servicio, permisos del micrófono, aceptación del agente ni éxito de una conversación.

El botón **Volver a comprobar** reintenta cargar el componente cuando sea necesario.

## 4. Límite funcional actual

La voz está conectada al agente de ElevenLabs, pero el agente todavía no recibe automáticamente los datos dinámicos del tablero. En particular, no debe asumir que conoce:

- mediciones meteorológicas recién sincronizadas;
- estado de las fuentes y ejecuciones de GitHub Actions;
- señales, eventos o registros que se actualizan en los archivos JSON;
- capas y referencias visibles en el mapa.

El panel lo informa expresamente para evitar respuestas que aparenten estar respaldadas por datos que el agente no recibió.

## 5. Próxima etapa: herramientas seguras

Para que SHARBIS pueda consultar datos reales desde una conversación, diseñar herramientas explícitas y de solo lectura, por ejemplo:

- `get_monitor_status`: última ejecución, fecha, conclusión y advertencias.
- `get_weather_snapshot`: observaciones disponibles, hora, antigüedad y procedencia.
- `search_local_records`: búsqueda acotada en registros públicos del repositorio.
- `get_emerging_events`: señales clasificadas, fuente, fecha y estado de verificación.
- `navigate_dashboard`: navegación local a una sección, solo si se configura como herramienta de cliente.

Las herramientas que consulten datos deben devolver fuente, fecha, alcance geográfico, estado y limitaciones. Nunca convertir una señal en un hecho confirmado.

Para producción, preferir un backend pequeño que lea los datos públicos y exponga endpoints de solo lectura con límites de uso. Si se activa autenticación de ElevenLabs, generar signed URLs desde ese backend. Nunca incluir `xi-api-key`, tokens de GitHub ni credenciales en HTML, JavaScript público o archivos del repositorio.

## 6. Prueba de aceptación

- [ ] El dominio de GitHub Pages está permitido en ElevenLabs.
- [ ] El agente está configurado para el modo de widget público.
- [ ] El widget aparece en escritorio y celular.
- [ ] El navegador concede permiso al micrófono.
- [ ] El agente responde en español.
- [ ] Se puede finalizar la conversación y volver a iniciarla.
- [ ] Se comprueba el comportamiento con bloqueadores de contenido y sin conexión.
- [ ] Se revisan uso, consumo y límites del plan de ElevenLabs.
- [ ] Se verifica que el agente no afirme leer datos del tablero hasta conectar las herramientas.

## Referencia oficial

- [Personalización e inserción del widget de ElevenLabs](https://elevenlabs.io/docs/es/eleven-agents/customization/widget)

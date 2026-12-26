# SEÑOR SHARBIS · Casa del agente

## Decisión de producto
La página raíz del sitio es la casa del agente conversacional. El observatorio queda preservado como espacio secundario en `observatorio.html`. La entrada prioriza presencia, conversación y acceso directo a voz; no presenta un dashboard como pantalla inicial.

## Experiencia
- La identidad visual usa una interfaz futurista tipo HUD: retícula, núcleo luminoso, paneles translúcidos, estados y microanimaciones.
- El módulo de palabra clave permite activar la escucha opcional diciendo «Hola Llarbis» (también reconoce las variantes «Hola Sharbis» y «Hola Jarvis»). Se habilita solo después de que la persona pulsa el control y concede permiso al micrófono.
- Al detectar la frase, el reconocimiento se detiene antes de intentar iniciar ElevenLabs, para liberar el micrófono. Si el navegador no admite la API o el inicio automático no prospera, el botón manual sigue disponible.
- La escucha por palabra clave se pausa durante la conversación y puede reanudarse al finalizarla. Se apaga desde el mismo control.
- En algunos navegadores el reconocimiento se procesa en un servicio remoto; la interfaz informa este límite. No se presenta como reconocimiento local ni universal.
- La interfaz principal se organiza alrededor del agente y su canal de conversación.
- El widget oficial de ElevenLabs utiliza `layout="page"` para ocupar el espacio principal, en lugar de quedar como lanzador flotante.
- El botón propio «Iniciar conversación» llama al método documentado `startConversation()` desde una interacción real del usuario.
- La autorización del micrófono queda bajo control del navegador y del usuario. No se intenta abrir el micrófono sin gesto ni permiso.
- Se escuchan los eventos de inicio y finalización para reflejar el estado de sesión sin simular actividad.
- El botón nativo del widget sigue disponible para terminar la conversación.
- El observatorio original se conserva en `observatorio.html`, con sus scripts, datos, mapas y estilos existentes.

## Arquitectura
- `index.html`: casa del agente.
- `sharbis-home.css`: identidad visual de la experiencia conversacional.
- `sharbis-home.js`: carga, estados de disponibilidad, inicio manual de sesión y eventos.
- `observatorio.html`: tablero territorial original conservado.
- `sharbis.js`, `geointeligencia.js`, `territorio-tablero.js`: motores del observatorio, sin incorporarlos falsamente a la conversación.

## Estado de las capacidades
La interfaz de conversación conecta con el agente ElevenLabs identificado en el HTML. Esto no implica que el agente consulte automáticamente el clima, noticias, rutas, efemérides o los JSON del observatorio. Para eso se necesitan herramientas de agente reales y servicios de consulta con datos fechados. La interfaz no declara capacidades no integradas.

## Configuración pendiente en ElevenLabs
1. Aplicar la voz seleccionada: arquetipo tecnológico sofisticado, voz masculina adulta, español neutro, personalidad elegante.
2. Verificar el primer mensaje del agente, idioma, modo de entrada y permisos del micrófono.
3. Confirmar que el agente sea público para el widget, con autenticación desactivada, y restringir el dominio mediante Allowlist.
4. Probar en escritorio y móvil, iniciar, interrumpir, finalizar y volver a iniciar.

## Seguridad y límites
- No se publican API Keys ni secretos.
- El navegador puede requerir permiso explícito para micrófono.
- Un error de carga, falta de conexión o permiso denegado debe mostrarse como tal.
- La conversación no debe afirmar que tiene datos en vivo si las herramientas correspondientes no están conectadas.
- GitHub Pages sirve la interfaz y datos públicos; no es un backend privado.

## Prueba de aceptación
- La raíz abre la casa del agente y no el tablero.
- El widget se presenta como espacio principal, no como botón flotante.
- Iniciar conversación requiere un gesto explícito y refleja el resultado real.
- Finalizar y volver a iniciar funcionan.
- El enlace «Observatorio territorial» abre el tablero original.
- En móvil el área conversacional es utilizable y no queda tapada por el resto de la interfaz.

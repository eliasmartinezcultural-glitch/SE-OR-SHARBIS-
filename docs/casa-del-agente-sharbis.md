# SEÑOR SHARBIS · Casa del agente

## Decisión de producto
La página raíz es la casa del agente conversacional. El observatorio territorial original permanece en `observatorio.html`. La experiencia principal evita el formato de tablero: una presencia circular central, una identidad mínima y controles discretos.

## Experiencia
- La interfaz se inspira en la simplicidad visual de los agentes de ElevenLabs: un único núcleo circular, fondo oscuro profundo y microseñales luminosas.
- El círculo central inicia o finaliza la conversación. La página no presenta tarjetas, paneles ni módulos de información como pantalla principal.
- La integración conversacional usa el SDK oficial de JavaScript `@elevenlabs/client`, cargado como módulo ES desde CDN, en lugar del widget embebido.
- Las sesiones se crean con `Conversation.startSession({ agentId, connectionType: "webrtc" })` y se cierran con `endSession()`. La interfaz refleja conexión, desconexión, escucha, habla y errores mediante callbacks.
- El agente público se identifica con el ID configurado en el HTML/JS. No se incluye ninguna API key.
- El control «Hola Llarbis» pide permiso explícito de micrófono y luego activa el reconocimiento de voz del navegador. La escucha se pausa durante la conversación y al ocultar la pestaña.
- Al detectar la frase, el reconocimiento se detiene y la aplicación intenta iniciar una sesión SDK. Este inicio automático depende de las políticas del navegador y del permiso previamente concedido; si el navegador lo bloquea, se informa el motivo y el círculo central conserva el inicio manual.
- La Web Speech API no es un motor de wake-word local ni universal. Según el navegador, el reconocimiento puede procesarse mediante un servicio externo. No se promete escucha en segundo plano, con pantalla bloqueada ni en todos los dispositivos.
- La activación por palabra clave es opcional y puede apagarse desde el control inferior.
- El enlace al observatorio queda como acceso secundario, sin contaminar la experiencia principal.

## Arquitectura
- `index.html`: casa circular del agente.
- `sharbis-home.css`: diseño minimalista, núcleo luminoso y estados visuales.
- `sharbis-home.js`: SDK oficial, sesiones, permisos, callbacks, activación opcional y estados de error.
- `observatorio.html`: tablero territorial original preservado.
- `sharbis.js`, `geointeligencia.js`, `territorio-tablero.js`: motores del observatorio, no presentados falsamente como herramientas del agente.

## Capacidades y límites
La integración de voz no significa que el agente consulte automáticamente el clima, noticias, rutas, efemérides o los datos del observatorio. Para ello hacen falta herramientas reales conectadas al agente, con servicios de consulta y datos fechados. La interfaz no declara capacidades que no estén integradas.

## Configuración pendiente en ElevenLabs
1. Confirmar que el agente esté publicado y disponible como agente público, con autenticación desactivada si se usa el ID público.
2. Restringir los dominios permitidos al sitio publicado.
3. Aplicar y guardar la voz seleccionada: voz masculina adulta, español neutro, personalidad elegante y serena.
4. Verificar el primer mensaje, idioma, modalidad de voz y permisos.
5. Probar inicio, interrupción, finalización y reconexión desde escritorio y móvil.

## Seguridad y privacidad
- No publicar API keys, tokens privados ni credenciales.
- El micrófono solo se solicita tras una acción explícita del usuario.
- El reconocimiento de la palabra clave puede depender de un servicio remoto del navegador; la interfaz no lo presenta como procesamiento local.
- La sesión de ElevenLabs necesita conexión a internet.
- Si falla el micrófono, el SDK o la conexión, se muestra el error sin simular una sesión activa.
- GitHub Pages sirve la interfaz estática; no es un backend privado.

## Prueba de aceptación
- La raíz muestra el núcleo circular y no el tablero.
- El círculo inicia una sesión de voz y refleja el estado real.
- El control de finalizar cierra la sesión.
- La frase de activación funciona en los navegadores compatibles; si el inicio automático está bloqueado, el botón central permite continuar.
- El usuario puede apagar la escucha y volver a activarla.
- El enlace secundario abre el observatorio original.

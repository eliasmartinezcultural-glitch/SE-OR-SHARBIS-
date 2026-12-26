(() => {
  "use strict";

  const $ = (id) => document.getElementById(id);
  const widgetName = "elevenlabs-convai";
  const scriptUrl = "https://unpkg.com/@elevenlabs/convai-widget-embed";
  let scriptNode = null;
  let scriptFailed = false;
  let checkSequence = 0;

  function stamp() {
    const node = $("voice-check-time");
    if (!node) return;
    node.textContent = new Intl.DateTimeFormat("es-AR", {
      hour: "2-digit", minute: "2-digit", second: "2-digit",
      timeZone: "America/Argentina/Buenos_Aires"
    }).format(new Date());
  }

  function status(kind, title, detail) {
    const dot = $("voice-status-dot");
    const heading = $("voice-status-title");
    const description = $("voice-status-detail");
    if (!dot || !heading || !description) return;
    dot.className = "voice-status-dot " + kind;
    heading.textContent = title;
    description.textContent = detail;
    stamp();
  }

  function widgetDefined() {
    return !!(window.customElements && customElements.get(widgetName));
  }

  function evaluate() {
    if (!navigator.onLine) {
      status("warn", "Sin conexión a internet", "El tablero puede mostrar información ya publicada, pero la conversación de voz necesita conexión.");
      return;
    }
    if (widgetDefined()) {
      status("ready", "Componente de voz disponible", "El widget de ElevenLabs está cargado. La conexión con el agente se inicia al abrir el asistente; este indicador no confirma una llamada activa.");
      return;
    }
    if (scriptFailed) {
      status("error", "No se pudo cargar ElevenLabs", "El navegador no pudo descargar el componente. Revisá la conexión, el bloqueador de contenido o volvé a intentar.");
      return;
    }
    status("loading", "Preparando asistente de voz", "Cargando el componente oficial de ElevenLabs. La primera carga puede demorar unos segundos.");
  }

  function watchDefinition(sequence) {
    if (!window.customElements || !customElements.whenDefined) {
      status("error", "Navegador no compatible", "Este navegador no ofrece los componentes web necesarios para cargar el asistente.");
      return;
    }
    Promise.race([
      customElements.whenDefined(widgetName),
      new Promise((resolve) => window.setTimeout(resolve, 15000))
    ]).then(() => {
      if (sequence !== checkSequence) return;
      evaluate();
      if (!widgetDefined() && !scriptFailed) {
        status("error", "El widget no respondió", "El script se descargó, pero el componente no quedó disponible. Probá recargar la página o revisar la configuración del agente.");
      }
    });
  }

  function attachScript(node) {
    scriptNode = node;
    node.addEventListener("load", () => {
      scriptFailed = false;
      evaluate();
      watchDefinition(checkSequence);
    }, { once: true });
    node.addEventListener("error", () => {
      scriptFailed = true;
      evaluate();
    }, { once: true });
  }

  function loadScript(force) {
    checkSequence += 1;
    const sequence = checkSequence;
    scriptFailed = false;
    evaluate();

    if (widgetDefined()) {
      evaluate();
      return;
    }

    if (!force) {
      const existing = document.querySelector("script[data-sharbis-elevenlabs]");
      if (existing) {
        attachScript(existing);
        watchDefinition(sequence);
        return;
      }
    }

    const old = document.querySelector("script[data-sharbis-elevenlabs]");
    if (old && old.parentNode) old.parentNode.removeChild(old);
    const node = document.createElement("script");
    node.src = scriptUrl;
    node.async = true;
    node.type = "text/javascript";
    node.dataset.sharbisElevenlabs = "true";
    attachScript(node);
    document.body.appendChild(node);
    watchDefinition(sequence);
  }

  function init() {
    const retry = $("voice-retry");
    if (retry) retry.addEventListener("click", () => loadScript(true));
    window.addEventListener("online", evaluate);
    window.addEventListener("offline", evaluate);
    document.addEventListener("visibilitychange", () => {
      if (document.visibilityState === "visible") evaluate();
    });
    loadScript(false);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init, { once: true });
  } else {
    init();
  }
})();
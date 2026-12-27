(() => {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const clock = $("local-clock");
  const date = $("local-date");
  const panel = $("diagnostics");
  const refresh = $("diagnostics-refresh");
  const diagnostics = [
    ["secure", "Conexión segura"],
    ["network", "Acceso a internet"],
    ["audio", "Audio para conversación"],
    ["wake", "Reconocimiento de palabra clave"]
  ];

  function updateClock() {
    const now = new Date();
    if (clock) clock.textContent = new Intl.DateTimeFormat("es-AR", {
      hour: "2-digit", minute: "2-digit", hour12: false
    }).format(now);
    if (date) date.textContent = new Intl.DateTimeFormat("es-AR", {
      weekday: "short", day: "2-digit", month: "short"
    }).format(now).toLocaleUpperCase("es-AR");
  }

  function setCheck(key, state, label) {
    const row = document.querySelector('[data-check="' + key + '"]');
    if (!row) return;
    row.dataset.state = state;
    const value = row.querySelector("b");
    if (value) value.textContent = label;
  }

  function runDiagnostics() {
    const secure = window.isSecureContext && location.protocol === "https:";
    setCheck("secure", secure ? "ok" : "bad", secure ? "HTTPS ACTIVO" : "REQUIERE HTTPS");
    const online = navigator.onLine;
    setCheck("network", online ? "ok" : "bad", online ? "CONECTIVIDAD DISPONIBLE" : "SIN CONEXIÓN");
    const audio = Boolean(navigator.mediaDevices && navigator.mediaDevices.getUserMedia && window.RTCPeerConnection);
    setCheck("audio", audio ? "ok" : "bad", audio ? "WEBRTC DISPONIBLE" : "NO DISPONIBLE");
    const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    setCheck("wake", Recognition ? "ok" : "warn", Recognition ? "API DISPONIBLE · REQUIERE PERMISO" : "NO COMPATIBLE · USÁ EL ORBE");
    const checked = $("diagnostics-checked");
    if (checked) checked.textContent = "COMPROBADO " + new Intl.DateTimeFormat("es-AR", {
      hour: "2-digit", minute: "2-digit", second: "2-digit"
    }).format(new Date());
  }

  if (panel) panel.addEventListener("toggle", () => {
    if (panel.open) runDiagnostics();
  });
  if (refresh) refresh.addEventListener("click", runDiagnostics);
  window.addEventListener("online", runDiagnostics);
  window.addEventListener("offline", runDiagnostics);
  updateClock();
  runDiagnostics();
  window.setInterval(updateClock, 30000);
})();
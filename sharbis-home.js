(() => {
  "use strict";

  const AGENT_ID = "agent_2801mat4w7ayf9cv0fgeyya18b61";
  const $ = (id) => document.getElementById(id);
  let ConversationAPI = null;
  let sdkReady = false;
  const sdkPromise = import("https://esm.sh/@elevenlabs/client")
    .then((sdk) => {
      if (!sdk || !sdk.Conversation) throw new Error("El SDK no expuso la interfaz Conversation.");
      ConversationAPI = sdk.Conversation;
      sdkReady = true;
      setState("SHARBIS ESTÁ EN ESPERA", "Tu asistente personal.");
      setConnection("SISTEMA LISTO");
      return true;
    })
    .catch((error) => {
      setState("NO SE PUDO CARGAR EL MOTOR DE VOZ", error && error.message ? error.message : "Revisá la conexión e intentá recargar.");
      setConnection("SDK NO DISPONIBLE");
      return false;
    });

  let session = null;
  let wakeRecognition = null;
  let wakeEnabled = false;
  let wakeRunning = false;
  let wakePendingStart = false;
  let restartTimer = null;
  let starting = false;
  let pageReady = true;

  const setText = (id, value) => { const el = $(id); if (el) el.textContent = value; };
  const setState = (label, detail = "") => {
    setText("agent-state", label);
    if (detail) setText("agent-detail", detail);
    document.body.dataset.state = label.toLowerCase().replace(/[^a-z0-9]+/g, "-");
  };
  const setConnection = (value) => setText("connection-state", value);
  const stopTracks = (stream) => stream?.getTracks?.().forEach((track) => track.stop());

  function updateControls() {
    const active = Boolean(session);
    $("orb-button")?.classList.toggle("is-active", active);
    $("orb-button")?.setAttribute("aria-label", active ? "Finalizar conversación con SHARBIS" : "Iniciar conversación con SHARBIS");
    setText("orb-hint", active ? "TOCÁ PARA FINALIZAR" : "TOCÁ PARA HABLAR");
    $("end-button")?.classList.toggle("is-visible", active);
    $("wake-toggle")?.classList.toggle("is-active", wakeEnabled);
    $("wake-toggle")?.setAttribute("aria-pressed", String(wakeEnabled));
    setText("wake-label", wakeEnabled ? "PALABRA CLAVE ACTIVA · DESACTIVAR" : "ACTIVAR «HOLA LLARBIS»");
    $("wake-indicator")?.classList.toggle("is-active", wakeEnabled);
  }

  async function requestMicPermission() {
    if (!navigator.mediaDevices?.getUserMedia) {
      throw new Error("Este navegador no permite acceder al micrófono desde esta página.");
    }
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    stopTracks(stream);
  }

  async function startConversation(fromWake = false) {
    if (session || starting) return;
    starting = true;
    const loaded = sdkReady || await sdkPromise;
    if (!loaded || !ConversationAPI) {
      starting = false;
      setState("MOTOR DE VOZ NO DISPONIBLE", "No se pudo cargar el SDK de ElevenLabs. Revisá la conexión y recargá la página.");
      setConnection("SDK NO DISPONIBLE");
      return;
    }
    stopRecognition();
    setState(fromWake ? "PALABRA CLAVE DETECTADA" : "CONECTANDO", "Estableciendo un canal seguro con ElevenLabs.");
    setConnection("INICIANDO SESIÓN");
    updateControls();

    try {
      // Iniciar desde el gesto del usuario: una solicitud getUserMedia previa
      // puede consumir la activación y hacer que Safari/Chrome móvil bloqueen el audio.
      if (!window.isSecureContext) throw new Error("El micrófono requiere HTTPS. Abrí SHARBIS desde su dirección segura.");
      if (!navigator.mediaDevices?.getUserMedia) throw new Error("Este navegador no habilita el micrófono. Probá con Safari o Chrome actualizado.");
      const ua = navigator.userAgent || "";
      const isIOS = /iPad|iPhone|iPod/.test(ua) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
      const isAndroid = /Android/i.test(ua);
      session = await ConversationAPI.startSession({
        agentId: AGENT_ID,
        connectionType: "webrtc",
        preferHeadphonesForIosDevices: isIOS,
        connectionDelay: { android: isAndroid ? 3000 : 0, ios: 0, default: 0 },
        onConnect: () => {
          setState("CONECTADO", "El canal de voz está conectado. Podés hablar.");
          setConnection("SESIÓN CONECTADA");
          updateControls();
        },
        onDisconnect: () => {
          session = null;
          starting = false;
          setState("CANAL FINALIZADO", "Cuando quieras, podés volver a hablar.");
          setConnection("SESIÓN DESCONECTADA");
          updateControls();
          scheduleRecognition();
        },
        onError: (error) => {
          const message = error?.message || String(error || "Error de conexión.");
          setState("NO SE PUDO CONECTAR", message);
          setConnection("ERROR DE SESIÓN");
        },
        onModeChange: (mode) => {
          if (mode?.mode === "speaking") setState("SHARBIS ESTÁ HABLANDO", "Podés interrumpirlo cuando quieras.");
          else if (mode?.mode === "listening") setState("TE ESTOY ESCUCHANDO", "Hablá con naturalidad.");
        }
      });
      setState("CONECTADO", "El canal de voz está conectado. Podés hablar.");
      setConnection("SESIÓN CONECTADA");
      updateControls();
    } catch (error) {
      session = null;
      const message = error?.message || String(error || "No se pudo iniciar la sesión.");
      if (fromWake) {
        setState("TE ESCUCHÉ, PERO NO PUDE ABRIR EL CANAL", "El navegador bloqueó el inicio automático. Tocá el círculo para iniciar la conversación.");
        setConnection("INICIO AUTOMÁTICO BLOQUEADO");
      } else {
        setState("NO SE PUDO INICIAR", message);
        setConnection("REVISAR MICRÓFONO O AGENTE");
      }
      updateControls();
      scheduleRecognition();
    } finally {
      starting = false;
    }
  }

  async function endConversation() {
    if (!session) return;
    const current = session;
    session = null;
    setState("CERRANDO CONVERSACIÓN", "Finalizando el canal de voz.");
    setConnection("FINALIZANDO");
    updateControls();
    try { await current.endSession(); }
    catch (error) {
      setState("CANAL CERRADO", error?.message || "La sesión se cerró con una advertencia.");
    }
    scheduleRecognition();
  }

  function normalize(text) {
    return String(text || "").toLocaleLowerCase("es")
      .normalize("NFD").replace(/[\u0300-\u036f]/g, "")
      .replace(/[^a-z0-9\s]/g, " ").replace(/\s+/g, " ").trim();
  }

  function isWakePhrase(text) {
    return /(^|\s)hola\s+(llarbis|sharbis|jarvis)(\s|$)/.test(normalize(text));
  }

  function stopRecognition() {
    if (restartTimer) clearTimeout(restartTimer);
    restartTimer = null;
    if (wakeRecognition && wakeRunning) {
      try { wakeRecognition.stop(); } catch (_) {}
    }
  }

  function scheduleRecognition() {
    if (!wakeEnabled || session || starting || document.hidden || !pageReady) return;
    clearTimeout(restartTimer);
    restartTimer = setTimeout(() => {
      if (!wakeEnabled || session || document.hidden) return;
      try { wakeRecognition?.start(); }
      catch (error) {
        if (error?.name !== "InvalidStateError") {
          setText("wake-state", "ESCUCHA INTERRUMPIDA · TOCÁ PARA REINTENTAR");
        }
      }
    }, 900);
  }

  function setupRecognition() {
    const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!Recognition) throw new Error("Este navegador no ofrece reconocimiento de voz continuo. Usá el círculo para iniciar.");
    if (wakeRecognition) return;

    const recognition = new Recognition();
    recognition.lang = "es-AR";
    recognition.continuous = true;
    recognition.interimResults = true;
    recognition.maxAlternatives = 4;

    recognition.onstart = () => {
      wakeRunning = true;
      setText("wake-state", "ESCUCHANDO LA FRASE DE ACTIVACIÓN");
      setState("SHARBIS ESTÁ EN ESPERA", "Decí «Hola Llarbis» para iniciar.");
      setConnection("ESCUCHA DE ACTIVACIÓN");
      updateControls();
    };

    recognition.onresult = (event) => {
      for (let i = event.resultIndex; i < event.results.length; i++) {
        const result = event.results[i];
        const transcript = Array.from(result).map((alt) => alt.transcript).join(" ");
        if (isWakePhrase(transcript)) {
          wakePendingStart = true;
          setText("wake-state", "FRASE RECONOCIDA · CONECTANDO");
          setState("HOLA. TE ESCUCHÉ.", "Preparando la conversación.");
          try { recognition.stop(); } catch (_) {}
          return;
        }
      }
    };

    recognition.onerror = (event) => {
      wakeRunning = false;
      if (event.error === "not-allowed" || event.error === "service-not-allowed") {
        wakeEnabled = false;
        setText("wake-state", "PERMISO DE MICRÓFONO DENEGADO");
        setState("NO TENGO PERMISO PARA ESCUCHAR", "Habilitá el micrófono en el navegador y volvé a intentarlo.");
        updateControls();
      } else if (event.error === "audio-capture") {
        wakeEnabled = false;
        setState("NO ENCUENTRO UN MICRÓFONO", "Conectá o habilitá un micrófono.");
        updateControls();
      } else if (event.error !== "no-speech" && event.error !== "aborted") {
        setText("wake-state", "ESCUCHA INTERRUMPIDA · REINTENTANDO");
      }
    };

    recognition.onend = () => {
      wakeRunning = false;
      if (wakePendingStart) {
        wakePendingStart = false;
        setTimeout(() => startConversation(true), 250);
      } else {
        scheduleRecognition();
      }
    };

    wakeRecognition = recognition;
  }

  async function toggleWake() {
    if (wakeEnabled) {
      wakeEnabled = false;
      wakePendingStart = false;
      stopRecognition();
      setText("wake-state", "PALABRA CLAVE DESACTIVADA");
      setState(session ? "CONECTADO" : "SHARBIS ESTÁ EN ESPERA", "La escucha por palabra clave está apagada.");
      setConnection(session ? "SESIÓN CONECTADA" : "ESCUCHA DESACTIVADA");
      updateControls();
      return;
    }

    try {
      setupRecognition();
      setText("wake-state", "SOLICITANDO PERMISO DEL MICRÓFONO");
      await requestMicPermission();
      wakeEnabled = true;
      updateControls();
      wakeRecognition.start();
    } catch (error) {
      wakeEnabled = false;
      setText("wake-state", "NO SE PUDO ACTIVAR LA ESCUCHA");
      setState("NO PUDE ACTIVAR «HOLA LLARBIS»", error?.message || "Revisá los permisos del micrófono.");
      setConnection("ESCUCHA NO ACTIVADA");
      updateControls();
    }
  }

  $("orb-button")?.addEventListener("click", () => session ? endConversation() : startConversation(false));
  $("end-button")?.addEventListener("click", endConversation);
  $("wake-toggle")?.addEventListener("click", toggleWake);

  document.addEventListener("visibilitychange", () => {
    if (document.hidden) stopRecognition();
    else scheduleRecognition();
  });
  window.addEventListener("offline", () => {
    stopRecognition();
    setState("SIN CONEXIÓN", "La conversación necesita internet para comunicarse con ElevenLabs.");
    setConnection("SIN CONEXIÓN");
  });
  window.addEventListener("online", () => {
    if (wakeEnabled) scheduleRecognition();
    else setState("SHARBIS ESTÁ EN ESPERA", "Conexión recuperada.");
  });

  setState("INICIALIZANDO", "Preparando el motor de conversación.");
  setConnection("CARGANDO MOTOR DE VOZ");
  updateControls();
  sdkPromise.then((ok) => {
    if (ok && !session) {
      setState("SHARBIS ESTÁ EN ESPERA", "Tu asistente personal.");
      setConnection("SISTEMA LISTO");
    }
  });
})();
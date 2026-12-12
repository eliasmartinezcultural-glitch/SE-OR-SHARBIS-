(function () {
"use strict";
const $ = id => document.getElementById(id);
const CITY = [-38.625782, -68.298646];
const AIC = [-38.599587, -68.389558];
let map, weatherLayer, hydroLayer, satelliteLayer, roadLayer, assetsLayer, fallbackLayer;
let dataCache = null, osmLoaded = false;

function safePopup(title, lines) {
  const box = document.createElement("div");
  const strong = document.createElement("strong");
  strong.textContent = title;
  box.appendChild(strong);
  (lines || []).forEach(line => {
    const p = document.createElement("div");
    p.textContent = line;
    box.appendChild(p);
  });
  return box;
}
function number(value, digits) {
  const n = Number(value);
  return Number.isFinite(n) ? n.toFixed(digits == null ? 1 : digits).replace(".", ",") : "s/d";
}
function weatherText(weather) {
  if (!weather || typeof weather !== "object") return "Observación sin detalle meteorológico.";
  const parts = [];
  const temp = weather.temp ?? weather.temperature;
  const humidity = weather.humidity ?? weather.hum;
  const wind = weather.wind_speed ?? weather.windSpeed ?? weather.windspeed;
  const description = weather.description ?? weather.weather_desc ?? weather.desc;
  if (temp != null) parts.push("Temperatura: " + number(temp, 1) + " °C");
  if (humidity != null) parts.push("Humedad: " + number(humidity, 0) + " %");
  if (wind != null) parts.push("Viento: " + number(wind, 1) + " km/h");
  if (description) parts.push(String(description));
  return parts.length ? parts.join(" · ") : "La estación informa una observación sin campos interpretables.";
}
function initMap() {
  const holder = $("geo-map");
  if (!holder || !window.L) {
    if (holder) holder.textContent = "No se pudo cargar la biblioteca cartográfica. Consultá las fuentes oficiales debajo del mapa.";
    $("geo-map-status").textContent = "Cartografía no disponible";
    return false;
  }
  holder.replaceChildren();
  map = L.map(holder, { scrollWheelZoom: false, preferCanvas: true }).setView(CITY, 10);
  const ign = L.tileLayer("https://wms.ign.gob.ar/geoserver/gwc/service/tms/1.0.0/capabaseargenmap@EPSG%3A3857@png/{z}/{x}/{-y}.png", {
    minZoom: 4, maxZoom: 18, attribution: "Cartografía © IGN Argentina"
  });
  fallbackLayer = L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 19, attribution: "© OpenStreetMap contributors"
  });
  ign.addTo(map);
  ign.on("tileerror", function () {
    if (!map.hasLayer(fallbackLayer)) fallbackLayer.addTo(map);
  });
  L.circleMarker(CITY, { radius: 8, color: "#173f35", weight: 2, fillColor: "#b9e4d2", fillOpacity: 1 })
    .addTo(map).bindPopup(safePopup("San Patricio del Chañar", ["Referencia municipal · coordenada de gobierno local.", "No representa el límite del ejido municipal."]));
  weatherLayer = L.layerGroup().addTo(map);
  hydroLayer = L.layerGroup().addTo(map);
  satelliteLayer = L.tileLayer.wms("https://geoservicios.conae.gov.ar/geoserver/GeoServiciosCONAE/wms", {
    layers: "GeoServiciosCONAE:FocosDeCalorVIIRS", format: "image/png", transparent: true,
    version: "1.1.1", opacity: 0.72, attribution: "CONAE · focos de calor VIIRS"
  });
  roadLayer = L.layerGroup();
  assetsLayer = L.layerGroup();
  map.on("load", function () {});
  setTimeout(function () { map.invalidateSize(); }, 250);
  return true;
}
function renderWeather(payload) {
  weatherLayer.clearLayers();
  const items = payload && payload.weather && payload.weather.items || [];
  items.forEach(item => {
    const marker = L.circleMarker([item.lat, item.lon], {
      radius: 6, color: "#164c70", weight: 2, fillColor: "#68b9e8", fillOpacity: 0.9
    });
    let observed = "Hora de observación no informada por el registro.";
    if (item.updated != null) {
      const stamp = Number(item.updated);
      observed = "Actualización del servicio: " + (Number.isFinite(stamp) && stamp > 1000000000
        ? new Date(stamp * 1000).toLocaleString("es-AR", { timeZone: "America/Argentina/Buenos_Aires" })
        : String(item.updated));
    }
    marker.bindPopup(safePopup(item.name || "Estación SMN", [
      item.distance_km != null ? "Distancia aproximada: " + number(item.distance_km, 1) + " km" : "",
      weatherText(item.weather), observed
    ].filter(Boolean)));
    weatherLayer.addLayer(marker);
  });
  const forecasts = payload && payload.forecast && payload.forecast.items || [];
  forecasts.forEach(item => {
    const lat = Number(item.lat), lon = Number(item.lon);
    if (!Number.isFinite(lat) || !Number.isFinite(lon)) return;
    const w = item.weather || {};
    const lines = [];
    if (w.morning_temp != null) lines.push("Mañana: " + number(w.morning_temp, 0) + " °C · " + (w.morning_desc || ""));
    if (w.afternoon_temp != null) lines.push("Tarde: " + number(w.afternoon_temp, 0) + " °C · " + (w.afternoon_desc || ""));
    const forecastMarker = L.circleMarker([lat, lon], {
      radius: 7, color: "#7b5720", weight: 2, fillColor: "#f3b65f", fillOpacity: 0.9
    });
    forecastMarker.bindPopup(safePopup("Pronóstico SMN · " + (item.name || "localidad"), lines.length ? lines : ["Pronóstico sin detalle legible."]));
    weatherLayer.addLayer(forecastMarker);
  });
  $("geo-weather-count").textContent = String(items.length) + " estaciones cercanas" + (forecasts.length ? " · pronóstico local disponible" : "");
  const weatherStatus = payload && payload.weather && payload.weather.status;
  $("geo-weather-detail").textContent = items.length
    ? "La más próxima: " + items[0].name + " · " + number(items[0].distance_km, 1) + " km. No equivale a medición dentro de la localidad."
    : weatherStatus === "unavailable"
      ? "El servicio SMN no respondió en la última sincronización. No interpretar esto como ausencia de fenómenos."
      : weatherStatus === "stale"
        ? "Se conserva una lectura anterior; verificar su antigüedad antes de usarla."
        : "El servicio no devolvió estaciones próximas en el radio consultado.";
  $("geo-weather-date").textContent = "Consulta: " + (payload.weather.retrieved_at || "sin fecha");
}
function renderHydrology(payload) {
  hydroLayer.clearLayers();
  const reading = payload && payload.hydrology && payload.hydrology.reading;
  const marker = L.circleMarker(AIC, { radius: 8, color: "#075b55", weight: 2, fillColor: "#5ed5c2", fillOpacity: 0.95 });
  const lines = ["Estación AIC · ubicación publicada."];
  if (reading && reading.level_m != null) lines.push("Altura: " + number(reading.level_m, 2) + " m");
  if (reading && reading.mean_daily_flow_m3s != null) lines.push("Caudal medio diario: " + number(reading.mean_daily_flow_m3s, 1) + " m³/s");
  if (reading && reading.source_updated) lines.push("Última actualización publicada: " + reading.source_updated);
  if (!reading) lines.push("Lectura no sincronizada; abrir fuente oficial.");
  marker.bindPopup(safePopup("Compensador El Chañar", lines));
  hydroLayer.addLayer(marker);
  $("geo-aic-level").textContent = reading && reading.level_m != null ? number(reading.level_m, 2) + " m" : "Sin lectura";
  $("geo-aic-flow").textContent = reading && reading.mean_daily_flow_m3s != null
    ? "Caudal medio diario: " + number(reading.mean_daily_flow_m3s, 1) + " m³/s"
    : "No hay lectura sincronizada disponible.";
  $("geo-aic-date").textContent = reading && reading.source_updated ? "Actualización de la fuente: " + reading.source_updated : "Consultar el registro oficial antes de interpretar.";
}
function renderExposure(payload) {
  const exposure = payload && payload.exposure || {};
  const zones = Number(exposure.reference_zones_pending_georeference || 0);
  const institutions = Number(exposure.institution_records_pending_georeference || 0);
  $("geo-exposure-count").textContent = "0 activos georreferenciados";
  $("geo-exposure-detail").textContent = zones + " referencias territoriales y " + institutions + " registros institucionales pendientes de ubicación validada.";
  $("geo-exposure-note").textContent = "Sin polígonos oficiales no se estiman habitantes, edificios, chacras ni servicios expuestos.";
  $("geo-osm-assets").textContent = "Equipamientos comunitarios OSM: " + (assetsLayer ? assetsLayer.getLayers().length : 0) + " · no verificados como inventario oficial.";
}
function renderStatus(payload) {
  const statuses = [];
  ["weather", "hydrology"].forEach(key => {
    const item = payload && payload[key];
    statuses.push(key === "weather" ? "SMN: " + (item && item.status || "s/d") : "AIC: " + (item && item.status || "s/d"));
  });
  $("geo-map-status").textContent = statuses.join(" · ");
  $("geo-updated").textContent = payload && payload.generated_at
    ? "Sincronizado " + new Intl.DateTimeFormat("es-AR", { dateStyle: "short", timeStyle: "short", timeZone: "America/Argentina/Buenos_Aires" }).format(new Date(payload.generated_at))
    : "Sin sincronización";
}
async function loadOSM() {
  if (osmLoaded) return;
  osmLoaded = true;
  $("geo-map-status").textContent = "Consultando caminos y equipamientos OpenStreetMap…";
  const bbox = "(-38.76,-68.50,-38.50,-68.12)";
  const query = '[out:json][timeout:35];way["highway"]' + bbox + ';out geom;node["amenity"~"school|hospital|clinic|fire_station|police|community_centre|social_facility|kindergarten"]' + bbox + ';out;way["amenity"~"school|hospital|clinic|fire_station|police|community_centre|social_facility|kindergarten"]' + bbox + ';out center;';
  try {
    const response = await fetch("https://overpass-api.de/api/interpreter?data=" + encodeURIComponent(query));
    if (!response.ok) throw new Error("HTTP " + response.status);
    const payload = await response.json();
    let roads = 0, assets = 0;
    (payload.elements || []).forEach(item => {
      const tags = item.tags || {};
      if (tags.highway && Array.isArray(item.geometry)) {
        const coords = item.geometry.map(point => [point.lat, point.lon]);
        if (coords.length >= 2) {
          const major = ["motorway", "trunk", "primary", "secondary", "tertiary"].includes(String(tags.highway));
          const line = L.polyline(coords, {
            color: major ? "#c28a39" : "#8c9d9b", weight: major ? 3 : 1.4,
            opacity: major ? 0.9 : 0.65
          });
          line.bindPopup(safePopup(tags.name || tags.ref || "Tramo vial OpenStreetMap", [
            "Clase cartográfica: " + String(tags.highway),
            "Cartografía comunitaria: no confirma estado, cortes ni transitabilidad."
          ]));
          roadLayer.addLayer(line);
          roads++;
        }
      }
      if (tags.amenity) {
        const point = item.type === "node" ? { lat: item.lat, lon: item.lon } : item.center;
        if (point && Number.isFinite(Number(point.lat)) && Number.isFinite(Number(point.lon))) {
          const marker = L.circleMarker([Number(point.lat), Number(point.lon)], {
            radius: 6, color: "#6a4d22", weight: 2, fillColor: "#f3c477", fillOpacity: 0.95
          });
          marker.bindPopup(safePopup(tags.name || "Equipamiento sin nombre en OSM", [
            "Tipo mapeado: " + String(tags.amenity),
            "Referencia OpenStreetMap; verificar existencia, función y ubicación con fuente oficial."
          ]));
          assetsLayer.addLayer(marker);
          assets++;
        }
      }
    });
    $("geo-osm-assets").textContent = "Equipamientos comunitarios OSM: " + assets + " · no verificados como inventario oficial.";
    $("geo-map-status").textContent = "OpenStreetMap: " + roads + " tramos viales · " + assets + " equipamientos mapeados";
  } catch (error) {
    $("geo-map-status").textContent = "OpenStreetMap no respondió; se conserva la cartografía base.";
    $("geo-osm-assets").textContent = "Consulta OSM no disponible. No interpretar como ausencia de equipamientos.";
    osmLoaded = false;
  }
}
async function refresh() {
  if (!map || !weatherLayer || !hydroLayer) return;
  const button = $("geo-refresh");
  if (button) { button.disabled = true; button.textContent = "Consultando…"; }
  try {
    const response = await fetch("data/geointeligencia.json?ts=" + Date.now(), { cache: "no-store" });
    if (!response.ok) throw new Error("HTTP " + response.status);
    dataCache = await response.json();
    renderWeather(dataCache);
    renderHydrology(dataCache);
    renderExposure(dataCache);
    renderStatus(dataCache);
  } catch (error) {
    $("geo-map-status").textContent = "No se pudo leer la sincronización de datos.";
    $("geo-updated").textContent = "Datos no disponibles";
  } finally {
    if (button) { button.disabled = false; button.textContent = "↻ Actualizar datos"; }
  }
}
function bindControls() {
  $("layer-weather").addEventListener("change", e => e.target.checked ? map.addLayer(weatherLayer) : map.removeLayer(weatherLayer));
  $("layer-hydro").addEventListener("change", e => e.target.checked ? map.addLayer(hydroLayer) : map.removeLayer(hydroLayer));
  $("layer-satellite").addEventListener("change", e => e.target.checked ? map.addLayer(satelliteLayer) : map.removeLayer(satelliteLayer));
  $("layer-roads").addEventListener("change", async e => {
    if (e.target.checked) {
      await loadOSM();
      if (roadLayer.getLayers().length) map.addLayer(roadLayer);
    } else map.removeLayer(roadLayer);
  });
  $("layer-assets").addEventListener("change", async e => {
    if (e.target.checked) {
      await loadOSM();
      if (assetsLayer.getLayers().length) map.addLayer(assetsLayer);
    } else map.removeLayer(assetsLayer);
  });
  $("geo-refresh").addEventListener("click", refresh);
}
if (initMap()) {
  bindControls();
  refresh();
}
window.SharbisGeo = { refresh: refresh };
})();
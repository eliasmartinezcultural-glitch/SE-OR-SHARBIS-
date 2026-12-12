(function(){
"use strict";
const root=document.getElementById("matrix-rows");if(!root)return;
const $=id=>document.getElementById(id);
const categories=["TODAS","AGUA","TELECOM","RUTAS","AEREA","AVIACION","ENERGIA","SISMOS","SALUD","MARCO LEGAL","RIESGOS","TERRITORIO","POBLACION","PRODUCCION","AMBIENTE","EDUCACION","MOVILIDAD","CLIMA","CULTURA","DEPORTE","SERVICIOS"];
const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const fmtDate=s=>{if(!s)return "fecha no informada";let d;if(typeof s==="string"&&/^\d{1,2}\/\d{1,2}\/\d{4}$/.test(s)){const p=s.split("/").map(Number);d=new Date(p[2],p[1]-1,p[0]);}else d=new Date(s);return Number.isNaN(d.getTime())?"fecha no informada":new Intl.DateTimeFormat("es-AR",{day:"2-digit",month:"short",hour:"2-digit",minute:"2-digit",timeZone:"America/Argentina/Buenos_Aires"}).format(d);};
const statusClass=s=>/Automatizada|Capa geográfica oficial|Capa oficial disponible|Consulta oficial|Directorio oficial|Cartografía oficial|Texto normativo|Publicación oficial|Datos observados|Servicio oficial|Catálogo de datos/i.test(s)?"verified":/Pendiente|Sin feed|Sin serie|A verificar|Parcial|por completar|a confirmar|Intermitente/i.test(s)?"pending":"documental";
function liveState(status){if(status==="ok")return ["LECTURA","reading"];if(status==="stale")return ["ATRASADO","missing"];return ["SIN DATO","missing"];}
function getLive(id,geo){
 const w=geo?.weather||{};
 if(id!=="SPC-003")return null;
 const fresh=(w.items||[]).filter(item=>item.fresh===true);
 if(!fresh.length)return null;
 const nearest=fresh.slice().sort((a,b)=>(a.distance_km??9999)-(b.distance_km??9999))[0];
 const wx=nearest.weather||{},values=[];
 const temp=wx.temp??wx.temperature,humidity=wx.humidity??wx.hum,wind=wx.wind_speed??wx.windSpeed??wx.windspeed;
 if(temp!=null)values.push(Number(temp).toLocaleString("es-AR")+" °C");
 if(humidity!=null)values.push(Number(humidity).toLocaleString("es-AR")+" % HR");
 if(wind!=null)values.push(Number(wind).toLocaleString("es-AR")+" km/h");
 return {value:fresh.length+" muestras vigentes",state:"MUESTRA HORARIA",kind:"reading",
  report:"Estación más cercana: "+(nearest.name||"SMN")+" · "+(nearest.distance_km??"s/d")+" km. "+(values.length?values.join(" · "):"El servicio no entregó variables meteorológicas interpretables.")+". La observación no representa cada barrio.",
  updated:nearest.observed_at,link:w.source_url||"https://ws.smn.gob.ar/map_items/weather"};
}
function summaryFor(r){
 const s=(r.status||"").toLowerCase();
 if(/censo|2022/.test(s))return "Dato estructural de referencia; no describe la situación en tiempo real.";
 if(/pendiente|sin feed|sin serie|a verificar|parcial|no disponible/.test(s))return "No hay una medición local validada incorporada. Se conserva como tarea de investigación.";\n if(/complementaria|no horaria|pronóstico/.test(s))return "Referencia útil, pero no es una muestra observada con actualización horaria; queda fuera del tablero operativo.";
 if(/automatizada|observad/.test(s))return "La ficha está vinculada a una fuente automatizada; consultá el estado y la fecha de la lectura.";
 if(/texto normativo|publicación oficial/.test(s))return "Referencia documental. Para interpretarla hay que revisar el texto original y su vigencia.";
 return "Fuente identificada; falta incorporar una serie local verificable para emitir un estado cuantitativo.";
}
function cardStatus(r,live){
 if(live)return [live.state,live.kind];
 const s=(r.status||"").toLowerCase();
 if(/pendiente|sin feed|sin serie|a verificar|parcial|no disponible|intermitente/.test(s))return ["PENDIENTE","pending"];
 if(/censo|2022/.test(s))return ["HISTÓRICO","documental"];
 if(/automatizada|observad/.test(s))return ["AUTOMÁTICA","verified"];
 if(/oficial|normativo|cartografía/.test(s))return ["FUENTE","verified"];
 return ["DOCUMENTAL","documental"];
}
function featuredCard(title,value,state,kind,report,source,updated,url){
 return '<article class="live-card '+(kind==="reading"?"is-reading":kind==="missing"?"is-missing":"")+'"><div class="live-card-top"><small>'+esc(source)+'</small><span class="live-pill '+(kind==="reading"?"reading":kind==="missing"?"missing":"")+'">'+esc(state)+'</span></div><h3>'+esc(title)+'</h3><div class="live-value">'+esc(value)+'</div><p class="live-report">'+esc(report)+'</p><div class="live-card-foot"><span>'+esc(updated||"Actualización no informada")+'</span><a href="'+esc(url||"#")+'" target="_blank" rel="noopener">Fuente ↗</a></div></article>';
}
function render(data,geo){
 const records=data.records||[];const q=$("matrix-search").value.trim().toLowerCase();const cat=$("matrix-category").value;
 const rows=records.filter(r=>(cat==="TODAS"||r.category===cat)&&(!q||[r.variable,r.source,r.coverage,r.status,r.caveat,r.category].join(" ").toLowerCase().includes(q)));
 $("matrix-total").textContent=records.length;$("matrix-visible").textContent=rows.length;$("matrix-cats").textContent=new Set(records.map(r=>r.category)).size;
 const auto=records.filter(r=>getLive(r.id,geo)?.kind==="reading").length;$("matrix-verified").textContent=auto;
 root.innerHTML=rows.map(r=>{
  const live=getLive(r.id,geo),[state,kind]=cardStatus(r,live);
  const value=live?live.value:(/censo|2022/i.test(r.status)?"Dato censal":/pendiente|sin feed|sin serie|a verificar|parcial/i.test(r.status)?"Sin dato local":"Sin lectura automática");
  const report=live?live.report:summaryFor(r);
  const updated=live?.updated?fmtDate(live.updated):"Actualización no incorporada";
  return '<article class="matrix-card"><div class="matrix-card-top"><span class="matrix-card-category">'+esc(r.category)+'</span><span class="matrix-status '+(kind==="reading"?"verified":kind==="missing"?"pending":kind)+'">'+esc(state)+'</span></div><h3>'+esc(r.variable)+'</h3><div class="matrix-card-source">'+esc(r.source)+'</div><div class="matrix-reading"><strong>'+esc(value)+'</strong><span>'+esc(updated)+'</span></div><small class="matrix-micro">'+esc(report)+'</small><details class="matrix-detail"><summary>Ver microreporte y limitaciones</summary><p><b>Cobertura:</b> '+esc(r.coverage)+'</p><p><b>Lectura:</b> '+esc(report)+'</p><p><b>Precaución:</b> '+esc(r.caveat)+'</p></details><div class="matrix-card-bottom"><small>'+esc(r.id)+'</small><a href="'+esc(live?.link||r.url)+'" target="_blank" rel="noopener">Abrir fuente ↗</a></div></article>';
 }).join("")||'<div class="matrix-loading">No hay fichas para ese filtro. Probá otra palabra.</div>';
 $("matrix-count-label").textContent=rows.length+" fichas visibles de "+records.length+" variables catalogadas. Solo las variables con valor y fecha de fuente se muestran como lecturas.";
 const h=geo?.hydrology||{},w=geo?.weather||{},f=geo?.forecast||{};
 const fresh=(w.items||[]).filter(item=>item.fresh===true);
 const readingCount=Number(w.fresh_count||fresh.length||0);
 const unavailable=w.status==="ok"?0:1;
 $("live-total").textContent="1";$("live-readings").textContent=readingCount;$("live-unavailable").textContent=unavailable;
 $("live-updated").textContent=geo?.generated_at?"Última consulta: "+fmtDate(geo.generated_at):"Sin sincronización";
 const cards=fresh.slice(0,6).map(item=>{
  const wx=item.weather||{},values=[];
  const temp=wx.temp??wx.temperature,humidity=wx.humidity??wx.hum,wind=wx.wind_speed??wx.windSpeed??wx.windspeed;
  if(temp!=null)values.push(Number(temp).toLocaleString("es-AR")+" °C");
  if(humidity!=null)values.push(Number(humidity).toLocaleString("es-AR")+" % HR");
  if(wind!=null)values.push(Number(wind).toLocaleString("es-AR")+" km/h");
  return featuredCard(item.name||"Estación SMN",values.join(" · ")||"Muestra recibida", "MUESTRA HORARIA","reading",
   "Observación registrada hace "+(item.age_minutes??"s/d")+" minutos · "+(item.distance_km??"s/d")+" km de San Patricio del Chañar. No representa cada barrio.",
   "SMN · estación",item.observed_at,w.source_url||"https://ws.smn.gob.ar/map_items/weather");
 });
 if(!cards.length)cards.push(featuredCard("Observaciones meteorológicas","Sin muestra horaria vigente",w.status==="stale"?"ATRASADO":"SIN DATO","missing",
  w.error?"El servicio SMN no respondió: "+w.error:"No hay estaciones cercanas con una marca temporal verificable de hasta 90 minutos. No se interpreta como ausencia de fenómenos.",
  "SMN · estaciones",fmtDate(w.retrieved_at),w.source_url||"https://ws.smn.gob.ar/map_items/weather"));
 $("live-featured").innerHTML=cards.join("");
}
let catalogue=null,searchBound=false;
async function loadTerritoryData(){
 const stamp=Date.now();
 const [data,geo]=await Promise.all([
  fetch("data/territorio-fuentes.json?ts="+stamp,{cache:"no-store"}).then(r=>{if(!r.ok)throw Error("catálogo "+r.status);return r.json()}),
  fetch("data/geointeligencia.json?ts="+stamp,{cache:"no-store"}).then(r=>{if(!r.ok)throw Error("geointeligencia "+r.status);return r.json()}).catch(()=>null)
 ]);
 catalogue=data;
 $("matrix-updated").textContent="Catálogo: "+(data.updated_at||"sin fecha");
 const select=$("matrix-category");
 if(!searchBound){select.innerHTML=categories.map(c=>'<option value="'+c+'">'+(c==="TODAS"?"Todas las áreas":c)+'</option>').join("");$("matrix-search").addEventListener("input",()=>render(catalogue,window.__sharbisGeo||null));select.addEventListener("change",()=>render(catalogue,window.__sharbisGeo||null));searchBound=true;}
 window.__sharbisGeo=geo;render(data,geo);
}
loadTerritoryData().catch(()=>{root.innerHTML='<div class="matrix-loading">No se pudo cargar el catálogo. Consultá el repositorio.</div>';});
window.setInterval(()=>loadTerritoryData().catch(()=>{}),5*60*1000);
window.addEventListener("focus",()=>loadTerritoryData().catch(()=>{}));
})();
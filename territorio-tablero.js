(function(){
"use strict";
const root=document.getElementById("matrix-rows");if(!root)return;
const $=id=>document.getElementById(id);
const categories=["TODAS","AGUA","TELECOM","RUTAS","AEREA","AVIACION","ENERGIA","SISMOS","SALUD","MARCO LEGAL","RIESGOS","TERRITORIO","POBLACION","PRODUCCION","AMBIENTE","EDUCACION","MOVILIDAD","CLIMA","CULTURA","DEPORTE","SERVICIOS"];
const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const fmtDate=s=>{if(!s)return "fecha no informada";let d;if(typeof s==="string"&&/^\\d{1,2}\\/\\d{1,2}\\/\\d{4}$/.test(s)){const p=s.split("/").map(Number);d=new Date(p[2],p[1]-1,p[0]);}else d=new Date(s);return Number.isNaN(d.getTime())?"fecha no informada":new Intl.DateTimeFormat("es-AR",{day:"2-digit",month:"short",hour:"2-digit",minute:"2-digit",timeZone:"America/Argentina/Buenos_Aires"}).format(d);};
const statusClass=s=>/Automatizada|Capa geográfica oficial|Capa oficial disponible|Consulta oficial|Directorio oficial|Cartografía oficial|Texto normativo|Publicación oficial|Datos observados|Servicio oficial|Catálogo de datos/i.test(s)?"verified":/Pendiente|Sin feed|Sin serie|A verificar|Parcial|por completar|a confirmar/i.test(s)?"pending":"documental";
function liveState(status){if(status==="ok")return ["LECTURA","reading"];if(status==="stale")return ["ATRASADO","missing"];return ["SIN DATO","missing"];}
function getLive(id,geo){
 const h=geo?.hydrology?.reading||{},w=geo?.weather||{},f=geo?.forecast||{};
 if(id==="SPC-001")return geo?.hydrology?.status==="ok"&&h.level_m!=null?{value:Number(h.level_m).toLocaleString("es-AR")+" m",state:"LECTURA",kind:"reading",report:"Última altura publicada por AIC en la estación Compensador El Chañar. No se asigna normal/alto/bajo: no hay umbral local validado en esta ficha.",updated:h.source_updated||geo.hydrology.retrieved_at,link:h.source_url}:geo?.hydrology?.status==="stale"&&h.level_m!=null?{value:Number(h.level_m).toLocaleString("es-AR")+" m",state:"ATRASADO",kind:"missing",report:"Se conserva la última lectura válida. No representa el estado actual hasta una nueva consulta.",updated:geo.hydrology.retrieved_at,link:h.source_url}:{value:"Sin lectura",state:"SIN DATO",kind:"missing",report:"La consulta no entregó una medición utilizable. Esto no significa que el río esté en un nivel normal ni que no exista riesgo.",link:"https://www.aic.gob.ar/"};
 if(id==="SPC-002")return geo?.hydrology?.status==="ok"&&h.mean_daily_flow_m3s!=null?{value:Number(h.mean_daily_flow_m3s).toLocaleString("es-AR")+" m³/s",state:"LECTURA",kind:"reading",report:"Caudal medio diario informado por AIC; es un promedio diario, no un caudal instantáneo ni un umbral de alerta.",updated:h.source_updated||geo.hydrology.retrieved_at,link:h.source_url}:{value:"Sin lectura",state:geo?.hydrology?.status==="stale"?"ATRASADO":"SIN DATO",kind:"missing",report:"No hay un promedio diario actualizado disponible para esta consulta.",link:"https://www.aic.gob.ar/"};
 if(id==="SPC-003")return {value:w.items?.length?String(w.items.length)+" estaciones":"Sin observación",state:w.status==="ok"?"REFERENCIA":w.status==="stale"?"ATRASADO":"SIN DATO",kind:w.status==="ok"?"reading":"missing",report:w.status==="ok"?"Estaciones meteorológicas cercanas consultadas; cada estación conserva su distancia y hora. No equivale a una medición dentro de cada barrio.":"El servicio SMN no respondió o no entregó estaciones cercanas. No se interpreta como ausencia de lluvia o de riesgo.",updated:w.retrieved_at,link:w.source_url||"https://ws.smn.gob.ar/map_items/weather"};
 if(id==="SPC-004")return {value:f.items?.length?String(f.items.length)+" pronósticos":"Sin pronóstico",state:f.status==="ok"?"PRONÓSTICO":f.status==="stale"?"ATRASADO":"SIN DATO",kind:f.status==="ok"?"reading":"missing",report:f.status==="ok"?"Pronóstico publicado para la localidad; es una previsión y no una observación medida.":"No hay pronóstico local utilizable en la última consulta. No se reemplaza por datos de otra localidad.",updated:f.retrieved_at,link:f.source_url||"https://ws.smn.gob.ar/map_items/forecast/1"};
 return null;
}
function summaryFor(r){
 const s=(r.status||"").toLowerCase();
 if(/censo|2022/.test(s))return "Dato estructural de referencia; no describe la situación en tiempo real.";
 if(/pendiente|sin feed|sin serie|a verificar|parcial|no disponible/.test(s))return "No hay una medición local validada incorporada. Se conserva como tarea de investigación.";
 if(/automatizada|observad/.test(s))return "La ficha está vinculada a una fuente automatizada; consultá el estado y la fecha de la lectura.";
 if(/texto normativo|publicación oficial/.test(s))return "Referencia documental. Para interpretarla hay que revisar el texto original y su vigencia.";
 return "Fuente identificada; falta incorporar una serie local verificable para emitir un estado cuantitativo.";
}
function cardStatus(r,live){
 if(live)return [live.state,live.kind];
 const s=(r.status||"").toLowerCase();
 if(/pendiente|sin feed|sin serie|a verificar|parcial|no disponible/.test(s))return ["PENDIENTE","pending"];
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
 const auto=records.filter(r=>getLive(r.id,geo)).length;$("matrix-verified").textContent=auto;
 root.innerHTML=rows.map(r=>{
  const live=getLive(r.id,geo),[state,kind]=cardStatus(r,live);
  const value=live?live.value:(/censo|2022/i.test(r.status)?"Dato censal":/pendiente|sin feed|sin serie|a verificar|parcial/i.test(r.status)?"Sin dato local":"Sin lectura automática");
  const report=live?live.report:summaryFor(r);
  const updated=live?.updated?fmtDate(live.updated):"Actualización no incorporada";
  return '<article class="matrix-card"><div class="matrix-card-top"><span class="matrix-card-category">'+esc(r.category)+'</span><span class="matrix-status '+(kind==="reading"?"verified":kind==="missing"?"pending":kind)+'">'+esc(state)+'</span></div><h3>'+esc(r.variable)+'</h3><div class="matrix-card-source">'+esc(r.source)+'</div><div class="matrix-reading"><strong>'+esc(value)+'</strong><span>'+esc(updated)+'</span></div><small class="matrix-micro">'+esc(report)+'</small><details class="matrix-detail"><summary>Ver microreporte y limitaciones</summary><p><b>Cobertura:</b> '+esc(r.coverage)+'</p><p><b>Lectura:</b> '+esc(report)+'</p><p><b>Precaución:</b> '+esc(r.caveat)+'</p></details><div class="matrix-card-bottom"><small>'+esc(r.id)+'</small><a href="'+esc(live?.link||r.url)+'" target="_blank" rel="noopener">Abrir fuente ↗</a></div></article>';
 }).join("")||'<div class="matrix-loading">No hay fichas para ese filtro. Probá otra palabra.</div>';
 $("matrix-count-label").textContent=rows.length+" fichas visibles de "+records.length+" variables catalogadas. Solo las variables con valor y fecha de fuente se muestran como lecturas.";
 const h=geo?.hydrology||{},w=geo?.weather||{},f=geo?.forecast||{};
 const hydOk=h.status==="ok"&&h.reading;
 const readingCount=(hydOk?Object.values(h.reading).filter(x=>typeof x==="number").length:0)+(w.status==="ok"?w.items?.length||0:0)+(f.status==="ok"?f.items?.length||0:0);
 const unavailable=[w.status,f.status].filter(s=>s!=="ok").length+(h.status==="unavailable"?1:0);
 $("live-total").textContent=records.length;$("live-readings").textContent=readingCount;$("live-unavailable").textContent=unavailable;
 $("live-updated").textContent=geo?.generated_at?"Última consulta: "+fmtDate(geo.generated_at):"Sin sincronización";
 const hydro=h.reading||{};
 $("live-featured").innerHTML=[
  featuredCard("Altura en Compensador El Chañar",hydro.level_m!=null?Number(hydro.level_m).toLocaleString("es-AR")+" m":"Sin lectura",hydro.level_m!=null?(h.status==="stale"?"ATRASADO":"LECTURA"): "SIN DATO",h.status==="ok"&&hydro.level_m!=null?"reading":"missing",hydro.level_m!=null?"Lectura de estación AIC. Sin umbral local validado: no se clasifica como normal, alto o bajo.":"No hay una lectura utilizable. No equivale a nivel normal ni a ausencia de riesgo.","AIC · estación local",hydro.source_updated||fmtDate(h.retrieved_at),hydro.source_url||"https://www.aic.gob.ar/"),
  featuredCard("Caudal medio diario",hydro.mean_daily_flow_m3s!=null?Number(hydro.mean_daily_flow_m3s).toLocaleString("es-AR")+" m³/s":"Sin lectura",hydro.mean_daily_flow_m3s!=null?(h.status==="stale"?"ATRASADO":"LECTURA"):"SIN DATO",h.status==="ok"&&hydro.mean_daily_flow_m3s!=null?"reading":"missing","Promedio diario publicado. No es un valor instantáneo ni un umbral de alerta.","AIC · estación local",hydro.source_updated||fmtDate(h.retrieved_at),hydro.source_url||"https://www.aic.gob.ar/"),
  featuredCard("Observación meteorológica",w.items?.length?String(w.items.length)+" estaciones":"Sin observación",w.status==="ok"?"REFERENCIA":w.status==="stale"?"ATRASADO":"SIN DATO",w.status==="ok"?"reading":"missing",w.status==="ok"?"Estaciones cercanas con distancia y hora; no representan cada barrio.":"SMN no entregó datos utilizables. No significa que no llueva ni que no haya riesgo.","SMN · estaciones",fmtDate(w.retrieved_at),w.source_url||"https://ws.smn.gob.ar/map_items/weather"),
  featuredCard("Pronóstico local",f.items?.length?String(f.items.length)+" pronósticos":"Sin pronóstico",f.status==="ok"?"PRONÓSTICO":f.status==="stale"?"ATRASADO":"SIN DATO",f.status==="ok"?"reading":"missing",f.status==="ok"?"Previsión para el área identificada; no es una medición observada.":"No hay pronóstico local utilizable; no se sustituyó con datos de otra localidad.","SMN · pronóstico",fmtDate(f.retrieved_at),f.source_url||"https://ws.smn.gob.ar/map_items/forecast/1")
 ].join("");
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
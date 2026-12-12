(() => {
"use strict";
const owner="eliasmartinezcultural-glitch", repo="SE-OR-SHARBIS-";
const api="https://api.github.com/repos/"+owner+"/"+repo;
const raw="https://raw.githubusercontent.com/"+owner+"/"+repo+"/main/";
const $=id=>document.getElementById(id);
const set=(id,value)=>{const el=$(id);if(el)el.textContent=value;};
const fmt=value=>value?new Intl.DateTimeFormat("es-AR",{day:"2-digit",month:"short",hour:"2-digit",minute:"2-digit",timeZone:"America/Argentina/Buenos_Aires"}).format(new Date(value)):"Sin ejecuciones";
async function getJSON(url){const response=await fetch(url,{headers:{"Accept":"application/json"}});if(!response.ok)throw Error("HTTP "+response.status);return response.json();}
function notify(message){const node=$("toast");node.textContent=message;node.classList.add("show");window.setTimeout(()=>node.classList.remove("show"),2300);}
function element(tag,className,text){const node=document.createElement(tag);if(className)node.className=className;if(text!==undefined)node.textContent=text;return node;}
function renderOpportunities(data){
 const items=data.opportunities||[];set("opportunity-total",String(items.length).padStart(2,"0"));
 const holder=$("opportunity-database");holder.replaceChildren();
 items.forEach(item=>{
  const card=element("article","db-opportunity");
  const top=element("div","db-opportunity-top");
  top.append(element("strong","",item.title),element("span","db-tag",item.state.replaceAll("_"," ").toUpperCase()));
  const description=element("p","",item.problem_statement);
  const meta=element("div","db-meta");
  meta.append(element("span","db-tag mint","PRIORIDAD "+item.priority_for_research.toUpperCase()),element("span","db-tag","CONFIANZA "+item.confidence.toUpperCase()));
  card.append(top,description,meta);holder.append(card);
 });
}
function renderInstitutions(data){
 const records=data.records||[];set("institution-total",String(records.length).padStart(2,"0"));
 const holder=$("institution-database");holder.replaceChildren();
 records.slice(0,12).forEach(record=>holder.append(element("div","institution-chip",record.name)));
}
function renderTerritory(data){
 const facts=data.facts||[];
 const groups=[
  {key:"produccion_rural",label:"01 / PRODUCCIÓN",title:"Chacra y agregado de valor",copy:"Procesos productivos y sala comunitaria de alimentos."},
  {key:"infraestructura_urbana",label:"02 / INFRAESTRUCTURA",title:"Obras y servicios",copy:"Gas, energía y cloacas: hitos oficiales por verificar."},
  {key:"instituciones",label:"03 / INSTITUCIONES",title:"Red comunitaria",copy:"Inventario histórico para actualizar con fuentes actuales."},
  {key:"estadistica_demografica",label:"04 / ESTADÍSTICAS",title:"Censo y datos abiertos",copy:"Tablas oficiales para estudiar población y hogares."}
 ];
 const holder=$("territory-grid");holder.replaceChildren();
 groups.forEach(group=>{
  const relevant=facts.filter(f=>f.topic===group.key).length;
  const card=element("article","territory-card");
  card.append(element("span","",group.label),element("strong","",group.title),element("p","",group.copy+" "+relevant+" registro(s) documental(es)."));
  holder.append(card);
 });
}
function renderBusinesses(data){
 const records=data.records||[];set("business-total",String(records.length).padStart(2,"0"));
 const holder=$("business-database");holder.replaceChildren();
 records.forEach(record=>{
  const card=element("article","business-card");
  card.append(element("strong","",record.name),element("small","",record.sector.replaceAll("_"," ")),element("small","",record.status.replaceAll("_"," ")));
  if(record.website){const link=element("a","","Abrir sitio ↗");link.href=record.website;link.target="_blank";link.rel="noopener";card.append(link);}
  else card.append(element("small","","Sin sitio público registrado en esta base."));
  holder.append(card);
 });
}
function renderZones(data){
 const zones=data.zones||[];set("zone-total",String(zones.length).padStart(2,"0"));
 const holder=$("zone-list");holder.replaceChildren();
 zones.forEach(zone=>holder.append(element("span","zone-chip",zone.name)));
}
function renderIndicators(data){
 const items=data.indicators||[];set("indicator-total",String(items.length).padStart(2,"0"));
 const holder=$("indicator-database");holder.replaceChildren();
 items.slice(-9).reverse().forEach(item=>{
  const row=element("div","indicator-row"),left=element("div"),right=element("div","indicator-value");
  left.append(element("strong","",item.name),element("small","",item.geography+" · "+(item.year||"sin año")));
  right.textContent=typeof item.value==="number"?new Intl.NumberFormat("es-AR").format(item.value):String(item.value);
  right.append(element("em","",item.unit.replaceAll("_"," ")));
  row.append(left,right);holder.append(row);
 });
}
function renderProjects(data){
 const items=data.projects||[];set("project-total",String(items.length).padStart(2,"0"));
 const holder=$("project-database");holder.replaceChildren();
 items.forEach(item=>{
  const row=element("article","project-row");
  row.append(element("strong","",item.name));
  const details=item.progress_date?"Última referencia: "+item.progress_date+". ":"";
  row.append(element("small","",details+item.next_check));
  row.append(element("span","project-stage",item.stage.replaceAll("_"," ").toUpperCase()));
  holder.append(row);
 });
}
function renderSources(data){
 const feeds=data.feeds||[],docs=data.fuentes_documentales||[];
 set("source-count",String(feeds.length));set("document-source-count",String(docs.length));
 const holder=$("source-cards");const ids=["municipio","economia_nqn","indec_censo","datos_nqn"];
 const selected=(data.fuentes_documentales||[]).filter(source=>ids.includes(source.id));
 if(!selected.length)return;
 holder.replaceChildren();const symbols=["⌂","▥","◫","⌘"];
 selected.forEach((source,index)=>{
  const link=element("a","source-card");link.href=source.url;link.target="_blank";link.rel="noopener";
  const symbol=element("span","source-symbol",symbols[index%4]);
  const wrap=element("span"),title=element("strong","",source.nombre),description=element("small","",(source.temas||[]).slice(0,3).join(" · "));
  wrap.append(title,description);link.append(symbol,wrap,element("b","","↗"));holder.append(link);
 });
}
function renderEmergencyData(data){
 const items=data.items||[];
 set("emergency-count",String(items.length).padStart(2,"0"));
 set("emergency-priority",String(items.filter(x=>x.review_priority==="prioritaria").length).padStart(2,"0"));
 set("emergency-updated",data.generated_at?"Actualizado "+fmt(data.generated_at):"Sin fecha de actualización");
 const holder=$("emergency-list");holder.replaceChildren();
 if(!items.length){holder.append(element("p","database-loading","No hay señales emergentes clasificadas en el último registro. Esto no significa que no existan eventos."));return;}
 items.slice(0,8).forEach(item=>{
  const card=element("article","emergency-item");
  const head=element("div","emergency-item-head");
  const label=item.review_priority==="prioritaria"?"ATENCIÓN PRIORITARIA":item.record_type==="oportunidad"?"OPORTUNIDAD":item.review_priority==="exploratoria"?"SEÑAL NUEVA":"REVISIÓN";
  head.append(element("strong","",item.title),element("span",item.review_priority==="prioritaria"?"emergency-priority":"emergency-normal",label));
  const meta=element("small","",((item.event_types||[]).concat(item.opportunity_signals||[]).join(" · ").replaceAll("_"," "))+" · "+(item.source_name||"Fuente no identificada")+" · "+(item.published||"fecha no informada"));
  const note=element("p","",item.summary||"Sin extracto disponible.");
  const foot=element("div","emergency-item-foot");
  foot.append(element("span","",item.locality_match==="confirmada_en_texto"?"Localidad mencionada en el texto":"Alcance local pendiente"),element("span","","No verificado"));
  if(item.source_url){const a=element("a","","Ver fuente ↗");a.href=item.source_url;a.target="_blank";a.rel="noopener";foot.append(a);}
  card.append(head,meta,note,foot);holder.append(card);
 });
}
function renderSpecialSources(data){
 const holder=$("special-source-cards");if(!holder)return;holder.replaceChildren();
 set("source-directory-count",String((data.sources||[]).length));
 (data.sources||[]).forEach(source=>{
  const a=element("a","special-source-card");a.href=source.url;a.target="_blank";a.rel="noopener";
  a.append(element("strong","",source.name),element("small","",source.use),element("span","",source.domain.replaceAll("_"," ")));
  holder.append(a);
 });
}
function renderCaseStudies(data){
 const items=data.cases||[];set("case-count",String(items.length));
 const holder=$("case-cards");if(!holder)return;holder.replaceChildren();
 items.forEach(item=>{
  const card=element("article","case-card");
  const top=element("div","case-card-top");
  top.append(element("strong","",item.name),element("span","",String(item.year||"")));
  card.append(top,element("small","",item.place+" · "+item.publisher),element("p","",item.reported_result));
  const lessons=element("ul","");(item.transferable_lessons||[]).slice(0,3).forEach(x=>lessons.append(element("li","",x)));
  card.append(lessons);
  const a=element("a","","Leer fuente original ↗");a.href=item.url;a.target="_blank";a.rel="noopener";card.append(a);
  holder.append(card);
 });
}
function renderAnalytics(data){
 const monthly=data.signals_by_month||[],topics=(data.signals_by_topic||[]).slice(0,7);
 const timeline=$("timeline-chart");timeline.replaceChildren();
 const width=520,height=190,pad=26,max=Math.max(1,...monthly.map(x=>x.count));
 const svg=document.createElementNS("http://www.w3.org/2000/svg","svg");svg.setAttribute("viewBox",`0 0 ${width} ${height}`);svg.setAttribute("role","img");svg.setAttribute("aria-label","Cantidad de señales documentales registradas por mes");
 for(let i=0;i<4;i++){const y=pad+(height-pad*2)*i/3,line=document.createElementNS(svg.namespaceURI,"line");line.setAttribute("x1",pad);line.setAttribute("x2",width-pad);line.setAttribute("y1",y);line.setAttribute("y2",y);line.setAttribute("class","chart-gridline");svg.append(line);}
 const points=monthly.map((x,i)=>[pad+(width-pad*2)*(monthly.length<2?0:i/(monthly.length-1)),height-pad-(height-pad*2)*x.count/max]);
 const poly=document.createElementNS(svg.namespaceURI,"polyline");poly.setAttribute("points",points.map(p=>p.join(",")).join(" "));poly.setAttribute("class","chart-line");svg.append(poly);
 points.forEach((p,i)=>{const dot=document.createElementNS(svg.namespaceURI,"circle");dot.setAttribute("cx",p[0]);dot.setAttribute("cy",p[1]);dot.setAttribute("r","3.5");dot.setAttribute("class","chart-dot");svg.append(dot);if(i%2===0||i===points.length-1){const label=document.createElementNS(svg.namespaceURI,"text");label.setAttribute("x",p[0]);label.setAttribute("y",height-5);label.setAttribute("text-anchor","middle");label.setAttribute("class","chart-axis-label");label.textContent=(monthly[i].period||"").slice(2);svg.append(label);}});
 timeline.append(svg);
 const category=$("category-chart");category.replaceChildren();const topMax=Math.max(1,...topics.map(x=>x.count));
 topics.forEach(item=>{const row=element("div","chart-bar-row"),label=element("span","chart-bar-label",item.topic.replaceAll("_"," ")),track=element("div","chart-bar-track"),bar=element("i","chart-bar-fill"),value=element("b","",String(item.count));bar.style.width=(item.count/topMax*100)+"%";track.append(bar);row.append(label,track,value);category.append(row);});
 const deepSummary=$("deep-inventory-summary");if(deepSummary)deepSummary.textContent=(data.inventory?.active_signals??0)+" señales · "+(data.inventory?.documentary_sources??0)+" fuentes documentales · "+(data.inventory?.projects??0)+" proyectos · "+(data.inventory?.indicators??0)+" indicadores";
 const inventory=$("inventory-chart");inventory.replaceChildren();
 const labels=[["Canales RSS","rss_channels"],["Fuentes documentales","documentary_sources"],["Señales activas","active_signals"],["Pendientes de revisión","review_items"],["Oportunidades","opportunities"],["Proyectos","projects"],["Actores productivos","business_records"],["Indicadores","indicators"]];
 labels.forEach(([label,key])=>{const card=element("div","inventory-tile");card.append(element("small","",label),element("strong","",String(data.inventory?.[key]??0)));inventory.append(card);});
}
function renderRun(run){
 const holder=$("activity-summary");holder.replaceChildren();
 const icon=element("div","empty-orbit",run.conclusion==="success"?"✓":run.status==="in_progress"?"◷":"!");
 const title=element("strong","",run.status==="in_progress"?"Vigilancia en ejecución":run.conclusion==="success"?"Última ejecución completada":"La última ejecución requiere revisión");
 const paragraph=element("p","","Ejecución #"+run.run_number+" · "+fmt(run.updated_at||run.created_at)+" · "+(run.conclusion||run.status||"Sin estado"));
 holder.append(icon,title,paragraph);
 const details=$("activity-details");details.replaceChildren();
 [["Flujo","Vigilancia cada 15 minutos"],["Rama",run.head_branch||"main"],["Disparador",run.event||"No informado"]].forEach(([label,value])=>{
  const row=element("div"),a=element("span","",label),b=element("b","",value);row.append(a,b);details.append(row);
 });
}
async function refresh(){
 const button=$("refresh");button.disabled=true;button.innerHTML="<span>↻</span> Consultando";
 try{
  const results=await Promise.allSettled([
   getJSON(api+"/actions/workflows/sharbis-15m.yml/runs?per_page=10"),
   getJSON(raw+"data/observaciones.json"),
   getJSON(raw+"data/fuentes.json"),
   getJSON(raw+"data/territorio.json"),
   getJSON(raw+"data/oportunidades.json"),
   getJSON(raw+"data/instituciones.json"),
   getJSON(raw+"data/indicadores.json"),
   getJSON(raw+"data/proyectos.json"),
   getJSON(raw+"data/zonas.json"),
   getJSON(raw+"data/observaciones-por-verificar.json"),
   getJSON(raw+"data/empresas-emprendimientos.json"),
   getJSON(api+"/contents/reports?ref=main"),
   getJSON(raw+"data/analitica.json"),
   getJSON(raw+"data/eventos-emergentes.json"),
   getJSON(raw+"data/fuentes-especializadas.json"),
   getJSON(raw+"data/casos-exito.json")
  ]);
  let connected=false;
  if(results[0].status==="fulfilled"){
   const payload=results[0].value,runs=payload.workflow_runs||[],latest=runs[0];set("run-count",String(payload.total_count??runs.length));
   if(latest){
    renderRun(latest);set("last-run",fmt(latest.updated_at||latest.created_at));set("last-result",latest.status==="in_progress"?"En curso":latest.conclusion||"Revisar");
    const healthy=latest.conclusion==="success"||latest.status==="in_progress";
    $("system-light").classList.toggle("warn",!healthy);
    set("system-status",latest.status==="in_progress"?"Monitor trabajando":latest.conclusion==="success"?"Última ejecución correcta":"Última ejecución con observaciones");
    connected=true;
   }else{
    set("last-run","Sin ejecuciones");set("last-result","No verificado");set("system-status","Aún no hay ejecuciones registradas");$("system-light").classList.add("warn");
   }
  }else{set("system-status","Base consultada · ejecución automática no disponible");$("system-light").classList.add("warn");set("last-run","No disponible");set("last-result","Sin verificar");set("run-count","—");}
  if(results[1].status==="fulfilled")set("signal-count",String((results[1].value.items||[]).length));else set("signal-count","—");
  if(results[2].status==="fulfilled")renderSources(results[2].value);else set("source-count","—");
  if(results[3].status==="fulfilled")renderTerritory(results[3].value);
  if(results[4].status==="fulfilled")renderOpportunities(results[4].value);
  if(results[5].status==="fulfilled")renderInstitutions(results[5].value);
  if(results[6].status==="fulfilled")renderIndicators(results[6].value);
  if(results[7].status==="fulfilled")renderProjects(results[7].value);
  if(results[8].status==="fulfilled")renderZones(results[8].value);
  if(results[9].status==="fulfilled")set("review-count",String(results[9].value.count??(results[9].value.items||[]).length));else set("review-count","—");
  if(results[10].status==="fulfilled")renderBusinesses(results[10].value);
  if(results[11].status==="fulfilled")set("report-count",String(Array.isArray(results[11].value)?results[11].value.length:0).padStart(2,"0"));else set("report-count","03");
  if(results[12].status==="fulfilled")renderAnalytics(results[12].value);
  if(results[13].status==="fulfilled")renderEmergencyData(results[13].value);else set("emergency-updated","Registro no disponible");
  if(results[14].status==="fulfilled")renderSpecialSources(results[14].value);
  if(results[15].status==="fulfilled")renderCaseStudies(results[15].value);
  if(window.SharbisGeo && typeof window.SharbisGeo.refresh==="function")await window.SharbisGeo.refresh();
  notify(connected?"Datos actualizados · monitor verificado.":"Base de conocimiento actualizada; monitor sin verificación.");
 }catch(error){
  set("system-status","No se pudo completar la consulta");$("system-light").classList.add("warn");notify("No fue posible actualizar el panel.");
 }finally{button.disabled=false;button.innerHTML="<span>↻</span> Actualizar panel";}
}
function clock(){set("clock",new Intl.DateTimeFormat("es-AR",{hour:"2-digit",minute:"2-digit",second:"2-digit",timeZone:"UTC",hour12:false}).format(new Date())+" UTC");}
$("refresh").addEventListener("click",refresh);
document.querySelectorAll(".nav-link").forEach(link=>link.addEventListener("click",()=>{document.querySelectorAll(".nav-link").forEach(item=>item.classList.remove("active"));link.classList.add("active");}));
clock();window.setInterval(clock,1000);refresh();
})();
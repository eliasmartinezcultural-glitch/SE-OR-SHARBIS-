(() => {
const api="https://api.github.com/repos/eliasmartinezcultural-glitch/SE-OR-SHARBIS-";
const $=id=>document.getElementById(id);
const set=(id,v)=>$(id).textContent=v;
const format=v=>v?new Intl.DateTimeFormat("es-AR",{day:"2-digit",month:"short",hour:"2-digit",minute:"2-digit",timeZone:"America/Argentina/Buenos_Aires"}).format(new Date(v)):"Sin ejecuciones";
async function json(url){const r=await fetch(url);if(!r.ok)throw Error(r.status);return r.json();}
function decode(o){const b=atob(o.content.replace(/\s/g,""));return new TextDecoder().decode(Uint8Array.from(b,c=>c.charCodeAt(0)));}
async function update(){
 const btn=$("refresh");btn.disabled=true;
 try{
 const results=await Promise.allSettled([
 json(api+"/actions/workflows/sharbis-15m.yml/runs?per_page=10"),
 json(api+"/contents/data/observaciones.json?ref=main"),
 json(api+"/contents/data/fuentes.json?ref=main"),
 json(api+"/actions/artifacts?per_page=1")
 ]);
 if(results[0].status==="fulfilled"){
 const data=results[0].value,run=(data.workflow_runs||[])[0];set("run-count",data.total_count||0);
 if(run){set("last-run",format(run.updated_at||run.created_at));set("last-result",run.conclusion||run.status);set("system-status",run.conclusion==="success"?"Última ejecución correcta":run.status==="in_progress"?"Monitor trabajando":"Última ejecución con observaciones");$("system-light").classList.toggle("warn",run.conclusion!=="success"&&run.status!=="in_progress");const box=$("activity-summary");box.innerHTML="";const title=document.createElement("strong"),p=document.createElement("p");title.textContent="Ejecución #"+run.run_number+" · "+(run.conclusion||run.status);p.textContent="Actualizada "+format(run.updated_at||run.created_at);box.append(title,p);}
 else{set("last-run","Sin ejecuciones");set("last-result","No verificado");set("system-status","Aún no hay ejecuciones registradas");$("system-light").classList.add("warn");}
 }else{set("system-status","No se pudo consultar GitHub Actions");$("system-light").classList.add("warn");}
 if(results[1].status==="fulfilled"){const d=JSON.parse(decode(results[1].value));set("signal-count",(d.items||[]).length);}else set("signal-count","0");
 if(results[2].status==="fulfilled"){const d=JSON.parse(decode(results[2].value));set("source-count",(d.feeds||[]).length+(d.fuentes_documentales||[]).length);}
 if(results[3].status==="fulfilled")set("report-count",results[3].value.total_count||0);
 const toast=$("toast");toast.textContent="Consulta actualizada";toast.classList.add("show");setTimeout(()=>toast.classList.remove("show"),2200);
 }catch(e){set("system-status","No se pudo completar la consulta");$("system-light").classList.add("warn");}
 btn.disabled=false;
}
function clock(){set("clock",new Intl.DateTimeFormat("es-AR",{hour:"2-digit",minute:"2-digit",second:"2-digit",timeZone:"UTC",hour12:false}).format(new Date())+" UTC");}
$("refresh").addEventListener("click",update);clock();setInterval(clock,1000);update();
})();
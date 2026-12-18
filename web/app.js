"use strict";
const $ = id => document.getElementById(id);
const esc = v => String(v ?? "—").replace(/[&<>"']/g, c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const pre = o => `<pre>${esc(JSON.stringify(o,null,2))}</pre>`;
const detail = (title,body) => `<details><summary>${esc(title)}</summary>${body}</details>`;
const link = (id,title,primary=false)=>`<a class="btn ${primary?"primary":""}" href="?vista=${id}">${title}</a>`;
const tag = (label,cls="")=>`<span class="tag ${cls}">${esc(label)}</span>`;
const table = (cols,rows)=>`<div class="table"><table><thead><tr>${cols.map(c=>`<th>${esc(c)}</th>`).join("")}</tr></thead><tbody>${rows.map(r=>`<tr>${r.map(v=>`<td>${esc(v)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
const header = (title,sub,cta="")=>`<div class="head"><div><h1>${title}</h1><p>${sub}</p></div>${cta}</div>`;
const field = (name,title,def="")=>`<label>${title}<input required maxlength="480" name="${name}" value="${esc(def)}"></label>`;
const select = (name,title,opts)=>`<label>${title}<select name="${name}" required><option value="">Selecciona…</option>${opts.map(([k,v])=>`<option value="${k}">${esc(v)}</option>`).join("")}</select></label>`;
const form = (id,body,title)=>`<form data-action="${id}">${body}<button class="${id==="archivar"?"":"primary"}">${title}</button></form>`;
const menu = {
 inicio:["Laboratorios","M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z"],
 acta:["Acta de alcance","M6 3h12v18H6zM9 8h6M9 12h6M9 16h4"],
 cobertura:["Cobertura","M4 5h16v14H4zM4 10h16M4 15h16M10 5v14"],
 casos:["Casos y retest","M3 7h18v13H3zM8 7V4h8v3M3 12h18M12 10v4"],
 bitacora:["Bitácora","M3 12a9 9 0 1 0 3-6L3 9m0-6v6h6M12 7v6l4 2"],
 biblioteca:["Biblioteca","M4 4v16h4V4zM11 4v16M14 5l4-1 3 15-4 1z"]
};
const labs = {
 flujo:["Portal y CRM","Sigue un lead, comprueba los permisos y recupera una copia de la base.","Aplicación"],
 purple:["Cambio de privilegios","Clasifica seis eventos de identidad en tres rondas y documenta el caso prioritario.","Mesa Purple"],
 auditoria:["Auditoría de fuente","Contrasta la política con la configuración y ensaya la corrección sobre una copia.","Revisión"]
};
const names={iniciar:"Acta registrada",pausar:"Pausa de White",reanudar:"Práctica reanudada",flujo:"Portal y CRM",auditoria:"Auditoría de fuente",ronda:"Ronda entregada",clasificar:"Clasificación de Blue",caso:"Caso registrado",retest:"Máscara ensayada",revision:"Dictamen de práctica",archivar:"Expediente archivado"};
const icon = d=>`<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${d}"/></svg>`;
function art(n){
 const [bg,ink,mid]=[["#d8f4ed","#006b60","#62ccad"],["#e2ecff","#24529b","#91b7fa"],["#faedd9","#94501b","#efb467"]][n];
 const draw=[
 `<path fill="white" d="m19 64 37-20 37 20-37 21z"/><path fill="${mid}" d="m19 51 37-20 37 20-37 21z"/><path fill="white" d="m19 38 37-20 37 20-37 21z"/><path d="m38 38 18-9 18 9-18 10zM56 85v10m-4-3 4 4 4-4"/>`,
 `<circle cx="56" cy="56" r="36" fill="white"/><circle cx="56" cy="56" r="24"/><circle cx="56" cy="56" r="12"/><path d="M56 56V20a36 36 0 0 1 32 19z" fill="${mid}"/><path d="M56 12v8m0 72v8M12 56h8m72 0h8"/><circle cx="42" cy="67" r="4" fill="${ink}"/><circle cx="72" cy="37" r="4" fill="${ink}"/>`,
 `<path fill="${mid}" d="M24 27h47v62H24z"/><path fill="white" d="M33 19h36l13 13v49H33z"/><path d="M69 19v14h13M43 39h18M43 48h27M43 57h12M43 66h9"/><circle cx="73" cy="68" r="15" fill="${mid}"/><path d="m84 79 10 11m-28-22 5 5 9-10" stroke-width="3"/>`
 ][n];
 return `<svg class="art" aria-hidden="true" viewBox="0 0 112 112" fill="none" stroke="${ink}" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"><rect width="112" height="112" fill="${bg}" stroke="none"/>${draw}</svg>`;
}
let cfg,s,group,book,busy=false;
const exportLink=()=>`<a class="btn" download href="/api/exportar/${group}">Exportar expediente</a>`;
const active=()=>s.fase==="activo";
const gate=()=>active()?"":link("acta",s.fase==="pausa"?"Revisar pausa":"Abrir acta",true);
function home(){
 const n=s.cobertura.filter(x=>x.estado==="demostrada").length;
 const recent=s.bitacora.slice(-4).reverse();
 const items=Object.entries(labs).map(([id,[name,desc,team]],i)=>`<a class="lab" href="?vista=${id}">${art(i)}<div>
 <div class="over">0${i+1} · ${team}</div><h2>${name}</h2><p>${desc}</p>${s.informes[id]?tag("Ver resultados","ok"):id==="purple"&&s.ronda?tag("Ronda "+s.ronda):""}</div><span class="arrow">${icon("M5 12h14m-6-6 6 6-6 6")}</span></a>`).join("");
 return header("Laboratorios de defensa","Prácticas con datos ficticios en este equipo.",gate()||link("acta","Gestionar práctica"))+
 `<div class="grid wrap"><div class="stack">${items}</div><div class="stack">
 <div class="box stat"><svg class="dial" viewBox="0 0 104 104" aria-label="${n} de 13 unidades demostradas"><circle cx="52" cy="52" r="45" fill="none" stroke="#365960" stroke-width="8"/><circle cx="52" cy="52" r="45" fill="none" stroke="#86e8ce" stroke-width="8" pathLength="13" stroke-dasharray="${n} 13" transform="rotate(-90 52 52)"/><text x="52" y="59" text-anchor="middle" font-size="22" font-weight="600" fill="white">${n}/13</text></svg>
 <div><h2>Cobertura</h2><p>Unidades demostradas en el aula</p><a href="?vista=cobertura">Ver controles →</a></div></div>
 <div class="box"><h2>${recent.length?"Actividad reciente":"Antes de empezar"}</h2>${recent.length?recent.map(x=>`<div class="line"><strong>${names[x.accion]}</strong><br><small>${esc(x.actor)} · ${x.utc.slice(11,19)} UTC</small></div>`).join("")+'<a href="?vista=bitacora">Ver bitácora →</a>':`<p>Registra el objetivo y reparte los roles. White puede pausar la práctica en cualquier momento.</p><div class="line"><strong>Material del curso</strong><p>59 recursos y 12 prompts con criterios de aceptación.</p><a href="?vista=biblioteca">Explorar biblioteca →</a></div>`}</div>
 </div></div>`;
}
function alcance(){
 let body="";
 if(!s.acta||s.fase==="archivado")body=`<div class="box"><h2>Nueva práctica</h2><p>Utiliza alias distintos. Los roles se representan en la misma PC. No escribas datos personales.</p>${form("iniciar",
 field("objetivo","Objetivo de la práctica","Verificar el recorrido del lead, los privilegios y la recuperación.")+
 '<div class="fields">'+field("facilitador","White · pausa","White-01")+field("analista","Blue · triage","Blue-01")+field("revisor","Revisión","QA-01")+'</div>'+
 `<p>Ventana de ${cfg.horas} horas desde el inicio. Solo portal, CRM, señales y copia del curso. White custodia el expediente local y revisa su conservación al cierre. Suplente en el aula. Se excluyen terceros y sistemas reales.</p>
 <p>Si aparecen datos reales, fallan las fuentes o se pierde la estabilidad, detén la práctica. La aprobación es ficticia.</p>`,"Iniciar práctica")}</div>`;
 else body=`<div class="box"><h2>Control de White</h2>${active()?form("pausar",field("motivo","Motivo de pausa"),"Pausar práctica"):form("reanudar",'<label><input type="checkbox" name="confirmacion" required value="estable"> White confirma que las fuentes y el entorno están estables.</label>',"Reanudar práctica")}</div>`+
 detail("Archivar y conservar la bitácora",form("archivar",field("motivo","Balance y pendientes de la sesión"),"Archivar expediente"));
 return header("Acta de alcance","La ventana se registra en UTC. Solo se admiten ejercicios locales.",link("inicio","Laboratorios"))+
 `<div class="stack">${body}${s.acta?'<div class="box"><h2>Última acta</h2>'+table(["Campo","Valor"],Object.entries(s.acta))+'</div>':""}</div>`;
}
function report(r){
 const ok=r.pruebas.filter(t=>t.ok).length;
 return `<div class="box"><div class="between"><h2>Resultados</h2>${tag(ok+"/"+r.pruebas.length+" correctas",ok===r.pruebas.length?"ok":"warn")}</div><p>${esc(r.resumen)}</p>${table(["Unidad","Comprobación","Esperado","Observado","Estado"],r.pruebas.map(t=>[t.unidad,t.nombre,t.esperado,t.observado,t.ok?"OK":"Revisar"]))}</div>`+detail("Evidencia técnica completa",pre(r.detalle));
}
function roundView(){
 const x=s.senales;
 if(!x)return gate()||form("ronda","",`White · Entregar ronda ${s.ronda+1} de 3`);
 const fields=x.eventos.map(e=>`<div class="line"><h3>${e.event_id} · ${e.tenant} · ${e.role}</h3>
 <p>${e.ts} · ${e.target} · ${e.result} · ${e.ticket||"Sin ticket"} · ${e.verification}</p>${s.respuestas[e.event_id]?tag("Copia ya clasificada"):select(e.event_id,"Decisión de Blue",[["registro","Registro"],["alerta","Alerta"],["revision_manual","Revisión manual"]])}</div>`).join("");
 return `<h3>Ronda ${s.ronda} de 3</h3><p>${esc(x.consigna)}</p>${detail("Consultar autorizaciones",pre(x.tickets))}${detail("Ver señales originales",pre(x.eventos))}${gate()||form("clasificar",fields,"Guardar clasificación")}`;
}
function lab(id){
 const [name,desc]=labs[id],r=s.informes[id];
 let inner="";
 if(id==="purple"){
   if(!r)inner=`<div class="box"><h2>DET-IAM-01</h2><p>Evalúa asignaciones de administrador. Contrasta ambiente, cuenta, tenant, rol y vigencia del ticket. Conserva los intentos fallidos. La clave aparece al cerrar las tres rondas.</p>${roundView()}</div>`;
   else inner=`<div class="box"><h2>Revisión de Blue</h2><p>Tiempo de la primera ronda, incluidas las pausas, de ${s.triage_segundos} s. ${esc(r.resumen)}</p>${table(["Evento","Tu decisión","Referencia","Justificación"],r.detalle.clasificaciones.map(x=>[x.event_id,x.respuesta,x.esperado,x.explicacion]))}${detail("Índice de señales y tiempos UTC",pre(r.detalle.indice))}${detail("Ciclo de la cuenta de práctica",pre(r.detalle.ciclo_cuenta))}${link("casos","Ir al caso de mesa",true)}</div>`;
 }else if(!r)inner=`<div class="box"><h2>${id==="flujo"?"Pruebas de extremo a extremo":"Revisión de la copia ficticia"}</h2><p>${id==="flujo"?"Se construye un portal temporal con datos de prueba. Se simulan la integración y el entorno. Se restaura una copia SQLite aislada y se registra su integridad.":"Se contrastan el informe, las referencias y los perfiles de lectura del kit. El despacho de agentes es simulado."}</p>${gate()||form(id,"","Ejecutar laboratorio")}</div>`;
 else if(id==="auditoria")inner=`<div class="box"><h2>Despacho por unidad</h2>${table(["Unidad","Especialidad","Estado","Motivo"],r.detalle.despacho.map(x=>[x.id,x.perfil,x.estado,x.motivo]))}${link("casos","Revisar hallazgos",true)}</div>`;
 else inner=`<div class="box"><h2>${esc(r.detalle.correlacion)}</h2><p>CRM · ${r.detalle.crm.envios} envío y ${r.detalle.crm.recibos} recibo. Estado ${r.detalle.crm.estado}.</p>${detail("Señal correlacionada de Blue",pre(r.detalle.blue))}${detail("Recuperación medida",pre(r.detalle.recuperacion))}${detail("Traza de auditoría",table(["Rol","Acción","Resultado"],r.detalle.auditoria.map(x=>[x.rol,x.accion,x.resultado])))}</div>`;
 return header(name,desc,link("inicio","Laboratorios"))+`<div class="stack">${inner}${r?report(r):""}</div>`;
}

function casos(){
 const {purple,caso,auditoria,retest}=s.informes;
 let ir=link("purple","Completar la mesa Purple");
 if(caso)ir=report(caso);
 else if(purple)ir=gate()||form("caso",
 `<p>White comunica que el dueño ficticio ha restablecido los permisos y que los registros vuelven a ser normales. Anota el impacto y la evidencia antes de decidir.</p><div class="fields">`+
 select("evento","Evento prioritario",s.cola.map(x=>[x.evento,x.evento]))+
 select("severidad","Severidad propuesta",["SEV1","SEV2","SEV3"].map(k=>[k,k]))+"</div>"+
 field("hechos","Hechos, impacto, dudas y mensaje para el comandante")+
 select("decision","Decisión",[["escalar","Elevar al comandante"],["esperar","Esperar sin escalar"]])+
 select("recuperacion","Restablecimiento",[["verificada","Corroborado en la mesa"],["pendiente","Pendiente de revisar"]]),"Registrar caso ficticio");
 let findings=link("auditoria","Ejecutar auditoría");
 if(auditoria){
   findings=auditoria.detalle.hallazgos.map(h=>`<div class="line"><h3>${esc(h.id)} · ${esc(h.titulo)}</h3>${tag(h.estado,h.severidad?"warn":"")}<p>${esc(h.motivo)}</p><p>${esc(h.correccion||"Solicitar la política efectiva antes de decidir.")}</p><small>${esc(h.propietario)} · ${esc(h.severidad||"Sin severidad")}</small>${detail("Fuente y referencias",pre(h.referencias))}</div>`).join("");
   if(retest) findings+=report(retest);
   if(s.revision) findings+=`<p>Dictamen de práctica · ${esc(s.revision.dictamen)}. Riesgo residual · ${esc(s.revision.residual)}</p>`;
   if(!retest||s.revision?.dictamen==="devolver")findings+=gate()||form("retest","", "Probar la corrección de H-01");
   else if(!s.revision)findings+=gate()||form("revision",
     select("dictamen","Revisor · decisión sobre la copia",[["aceptar","Aceptar en la práctica"],["devolver","Devolver para revisión"]])+
     field("residual","Riesgo residual y siguiente paso"),"Registrar dictamen");
 }
 return header("Casos y retest","Las decisiones son ejercicios de mesa. No se envían comunicaciones.")+
 `<div class="stack"><div class="box"><h2>Respuesta a incidentes</h2>
 ${s.cola.length?table(["Evento","Regla","Señal","Blue","Estado","Ticket"],s.cola.map(x=>[x.evento,x.regla,x.clasificacion,x.decision,x.estado,x.ticket])):""}${ir}</div><div class="box"><h2>Hallazgos de fuente</h2>${findings}</div></div>`;
}
function coverage(){
 return header("Cobertura","Cada unidad se evalúa solo en el entorno ficticio.",exportLink())+
 `<div class="stack"><div class="box"><div class="between"><h2>Informe de práctica · ${group}</h2><button id="print">Imprimir informe</button></div>
 <p>${esc(s.acta?.objetivo||"Sin acta registrada.")}</p>
 <div class="row">${tag(s.resumen.unidades+" unidades demostradas","ok")}${s.resumen.pruebas_correctas?tag(s.resumen.pruebas_correctas+" pruebas correctas"):""}</div>
 <p>${esc(s.resumen.alcance)}</p>${s.resumen.acciones.map(a=>'<p>'+esc(a)+'</p>').join("")}
 ${s.acta?'<small>Expediente '+s.acta.id+' · '+s.acta.inicio.slice(0,19)+' UTC · Custodia '+esc(s.acta.facilitador)+'</small>':""}</div>
 <div class="box"><h2>Hoja de 13 unidades</h2><p>DNS, nube, entrega y dependencias utilizan configuraciones simuladas. H-02 permanece sin verificar en la copia de auditoría.</p>${table(["ID","Control","Dueño","Práctica","Estado","Resultado","Evidencia"],s.cobertura.map(x=>[x.id,x.control,x.responsable,x.laboratorio,x.estado,x.motivo,x.evidencia||"—"]))}</div></div>`;
}
function journal(){
 return header("Bitácora","Hora UTC y huellas SHA-256 de la práctica más reciente.",exportLink())+
 `<div class="box"><h2>${s.expedientes} expedientes en ${group}</h2><p>La descarga contiene únicamente el último expediente. El respaldo local conserva todo el historial.</p>${s.bitacora.slice().reverse().map(x=>detail(`v${x.version} · ${names[x.accion]} · ${x.utc.slice(0,19).replace("T"," ")} UTC`,pre(x))).join("")||link("acta","Preparar acta")}</div>`;
}
function library(){
 return header("Biblioteca","Material de referencia del kit. No se instalan herramientas ni se ejecutan prompts.")+
 `<div class="stack">${detail("12 prompts y criterios de aceptación",`<p>${esc(book.instruccion)}</p>`+table(["Tarea","Prompt","Aceptación"],book.prompts))}
 <div class="box"><h2>Directorio de 59 recursos</h2><label>Filtrar por nombre, grupo o uso<input id="filter" type="search"></label><div id="resources"></div></div></div>`;
}
const pages={inicio:home,acta:alcance,casos,cobertura:coverage,bitacora:journal,biblioteca:library};
function toggleMenu(open){
 $("menu").setAttribute("aria-expanded",String(open));
 $("navigation").classList.toggle("visible",open);
}
$("menu").onclick=()=>toggleMenu($("menu").getAttribute("aria-expanded")!=="true");
document.addEventListener("keydown",e=>{
 if(e.key==="Escape"&&$("navigation").classList.contains("visible")){
   toggleMenu(false);$("menu").focus();
 }
});
function render(){
 toggleMenu(false);
 const k=new URLSearchParams(location.search).get("vista")||"inicio";
 const id=Object.hasOwn(pages,k)||Object.hasOwn(labs,k)?k:"inicio";
 document.querySelector("nav").innerHTML=Object.entries(menu).map(([key,[label,d]])=>
 `<a href="?vista=${key}" ${key===(Object.hasOwn(labs,id)?"inicio":id)?'aria-current="page" class="on"':""}>${icon(d)}${label}</a>`).join("");
 $("phase").className=s.fase;
 $("phase").textContent=({borrador:"Sin iniciar",activo:"En curso",pausa:"En pausa",archivado:"Archivado"})[s.fase];
 $("section").textContent=(menu[id]||labs[id])[0];
 $("main").innerHTML=(s.fase==="pausa"?'<div class="note">Práctica en pausa. <a href="?vista=acta">Ver acta</a></div>':"")+
 (Object.hasOwn(pages,id)?pages[id]():lab(id));
 if($("print"))$("print").onclick=()=>window.print();
 if(id==="biblioteca"){
   const filter=()=>{const t=$("filter").value.toLowerCase();
    $("resources").innerHTML=table(["Grupo","Recurso","Uso","Primera verificación"],book.recursos.filter(x=>[x.grupo,x.nombre,x.uso].join(" ").toLowerCase().includes(t)).map(x=>[x.grupo,x.nombre,x.uso,x.primera_verificacion]));};
   $("filter").oninput=filter;filter();
 }
 $("msg").hidden=true;
 window.scrollTo(0,0);
}
async function api(url,params){
 const response=await fetch("/api/"+url,params);
 const data=await response.json();
 if(!response.ok)throw new Error(data.error);
 return data;
}
function error(e){
 $("msg").textContent=e.message+" Si necesitas actualizar el estado, recarga la página.";
 $("msg").hidden=false;
}
async function change(){
 busy=true;$("group").disabled=true;
 try{
   const next=$("group").value;
   const result=await api("estado/"+next);
   group=next;s=result;render();sessionStorage.setItem("grupo",group);
 }catch(e){$("group").value=group;error(e)}
 finally{busy=false;$("group").disabled=false}
}
document.addEventListener("submit",async e=>{
 e.preventDefault();if(busy)return;
 const form=e.target,accion=form.dataset.action;
 let datos=Object.fromEntries(new FormData(form));
 if(accion==="clasificar")datos={respuestas:datos};
 busy=true;form.querySelector("button").disabled=true;$("group").disabled=true;
 try{
   s=await api("accion",{method:"POST",headers:{"Content-Type":"application/json","X-Practica":cfg.token},
    body:JSON.stringify({espacio:group,version:s.version,accion,datos})});
   if(accion==="iniciar"||accion==="reanudar")history.pushState(null,"","?vista=inicio");
   render();
 }catch(e){error(e)}
 finally{busy=false;form.querySelector("button").disabled=false;$("group").disabled=false}
});
async function init(){
 [cfg,book]=await Promise.all([api("sesion"),api("biblioteca")]);
 $("sede").textContent=cfg.sede;
 $("group").replaceChildren(...cfg.espacios.map(g=>new Option(g,g)));
 const last=sessionStorage.getItem("grupo");
 if(cfg.espacios.includes(last))$("group").value=last;
 $("group").onchange=change;
 window.addEventListener("popstate",()=>{if(s)render()});
 document.addEventListener("click",e=>{
   const a=e.target.closest('a[href^="?vista="]');
   if(!a||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;
   e.preventDefault();if(busy||!s)return;
   history.pushState(null,"",a.href);render();$("main").focus({preventScroll:true});
 });
 await change();
}
init().catch(error);

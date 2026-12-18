"use strict";
const el=id=>document.getElementById(id), pack=JSON.parse(el("datos").textContent);
const nav=document.querySelector("nav"), dlg=document.querySelector("dialog");
const esc=v=>String(v??"—").replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;").replaceAll('"',"&quot;");
const label=v=>esc(({desviacion:"desviación",abstenerse:"abstenerse",revision:"revisión",para_revision:"para revisión"})[v]??v).replaceAll("_"," ");
const tag=v=>'<span class="tag '+esc(v)+'">'+label(v)+'</span>';
const nombres={normal:"Normal",incidente:"Incidente",sin_datos:"Sin señal",importado:"Agregados",local:"Práctica local"};
let vista="Resumen", filas=[], corte;
const sim=pack.ultimo.origen==="simulacion";
const vistas=["Resumen","Honeycomb","Casos","Dictámenes",...(sim?["Laboratorios","Controles","Mesa social"]:[]),"Organización","Evidencia"];
el("contexto").textContent=pack.ultimo.sede+" / "+(sim?"Práctica sintética":pack.ultimo.origen==="loopback"?"Práctica en esta PC":"Agregados sin autenticar");
el("corte").innerHTML=pack.cortes.map((c,i)=>'<option value="'+i+'">#'+c.n+' · '+nombres[c.escenario]+' · '+esc(c.clave)+'</option>').reverse().join("");
el("corte").onchange=render;
nav.innerHTML=vistas.map(v=>"<button>"+v+"</button>").join("");
nav.onclick=e=>{if(e.target.tagName==="BUTTON")ir(e.target.textContent)};
function ir(v){vista=v;el("buscar").value="";render()}
el("buscar").oninput=render;
el("cerrar").onclick=()=>dlg.close();
el("contenido").onclick=e=>{
  const b=e.target.closest("button");if(!b)return;
  if(b.dataset.vista){ir(b.dataset.vista);return}
  const f=filas[+b.dataset.fila];
  el("detalle").textContent=f.nombre||f.id||"Evidencia";
  const tarea=corte.tareas.find(t=>t.id===f.id);
  el("ficha").innerHTML=(f.control?"<p>"+esc(f.control)+"</p>":"")+
    "<pre>"+esc(JSON.stringify(f,null,2))+"</pre>"+
    (tarea&&tarea!==f?"<h2>Revisión asignada</h2><pre>"+esc(JSON.stringify(tarea,null,2))+"</pre>":"");
  dlg.showModal()
};
function tabla(lista,columnas){
  const q=el("buscar").value.trim().toLowerCase();
  const campos=Object.keys(columnas);
  const resultados=lista.filter(f=>!q||JSON.stringify(f).toLowerCase().includes(q));
  if(!resultados.length)return "<article>Sin registros para esta selección.</article>";
  return '<div class="box"><table><thead><tr>'+Object.values(columnas).map(k=>"<th>"+k+"</th>").join("")+"</tr></thead><tbody>"+
    resultados.map(f=>"<tr>"+campos.map((k,i)=>"<td>"+(!i?'<button class="link" data-fila="'+(filas.push(f)-1)+'">'+label(f[k])+'</button>':
    ["estado","decision","nivel","etapa"].includes(k)?tag(f[k]):label(f[k]))+"</td>").join("")+"</tr>").join("")+"</tbody></table></div>"
}
const boton=v=>'<button class="link" data-vista="'+v+'">'+v+" →</button>";
const titulo=s=>'<h2 class="section">'+s+'</h2>';
const metrica=(titulo,n,texto)=>'<article><div class="label">'+titulo+'</div><strong>'+n+'</strong><p>'+texto+'</p></article>';
function barras(datos){
  const max=Math.max(1,...Object.values(datos));
  return Object.entries(datos).map(([k,v])=>'<div class="meter"><div class="line"><span>'+label(k)+'</span><b>'+v+'</b></div><div class="track"><i style="width:'+(v/max*100)+'%"></i></div></div>').join("")||"<p>Sin mediciones.</p>"
}
function esquema(r){
  const nodos=r.sensores.map((s,i)=>{
    const x=80+i*180;
    return '<path d="M'+x+' 106 Q'+x+' 50 260 48" stroke="#6496a7" fill="none" stroke-dasharray="5 4"/>'+
      '<g transform="translate('+x+' 121)"><path d="M0 -37L33 -18V18L0 37L-33 18V-18Z" fill="#174d59" stroke="#6ee6c5" stroke-width="2"/>'+
      '<text fill="white" y="8" font-size="23">'+(s.estado==="sin_datos"?"—":s.total)+'</text><text y="61" font-size="16" fill="#bfe4e7">'+s.id+' / '+["Web","SaaS","API"][i]+'</text></g>'
  }).join("");
  return '<article class="graph"><div class="line"><h2>Actividad por sensor</h2>'+boton("Honeycomb")+'</div><p>Solicitudes agregadas en el corte</p><svg viewBox="0 0 520 196" text-anchor="middle" role="img" aria-label="Solicitudes de cada sensor">'+nodos+'<rect x="184" y="13" width="152" height="42" rx="21" fill="#64e1c1"/><text x="260" y="40" font-size="18" font-weight="600" fill="#103541">'+(r.horas_esperadas?r.total+" en total":"Sin señal")+'</text></svg></article>'
}
function render(){
  corte=pack.cortes[+el("corte").value];filas=[];
  const r=corte.red, ultimo=corte===pack.cortes.at(-1), actual=ultimo?pack.ultimo:corte;
  const casos=Object.values(actual.casos), abiertos=casos.filter(c=>c.estado==="abierto").length;
  for(const b of nav.children)b.setAttribute("aria-current",b.textContent===vista);
  el("titulo").textContent=vista==="Resumen"?"Centro de operaciones":vista;
  el("fecha").textContent=corte.utc.slice(0,19).replace("T"," ")+" UTC  /  "+nombres[corte.escenario];
  el("buscar").hidden=vista==="Resumen";
  el("aviso").textContent=actual.pausado?"En pausa · requiere intervención de White":!r.horas_esperadas?"Falta telemetría. La ausencia de señal requiere revisión.":"";
  const columnas={id:"Caso",estado:"Estado",causa:"Motivo",autor:"Responsable",revisor:"Revisor",ultimo:"Corte"};
  let html="";
  switch(vista){
    case "Resumen":
      html='<div class="metrics">'+metrica("Casos abiertos",abiertos,casos.filter(c=>c.estado==="para_revision").length+" para revisión")+
        metrica("Sensores con señal",r.sensores.filter(s=>s.estado==="ok").length+" / 3","Salud de la recepción")+
        metrica("Escalamientos",corte.tareas.filter(t=>t.decision==="escalar").length,corte.tareas.length+" tareas evaluadas")+
        metrica("Consumo simulado",(r.horas_esperadas?r.coste:"—")+" / "+r.limite,"Unidades de observación")+'</div>'+
        '<div class="grid">'+esquema(r)+'<article><div class="line"><h2>Dictámenes</h2>'+boton("Dictámenes")+'</div><p>Acuerdo entre responsable y revisor</p>'+
        barras(Object.fromEntries(["registrar","escalar","abstenerse"].map(d=>[d,corte.tareas.filter(t=>t.decision===d).length])))+'</article></div>'+
        '<div class="line section"><h2>Cola de revisión</h2>'+boton("Casos")+'</div>'+tabla(casos.filter(c=>c.estado!=="cerrado").slice(0,6),columnas);break;
    case "Honeycomb":
      html='<div class="grid">'+esquema(r)+'<article><h2>Familias observadas</h2>'+barras(r.familias)+'</article></div>'+
       '<p>Estado '+tag(r.estado)+' · '+label(r.motivos.join(", "))+' Las coincidencias no identifican personas ni confirman campañas.</p>'+
       titulo("Recepción")+tabla(r.sensores,{id:"Sensor",estado:"Salud",horas_recibidas:"Horas",total:"Solicitudes"})+
       titulo("Coincidencias por ventana")+tabla(r.grupos,{familia:"Familia",hora:"Hora UTC",region:"Región",sensores:"Sensores",confianza:"Confianza",total:"Total"})+
       titulo("Historial del informe")+tabla(pack.tendencias.serie,{clave:"Corte",estado:"Estado",cobertura:"Cobertura",total:"Solicitudes",coste:"Consumo",limite:"Límite"})+
       titulo("Recurrencias entre cortes")+tabla(pack.tendencias.coincidencias,{familia:"Familia",region:"Región",cortes:"Cortes",confianza:"Confianza",motivo:"Interpretación"})+
       titulo("Catálogo de señuelos")+tabla(pack.sensores,{id:"Código",nombre:"Servicio",etapa:"Etapa",objetivo:"Objetivo"});break;
    case "Casos":html=tabla(casos,columnas);break;
    case "Dictámenes":html=tabla(corte.tareas,{id:"Tarea",autor:"Responsable",revisor:"Revisor",motor:"Motor",decision:"Decisión",motivo:"Criterio"});break;
    case "Laboratorios":html=tabla(corte.laboratorios,{id:"Código",nombre:"Práctica",tipo:"Método",estado:"Resultado"});break;
    case "Controles":html=tabla(corte.controles,{id:"Control",nombre:"Nombre",unidad:"Unidad",lab:"Laboratorio",estado:"Resultado",motivo:"Motivo"});break;
    case "Mesa social":html=tabla(corte.mesas,{id:"Mesa",nombre:"Proceso",actor:"Actor",revisor:"Revisor",estado:"Resultado",control:"Criterios"});break;
    case "Organización":html=tabla(pack.perfiles.map(p=>({...p,...corte.consejo?.find(f=>f.id===p.id)})),{id:"Alias",nombre:"Perfil",area:"Área",nivel:"Nivel",supervisor:"Supervisor",decision:"Dictamen",funcion:"Función"});break;
    case "Evidencia":html='<article><h2>Integridad del informe</h2><pre>'+esc(pack.sha256)+'</pre><p>Huella de coherencia local. Contrastar con una copia independiente.</p></article>'+
       titulo("Cortes disponibles")+tabla(pack.cortes,{clave:"Corte",escenario:"Escenario",utc:"Hora",origen:"Origen"})+
       titulo("Consultas al modelo local")+tabla(corte.inferencias,{modelo:"Modelo",resultado:"Dictamen",digest:"Versión"});break;
  }
  el("contenido").innerHTML=html;
  el("pie").textContent="CyberCorp  /  "+(sim?"Ejercicio local con datos ficticios":"Lote local sin garantía de origen")+"  /  SHA-256 del corte "+corte.sha256;
}
render();

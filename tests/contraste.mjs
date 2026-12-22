import assert from "node:assert/strict"
import {contrastar} from "../privado/contraste.mjs"

const respuesta = x => ({content:[{text:JSON.stringify(x)}]})
const error = text => ({isError:true,content:[{text}]})
const resultado = total => respuesta({
    result:"<untrusted-data-abc>\n"+JSON.stringify({result:[{total}]})+"\n</untrusted-data-abc>"
})
const ventanas = []
const api = {
    mcp__hostinger_hosting__execute: () => error("401 campo-privado"),
    mcp__hostinger_vps__execute: () => error("403 campo-privado"),
    mcp__codex_apps__supabase_list_projects: () => respuesta({projects:[
        {organization_id:"campo-privado", id:"x".repeat(20), status:"ACTIVE_HEALTHY"}]}),
    mcp__codex_apps__supabase_execute_sql: () => error("password authentication failed campo-privado"),
    mcp__codex_apps__supabase_query_logs: q => {
        ventanas.push(q)
        return resultado(ventanas.length===3 ? 3 : 0)
    }
}
const informe = await contrastar(api,"sede",1800000000000)
assert.deepEqual(informe.ventanas,[false,false,true])
assert.equal(informe.estado.vps,"permisos")
assert.equal(informe.estado.alojamiento,"autenticacion")
assert.equal(informe.estado.estadisticas,"autenticacion")
assert.equal(informe.agregados.estadisticas,undefined)
assert.ok(!JSON.stringify(informe).includes("campo-privado"))
assert.ok(!JSON.stringify(informe).includes("x".repeat(20)))
assert.equal(ventanas.length,3)
for(const [i,v] of ventanas.entries()){
    assert.equal(v.sql,"select count() as total from logs")
    assert.equal(Date.parse(v.iso_timestamp_end)-Date.parse(v.iso_timestamp_start),86400000)
    if (i>0) assert.equal(v.iso_timestamp_end,ventanas[i-1].iso_timestamp_start)
}
for (const fallo of [error("429"),resultado(null),resultado(-1),resultado("privado")]) {
    let llamadas=0
    const r=await contrastar({...api,mcp__codex_apps__supabase_query_logs:()=> ++llamadas===1 ? resultado(0) : fallo},"sede")
    assert.deepEqual(r.ventanas,[false])
    assert.equal(llamadas,2)
}
console.log("Contraste de proveedores verificado")

import assert from "node:assert/strict"
import {recopilar} from "../privado/proveedores.mjs"

const respuesta = obj => ({content:[{text:JSON.stringify(obj)}]})
const tabla = data => respuesta({result:"<untrusted-data-abc>\n"+JSON.stringify(data)+"\n</untrusted-data-abc>"})
const p = {id:"a".repeat(20), organization_id:"ficticia", status:"ACTIVE_HEALTHY", name:"dato-privado"}
let consultas = 0
const api = {
    mcp__hostinger_hosting__execute({operation}) {
        assert.equal(operation, "hosting_websites_list")
        return respuesta({data:[{is_enabled:false, domain:"dato-privado"}]})
    },
    mcp__hostinger_vps__execute({operation}) {
        assert.equal(operation, "vps_virtual-machines_list")
        return respuesta([{id:3, name:"dato-privado"}])
    },
    mcp__codex_apps__supabase_list_projects: () => respuesta({projects:[p]}),
    mcp__codex_apps__supabase_query_logs({sql, project_id}) {
        consultas++
        assert.equal(sql, "select count() as total from logs")
        assert.equal(project_id,p.id)
        return tabla({result:[{total:0}]})
    },
    mcp__codex_apps__supabase_execute_sql({query,project_id}) {
        consultas++
        assert.equal(query, "SELECT count(*)::int AS bases FROM pg_catalog.pg_stat_database WHERE datname=current_database()")
        assert.equal(project_id,p.id)
        return tabla([{bases:1}])
    }
}
const informe = await recopilar(api,"prueba",1800000000000)
assert.equal(Object.keys(informe).length,5)
assert.equal(informe.bitacora.metricas.ventana_con_eventos,false)
assert.equal(informe.estadisticas.metricas.consulta_confirmada,true)
assert.equal(JSON.stringify(informe).includes("dato-privado"),false)
assert.equal(consultas,2)
for (const b of [p, {...p,organization_id:"otra"}, {...p,status:"INACTIVE",id:"malformado"}]) {
    const r = await recopilar({...api,mcp__codex_apps__supabase_list_projects:()=>respuesta({projects:[p,b]})},"prueba")
    assert.equal(r.estadisticas,undefined)
    assert.equal(consultas,2)
}
const fallo = await recopilar({...api,
    mcp__codex_apps__supabase_query_logs:()=>tabla({result:[{total:null}]}),
    mcp__codex_apps__supabase_execute_sql:()=>{throw Error("dato-privado")}},"prueba")
assert.equal(fallo.bitacora,undefined)
assert.equal(fallo.estadisticas,undefined)
assert.deepEqual(await recopilar({},"prueba"),{})
console.log("Proveedores verificados")

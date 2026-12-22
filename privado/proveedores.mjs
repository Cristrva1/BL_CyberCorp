export async function recopilar(tools, sede, ahora = Date.now()) {
    if (!/^[a-z][a-z0-9_-]{0,31}$/.test(sede)) throw Error("Sede inválida")
    const utc = Math.floor(ahora / 1000)
    const resultado = {}
    const agregar = (k, metricas) => { resultado[k] = {sede, utc, metricas} }
    const leer = async peticion => {
        try {
            const r = await peticion()
            const txt = r.content[0].text
            if (!r.isError && typeof txt === "string" && txt.length <= 262144) return JSON.parse(txt)
        } catch { /* solo se informa ausencia */ }
        return null
    }
    const filas = r => {
        if (typeof r?.result !== "string") return []
        const m = r.result.match(/<untrusted-data-([a-f0-9-]+)>\s*([\[{][\s\S]+?)\s*<\/untrusted-data-\1>/)
        if (!m) return []
        try {
            const objeto = JSON.parse(m[2])
            const filas = objeto.result ?? objeto
            if (Array.isArray(filas) && filas.length === 1) return filas
        } catch { /* formato desconocido */ }
        return []
    }
    const vps = await leer(() => tools.mcp__hostinger_vps__execute({
        operation:"vps_virtual-machines_list", params:{}
    }))
    if (Array.isArray(vps) && vps.length && vps.every(v => Number.isSafeInteger(v?.id) && v.id > 0))
        agregar("vps", {inventario_recibido:true})
    const web = await leer(() => tools.mcp__hostinger_hosting__execute({
        operation:"hosting_websites_list", params:{page:1, per_page:1}
    }))
    if (typeof web?.data?.[0]?.is_enabled === "boolean") agregar("alojamiento", {inventario_recibido:true})
    const inventario = await leer(() => tools.mcp__codex_apps__supabase_list_projects({}))
    const proyectos = inventario?.projects
    if (!Array.isArray(proyectos) || !proyectos.length || proyectos.length > 64 ||
        !proyectos.every(p => p && typeof p.organization_id === "string" && p.organization_id &&
            typeof p.id === "string" && /^[a-z0-9]{20}$/.test(p.id) && typeof p.status === "string") ||
        new Set(proyectos.map(p => p.organization_id)).size !== 1) return resultado
    agregar("proyectos", {inventario_recibido:true})
    const activos = proyectos.filter(p => p.status === "ACTIVE_HEALTHY")
    if (activos.length !== 1) return resultado
    const project_id = activos[0].id
    const logs = await leer(() => tools.mcp__codex_apps__supabase_query_logs({
        project_id, sql:"select count() as total from logs",
        iso_timestamp_start:new Date(ahora-86400000).toISOString(),
        iso_timestamp_end:new Date(ahora).toISOString()
    }))
    const n = filas(logs)[0]?.total
    if ((Number.isSafeInteger(n) && n >= 0) || (typeof n === "string" && /^[0-9]{1,15}$/.test(n)))
        agregar("bitacora", {consulta_logs:true, ventana_con_eventos:Number(n) > 0})
    const sql = await leer(() => tools.mcp__codex_apps__supabase_execute_sql({
        project_id, query:"SELECT count(*)::int AS bases FROM pg_catalog.pg_stat_database WHERE datname=current_database()"
    }))
    if (filas(sql)[0]?.bases === 1) agregar("estadisticas", {consulta_confirmada:true})
    return resultado
}

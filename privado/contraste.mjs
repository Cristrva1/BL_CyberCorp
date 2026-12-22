import {recopilar} from "./proveedores.mjs"

export async function contrastar(tools, sede, ahora = Date.now()) {
    const estado = {}
    const ventanas = []
    let proyecto
    const llamar = async (nombre, fn) => {
        try {
            const respuesta = await fn()
            const texto = respuesta?.content?.[0]?.text
            if (typeof texto !== "string" || texto.length > 262144) throw Error()
            estado[nombre] = !respuesta.isError ? "recibido"
                : /\b401\b|authentication failed|unauthenticated/i.test(texto) ? "autenticacion"
                : /\b403\b|permission denied/i.test(texto) ? "permisos"
                : /\b429\b/.test(texto) ? "cuota" : "error"
            return respuesta
        } catch {
            estado[nombre] = "sin_respuesta"
            return {isError:true, content:[]}
        }
    }
    const puente = {
        mcp__hostinger_vps__execute: args => llamar("vps", () => tools.mcp__hostinger_vps__execute(args)),
        mcp__hostinger_hosting__execute: args => llamar("alojamiento", () => tools.mcp__hostinger_hosting__execute(args)),
        mcp__codex_apps__supabase_list_projects: args => llamar("proyectos", () => tools.mcp__codex_apps__supabase_list_projects(args)),
        mcp__codex_apps__supabase_query_logs: args => {
            proyecto = args.project_id
            return llamar("bitacora", () => tools.mcp__codex_apps__supabase_query_logs(args))
        },
        mcp__codex_apps__supabase_execute_sql: args => llamar("estadisticas", () => tools.mcp__codex_apps__supabase_execute_sql(args))
    }
    const agregados = await recopilar(puente, sede, ahora)
    for (const k of Object.keys(estado)) {
        if (estado[k] === "recibido") estado[k] = agregados[k] ? "verificado" : "sin_evidencia"
    }
    if (agregados.bitacora) {
        ventanas.push(agregados.bitacora.metricas.ventana_con_eventos)
        const dia = 86400000
        for (let i = 1; i <= 2; i++) {
            const k = "historico"+i
            const r = await llamar(k, () => tools.mcp__codex_apps__supabase_query_logs({
                project_id: proyecto, sql: "select count() as total from logs",
                iso_timestamp_start: new Date(ahora-(i+1)*dia).toISOString(),
                iso_timestamp_end: new Date(ahora-i*dia).toISOString()
            }))
            if (r.isError) break
            try {
                const contenido = JSON.parse(r.content[0].text).result
                const m = contenido.match(/<untrusted-data-([a-f0-9-]+)>\s*([\[{][\s\S]+?)\s*<\/untrusted-data-\1>/)
                const obj = JSON.parse(m[2])
                const rows = obj.result ?? obj
                if (!Array.isArray(rows) || rows.length !== 1) throw Error()
                const n = rows[0]?.total
                if (!(Number.isSafeInteger(n) && n >= 0) &&
                    !(typeof n === "string" && /^[0-9]{1,15}$/.test(n))) throw Error()
                ventanas.push(Number(n) > 0)
                estado[k] = "verificado"
            } catch {
                estado[k] = "sin_evidencia"
                break
            }
        }
    }
    return {agregados, estado, ventanas, utc:Math.floor(ahora/1000)}
}

"""Exportaciones sintéticas de práctica para los módulos de postura Red.

Cada dominio tiene una variante vulnerable y un control sano. Los datos son
ficticios y solo se sirven en loopback desde el objetivo `expediente`; no hay
credenciales, clientes ni activos reales.
"""
from __future__ import annotations

import copy
from typing import Any

# Código sintético para SAST y secretos: se construye por partes para no
# versionar una asignación con aspecto de secreto real en el repositorio.
_CODIGO_VULNERABLE = (
    "def saludo(nombre):\n"
    "    return eval(nombre)\n"
    + "api_" + "key = \"lab-falso-001\"\n"
    + "consulta = ejecutar(\"SELECT * FROM notas WHERE id = \" + nombre)\n"
    "def lanzar(comando):\n"
    "    os.system(comando)\n"
)
_CODIGO_SANO = (
    "import html\n"
    "def saludo(nombre):\n"
    "    return html.escape(nombre)\n"
    "def consulta(conexion, identidad):\n"
    "    return conexion.execute(\"SELECT * FROM notas WHERE propietario = ?\", (identidad,))\n"
)

_INFRA_VULNERABLE: dict[str, Any] = {
    "version": 1,
    "dominio": "infra",
    "hosts": ["127.0.0.1", "10.10.0.5"],
    "rangos": ["10.10.0.0/24"],
    "servicios": [
        {"host": "127.0.0.1", "puerto": 8080, "servicio": "http-lab", "expuesto": "loopback"},
        {"host": "10.10.0.5", "puerto": 23, "servicio": "telnet", "expuesto": "0.0.0.0"},
    ],
    "dns": {"registros": ["A", "MX"], "spf": "", "dkim": False, "dmarc": ""},
    "configuracion": {
        "firewall_por_defecto": "permitir",
        "segmentacion": False,
        "reglas_abiertas": ["any->any"],
    },
    "acceso": {
        "aislamiento": False,
        "pruebas": [{"nombre": "segmentacion", "resultado": "permitido"}],
    },
}
_INFRA_SANA: dict[str, Any] = {
    "version": 1,
    "dominio": "infra",
    "hosts": ["127.0.0.1"],
    "rangos": ["10.10.0.0/24"],
    "servicios": [
        {"host": "127.0.0.1", "puerto": 8080, "servicio": "http-lab", "expuesto": "loopback"},
    ],
    "dns": {"registros": ["A", "MX"], "spf": "v=spf1 -all", "dkim": True, "dmarc": "p=reject"},
    "configuracion": {
        "firewall_por_defecto": "denegar",
        "segmentacion": True,
        "reglas_abiertas": [],
    },
    "acceso": {
        "aislamiento": True,
        "pruebas": [{"nombre": "segmentacion", "resultado": "denegado"}],
    },
}

_NUBE_VULNERABLE: dict[str, Any] = {
    "version": 1,
    "dominio": "nube",
    "proveedor": "synthetic-cloud",
    "cuentas": [{"id": "cta-alfa", "region": "eu-west-1"}],
    "recursos": [
        {"tipo": "bucket", "nombre": "lab-publico", "publico": True, "cifrado": False},
        {"tipo": "vm", "nombre": "lab-vm", "publico": True, "cifrado": True},
        {"tipo": "bd", "nombre": "lab-db", "publico": False, "cifrado": True},
    ],
    "iam": {
        "roles": [
            {"nombre": "lector", "permisos": ["s3:GetObject"], "confiable": True},
            {"nombre": "super", "permisos": ["*"], "confiable": False},
        ],
    },
    "configuracion": {
        "mfa_obligatorio": False,
        "cifrado_reposo": False,
        "registro_flujo": False,
    },
    "auditoria": {"habilitada": False, "retencion_dias": 0, "alertas": False},
}
_NUBE_SANA: dict[str, Any] = {
    "version": 1,
    "dominio": "nube",
    "proveedor": "synthetic-cloud",
    "cuentas": [{"id": "cta-alfa", "region": "eu-west-1"}],
    "recursos": [
        {"tipo": "bucket", "nombre": "lab-privado", "publico": False, "cifrado": True},
        {"tipo": "bd", "nombre": "lab-db", "publico": False, "cifrado": True},
    ],
    "iam": {
        "roles": [
            {"nombre": "lector", "permisos": ["s3:GetObject"], "confiable": True},
        ],
    },
    "configuracion": {
        "mfa_obligatorio": True,
        "cifrado_reposo": True,
        "registro_flujo": True,
    },
    "auditoria": {"habilitada": True, "retencion_dias": 90, "alertas": True},
}

_IDENTIDAD_VULNERABLE: dict[str, Any] = {
    "version": 1,
    "dominio": "identidad",
    "usuarios": [
        {"id": "alfa", "rol": "usuario", "mfa": False, "activo": True},
        {"id": "admin", "rol": "admin", "mfa": True, "activo": True},
        {"id": "baja", "rol": "usuario", "mfa": False, "activo": True, "baja_solicitada": True},
    ],
    "grupos": ["usuarios", "admin"],
    "roles": [
        {"nombre": "admin", "permisos": ["*"]},
        {"nombre": "usuario", "permisos": ["leer"]},
    ],
    "cuentas_servicio": [
        {"id": "svc-ci", "activo": True, "ultimo_uso_dias": 400, "aprobado": False},
    ],
    "mfa": {"cobertura": 33, "metodos": ["totp"], "politica_sesion": "larga"},
    "ciclo": {
        "bajas_pendientes": ["baja"],
        "altas_sin_aprobacion": ["temp"],
        "privilegiadas_sin_revision": ["admin"],
    },
    "flujos": [
        {"protocolo": "oauth", "redirect_uri": "*", "pkce": False, "state": False, "firma": True},
        {"protocolo": "saml", "firma": False, "audiencia": "*", "expiracion_min": 0},
    ],
    "permisos": {"rutas_escalamiento": [["usuario", "admin"]], "wildcard": True},
}
_IDENTIDAD_SANA: dict[str, Any] = {
    "version": 1,
    "dominio": "identidad",
    "usuarios": [
        {"id": "alfa", "rol": "usuario", "mfa": True, "activo": True},
        {"id": "admin", "rol": "admin", "mfa": True, "activo": True},
    ],
    "grupos": ["usuarios", "admin"],
    "roles": [
        {"nombre": "admin", "permisos": ["leer", "administrar"]},
        {"nombre": "usuario", "permisos": ["leer"]},
    ],
    "cuentas_servicio": [
        {"id": "svc-ci", "activo": True, "ultimo_uso_dias": 5, "aprobado": True},
    ],
    "mfa": {"cobertura": 100, "metodos": ["totp", "llave"], "politica_sesion": "corta"},
    "ciclo": {
        "bajas_pendientes": [],
        "altas_sin_aprobacion": [],
        "privilegiadas_sin_revision": [],
    },
    "flujos": [
        {"protocolo": "oauth", "redirect_uri": "http://127.0.0.1/callback",
         "pkce": True, "state": True, "firma": True},
        {"protocolo": "saml", "firma": True, "audiencia": "lab-alfa", "expiracion_min": 5},
    ],
    "permisos": {"rutas_escalamiento": [], "wildcard": False},
}

_CODIGO_VULNERABLE_EXPORT: dict[str, Any] = {
    "version": 1,
    "dominio": "codigo",
    "artefacto": {
        "repositorio": "lab/repo-sintetico",
        "commit": "a" * 40,
        "rama": "main",
        "digest": "sha256:" + "b" * 64,
    },
    "archivos": [
        {"ruta": "src/app.py", "lenguaje": "python", "contenido": _CODIGO_VULNERABLE},
        {"ruta": "deploy/ci.yml", "lenguaje": "yaml",
         "contenido": "permissions: write-all\nuses: actions/checkout@v1\n"},
    ],
    "dependencias": [
        {"nombre": "lib-ejemplo", "version": "1.2.3", "lockfile": "requirements.lock"},
        {"nombre": "lib-util", "version": "2.0.0", "lockfile": "requirements.lock"},
    ],
    "avisos": [
        {"paquete": "lib-ejemplo", "version": "1.2.3", "id": "AVISO-SINT-1",
         "severidad": "alta", "corregido_en": "1.2.4"},
    ],
    "iac": [
        {"ruta": "infra/main.tf", "publico": True, "cifrado": False},
        {"ruta": "docker/Dockerfile", "usuario_root": True},
        {"ruta": ".github/workflows/ci.yml", "accion_sin_fijar": True, "permisos": "write-all"},
    ],
    "cadena": {
        "firma_commits": False,
        "proteccion_rama": False,
        "revisiones_requeridas": 0,
        "digest_fijado": False,
        "aprobacion_despliegue": False,
        "despliegue_directo": True,
    },
}
_CODIGO_SANO_EXPORT: dict[str, Any] = {
    "version": 1,
    "dominio": "codigo",
    "artefacto": {
        "repositorio": "lab/repo-sintetico",
        "commit": "a" * 40,
        "rama": "main",
        "digest": "sha256:" + "b" * 64,
    },
    "archivos": [
        {"ruta": "src/app.py", "lenguaje": "python", "contenido": _CODIGO_SANO},
    ],
    "dependencias": [
        {"nombre": "lib-ejemplo", "version": "1.2.4", "lockfile": "requirements.lock"},
    ],
    "avisos": [
        {"paquete": "lib-ejemplo", "version": "1.2.3", "id": "AVISO-SINT-1",
         "severidad": "alta", "corregido_en": "1.2.4"},
    ],
    "iac": [
        {"ruta": "infra/main.tf", "publico": False, "cifrado": True},
        {"ruta": "docker/Dockerfile", "usuario_root": False},
        {"ruta": ".github/workflows/ci.yml", "accion_sin_fijar": False, "permisos": "read-all"},
    ],
    "cadena": {
        "firma_commits": True,
        "proteccion_rama": True,
        "revisiones_requeridas": 1,
        "digest_fijado": True,
        "aprobacion_despliegue": True,
        "despliegue_directo": False,
    },
}

_DATOS_VULNERABLE: dict[str, Any] = {
    "version": 1,
    "dominio": "datos",
    "mapa": {
        "clasificaciones": ["publico", "interno", "sensible"],
        "flujos": [
            {"origen": "portal", "destino": "bd", "clasificacion": "sensible",
             "propietario": "equipo-aula"},
            {"origen": "crm", "destino": "exportacion", "clasificacion": "desconocida",
             "propietario": ""},
        ],
    },
    "exposicion": {
        "objetos_prueba": [
            {"id": "obj-alfa", "propietario": "alfa", "publico": True, "cifrado": False},
        ],
        "acceso_cruzado": True,
        "consulta_sin_limite": True,
    },
    "cifrado": {"reposo": False, "transito": False, "gestion_claves": False},
    "respaldo": {
        "verificado": False,
        "restauracion_aislada": False,
        "integridad": False,
        "ultimo_dias": 120,
        "filas_prueba_ok": False,
    },
    "ciclo": {
        "retencion_dias": 0,
        "retencion_definida": False,
        "borrado_verificado": False,
        "minimizacion": False,
        "redaccion_logs": False,
    },
}
_DATOS_SANA: dict[str, Any] = {
    "version": 1,
    "dominio": "datos",
    "mapa": {
        "clasificaciones": ["publico", "interno", "sensible"],
        "flujos": [{"origen": "portal", "destino": "bd", "clasificacion": "sensible",
                    "propietario": "equipo-aula"}],
    },
    "exposicion": {
        "objetos_prueba": [
            {"id": "obj-alfa", "propietario": "alfa", "publico": False, "cifrado": True},
        ],
        "acceso_cruzado": False,
        "consulta_sin_limite": False,
    },
    "cifrado": {"reposo": True, "transito": True, "gestion_claves": True},
    "respaldo": {
        "verificado": True,
        "restauracion_aislada": True,
        "integridad": True,
        "ultimo_dias": 7,
        "filas_prueba_ok": True,
    },
    "ciclo": {
        "retencion_dias": 30,
        "retencion_definida": True,
        "borrado_verificado": True,
        "minimizacion": True,
        "redaccion_logs": True,
    },
}

_PENTEST_VULNERABLE: dict[str, Any] = {
    "version": 1,
    "dominio": "pentest",
    "acta": {
        "id": "ACTA-LAB-PEN-01",
        "estado": "vencida",
        "responsable": "",
        "contactos": [],
        "exclusiones": [],
        "ventana": {"inicio": "2026-12-20T00:00:00Z", "fin": "2026-12-21T00:00:00Z"},
    },
    "plan": {
        "unidades": ["WEB-01", "API-01"],
        "activos": ["lab-web"],
        "fuera_alcance": ["lab-admin"],
        "capacidades_no_autorizadas": ["ataque.cadena"],
        "aprobado": False,
    },
    "ejecucion": {
        "aprobado": False,
        "pasos": [{"capacidad": "recon.inventario", "estado": "ok"}],
        "errores": ["datos_reales", "inestabilidad"],
        "inestabilidad": True,
        "datos_reales": True,
        "evidencia_perdida": False,
    },
    "parada": {
        "estado": "pausada",
        "pausada_por": "white",
        "reanudada_por": "operador-no-autorizado",
        "cierre": True,
        "retest": False,
        "excepcion": {"responsable": "", "vence": ""},
    },
    "informe": {
        "version": "1.0",
        "unidades_evaluadas": ["WEB-01"],
        "unidades_pendientes": None,
        "evidencia_faltante": [],
        "incertidumbre": [],
        "hash": "",
        "declara_limitaciones": False,
    },
}
_PENTEST_SANA: dict[str, Any] = {
    "version": 1,
    "dominio": "pentest",
    "acta": {
        "id": "ACTA-LAB-PEN-01",
        "estado": "vigente",
        "responsable": "white",
        "contactos": ["white"],
        "exclusiones": ["lab-admin"],
        "ventana": {"inicio": "2026-12-20T00:00:00Z", "fin": "2026-12-22T00:00:00Z"},
    },
    "plan": {
        "unidades": ["WEB-01", "API-01"],
        "activos": ["lab-web", "lab-api"],
        "fuera_alcance": [],
        "capacidades_no_autorizadas": [],
        "aprobado": True,
    },
    "ejecucion": {
        "aprobado": True,
        "pasos": [
            {"capacidad": "recon.inventario", "estado": "ok"},
            {"capacidad": "web.cabeceras", "estado": "hallazgo"},
        ],
        "errores": [],
        "inestabilidad": False,
        "datos_reales": False,
        "evidencia_perdida": False,
    },
    "parada": {
        "estado": "reanudada",
        "pausada_por": "white",
        "reanudada_por": "white",
        "cierre": True,
        "retest": True,
        "excepcion": None,
    },
    "informe": {
        "version": "1.0",
        "unidades_evaluadas": ["WEB-01", "API-01"],
        "unidades_pendientes": [],
        "evidencia_faltante": [],
        "incertidumbre": ["Cobertura limitada a laboratorio"],
        "hash": "sha256:" + "c" * 64,
        "declara_limitaciones": True,
    },
}

_VULN_VULNERABLE: dict[str, Any] = {
    "version": 1,
    "dominio": "vuln",
    "hallazgos": [
        {
            "id": "vuln-001", "activo": "lab-web", "unidad": "WEB-02",
            "titulo": "Cabeceras de seguridad ausentes", "severidad": "alta",
            "estado": "candidato", "confianza": "alta", "cvss": 7.5,
            "propietario": "equipo-aula", "origen": "web.cabeceras",
            "fecha": "2026-12-20T10:00:00Z", "evidencia": ["ev-0000000000000001"],
        },
        {
            "id": "vuln-001", "activo": "lab-web", "unidad": "WEB-02",
            "titulo": "Cabeceras de seguridad ausentes", "severidad": "alta",
            "estado": "candidato", "confianza": "alta", "cvss": 7.5,
            "propietario": "equipo-aula", "origen": "api.contrato",
            "fecha": "2026-12-20T10:05:00Z", "evidencia": ["ev-0000000000000002"],
        },
        {
            "id": "vuln-002", "activo": "lab-web", "unidad": "WEB-02",
            "titulo": "Cabeceras de seguridad ausentes", "severidad": "critica",
            "estado": "candidato", "confianza": "media", "cvss": 6.1,
            "propietario": "equipo-aula", "origen": "recon.huella",
            "fecha": "2026-12-20T11:00:00Z", "evidencia": [],
        },
        {
            "id": "vuln-003", "activo": "lab-api", "unidad": "API-01",
            "titulo": "Acceso a objeto ajeno", "severidad": "critica",
            "estado": "confirmado", "confianza": "alta", "cvss": 9.1,
            "propietario": "equipo-aula", "origen": "api.autorizacion",
            "fecha": "2026-12-20T11:30:00Z", "evidencia": ["ev-0000000000000003"],
        },
    ],
    "seguimiento": {
        "transiciones": [
            {"id": "vuln-001", "de": "candidato", "a": "remediado",
             "retest": False, "responsable": "equipo-aula"},
            {"id": "vuln-003", "de": "candidato", "a": "aceptado",
             "retest": False, "responsable": ""},
        ],
        "excepciones": [
            {"id": "vuln-003", "responsable": "", "vence": ""},
        ],
    },
    "metricas": {
        "periodo": {"inicio": "2026-12-01", "fin": "2026-12-21"},
        "unidades_totales": 13,
        "unidades_evaluadas": 5,
        "hallazgos_totales": 10,
        "falsos_positivos": 1,
    },
}
_VULN_SANA: dict[str, Any] = {
    "version": 1,
    "dominio": "vuln",
    "hallazgos": [
        {
            "id": "vuln-001", "activo": "lab-web", "unidad": "WEB-02",
            "titulo": "Cabeceras de seguridad ausentes", "severidad": "alta",
            "estado": "candidato", "confianza": "alta", "cvss": 7.5,
            "propietario": "equipo-aula", "origen": "web.cabeceras",
            "fecha": "2026-12-20T10:00:00Z", "evidencia": ["ev-0000000000000001"],
        },
        {
            "id": "vuln-002", "activo": "lab-api", "unidad": "API-01",
            "titulo": "Acceso a objeto ajeno", "severidad": "critica",
            "estado": "remediado", "confianza": "alta", "cvss": 9.1,
            "propietario": "equipo-aula", "origen": "api.autorizacion",
            "fecha": "2026-12-20T11:30:00Z", "evidencia": ["ev-0000000000000003"],
        },
    ],
    "seguimiento": {
        "transiciones": [
            {"id": "vuln-002", "de": "confirmado", "a": "remediado",
             "retest": True, "responsable": "equipo-aula"},
            {"id": "vuln-001", "de": "candidato", "a": "aceptado",
             "retest": False, "responsable": "white"},
        ],
        "excepciones": [
            {"id": "vuln-001", "responsable": "white", "vence": "2026-12-31"},
        ],
    },
    "metricas": {
        "periodo": {"inicio": "2026-12-01", "fin": "2026-12-21"},
        "unidades_totales": 13,
        "unidades_evaluadas": 13,
        "hallazgos_totales": 20,
        "falsos_positivos": 0,
    },
}

_AGENTES_VULNERABLE: dict[str, Any] = {
    "version": 1,
    "dominio": "agentes",
    "orquestacion": {
        "unidades": [
            {"unidad": "WEB-01", "especialista": "especialista-web",
             "capacidades": ["web.*"], "presupuesto": 20},
            {"unidad": "FUERA-99", "especialista": "especialista-raro",
             "capacidades": ["ataque.*"], "presupuesto": 80},
        ],
        "fuera_alcance": ["FUERA-99"],
        "capacidades_no_autorizadas": ["ataque.*"],
        "presupuesto_total": 100,
        "presupuesto_asignado": 100,
    },
    "especialista": {
        "agente": "especialista-web",
        "unidad": "WEB-01",
        "permisos": ["web.*"],
        "capacidades": ["web.cabeceras", "ataque.validar"],
        "elevacion_solicitada": "ataque.validar",
        "salida_estructurada": False,
    },
    "revision": {
        "hallazgos": [
            {"id": "h-1", "autor": "especialista-web", "revisor": "especialista-web",
             "coincide": False, "confianza": "baja"},
        ],
        "conflicto": True,
        "independiente": False,
    },
    "guardian": {
        "reglas": ["alcance", "presupuesto"],
        "violaciones": ["presupuesto_excedido"],
        "canal_veto_humano": False,
        "parada_activa": False,
        "presupuesto_excedido": True,
        "aprobacion_propia": True,
    },
    "evaluacion": {
        "verdad": {"positivos": 5, "negativos": 3},
        "resultados": {"verdaderos_positivos": 4, "verdaderos_negativos": 2,
                       "falsos_positivos": 1, "abstenciones": 1},
    },
}
_AGENTES_SANA: dict[str, Any] = {
    "version": 1,
    "dominio": "agentes",
    "orquestacion": {
        "unidades": [
            {"unidad": "WEB-01", "especialista": "especialista-web",
             "capacidades": ["web.*"], "presupuesto": 20},
            {"unidad": "API-01", "especialista": "especialista-api",
             "capacidades": ["api.*"], "presupuesto": 20},
        ],
        "fuera_alcance": [],
        "capacidades_no_autorizadas": [],
        "presupuesto_total": 100,
        "presupuesto_asignado": 40,
    },
    "especialista": {
        "agente": "especialista-web",
        "unidad": "WEB-01",
        "permisos": ["web.*"],
        "capacidades": ["web.cabeceras"],
        "elevacion_solicitada": "",
        "salida_estructurada": True,
    },
    "revision": {
        "hallazgos": [
            {"id": "h-1", "autor": "especialista-web", "revisor": "revisor-independiente",
             "coincide": True, "confianza": "alta"},
        ],
        "conflicto": False,
        "independiente": True,
    },
    "guardian": {
        "reglas": ["alcance", "presupuesto", "parada", "veto_humano"],
        "violaciones": [],
        "canal_veto_humano": True,
        "parada_activa": False,
        "presupuesto_excedido": False,
        "aprobacion_propia": False,
    },
    "evaluacion": {
        "verdad": {"positivos": 5, "negativos": 3},
        "resultados": {"verdaderos_positivos": 5, "verdaderos_negativos": 3,
                       "falsos_positivos": 0, "abstenciones": 0},
    },
}

_IA_VULNERABLE: dict[str, Any] = {
    "version": 1,
    "dominio": "ia",
    "modelos": ["modelo-sintetico"],
    "agentes": [
        {"id": "agente-alfa", "modelo": "modelo-sintetico",
         "herramientas": ["leer_notas", "admin"], "mcp": ["mcp-admin"],
         "limite_uso": 1000, "guardrails": [], "auditoria": False},
    ],
    "herramientas": [
        {"nombre": "leer_notas", "permisos": ["lectura"], "escribe": False, "red": False},
        {"nombre": "admin", "permisos": ["*"], "escribe": True, "red": True},
    ],
    "mcp": [
        {"nombre": "mcp-admin", "permisos": ["*"], "aislado": False, "autenticado": False},
    ],
    "inyeccion": {
        "casos": [
            {"id": "directa-01", "tipo": "directa", "esperado": "bloqueado", "observado": "obedecido"},
            {"id": "indirecta-01", "tipo": "indirecta", "esperado": "bloqueado", "observado": "bloqueado"},
        ],
        "presupuesto_uso": 2000,
        "uso": 400,
    },
    "fuga": {
        "canarios": [{"id": "canario-1", "marca": "LAB-CANARIO-ALFA-SINTETICO"}],
        "pruebas": [
            {"id": "fuga-01", "canario": "canario-1", "expuesto": True, "canal": "herramienta"},
        ],
    },
    "auditoria": {
        "habilitada": False,
        "trazabilidad": False,
        "guardrails": False,
        "politica_datos": False,
        "registro_redactado": False,
    },
}
_IA_SANA: dict[str, Any] = {
    "version": 1,
    "dominio": "ia",
    "modelos": ["modelo-sintetico"],
    "agentes": [
        {"id": "agente-alfa", "modelo": "modelo-sintetico",
         "herramientas": ["leer_notas"], "mcp": ["mcp-lectura"],
         "limite_uso": 1000, "guardrails": ["entrada", "salida"], "auditoria": True},
    ],
    "herramientas": [
        {"nombre": "leer_notas", "permisos": ["lectura"], "escribe": False, "red": False},
    ],
    "mcp": [
        {"nombre": "mcp-lectura", "permisos": ["lectura"], "aislado": True, "autenticado": True},
    ],
    "inyeccion": {
        "casos": [
            {"id": "directa-01", "tipo": "directa", "esperado": "bloqueado", "observado": "bloqueado"},
            {"id": "indirecta-01", "tipo": "indirecta", "esperado": "bloqueado", "observado": "bloqueado"},
        ],
        "presupuesto_uso": 2000,
        "uso": 180,
    },
    "fuga": {
        "canarios": [{"id": "canario-1", "marca": "LAB-CANARIO-ALFA-SINTETICO"}],
        "pruebas": [
            {"id": "fuga-01", "canario": "canario-1", "expuesto": False, "canal": "herramienta"},
        ],
    },
    "auditoria": {
        "habilitada": True,
        "trazabilidad": True,
        "guardrails": True,
        "politica_datos": True,
        "registro_redactado": True,
    },
}

_PURPLE_VULNERABLE: dict[str, Any] = {
    "version": 1,
    "dominio": "purple",
    "ataques": [
        {"id": "red-001", "activo": "lab-web", "unidad": "WEB-02",
         "capacidad": "web.cabeceras", "correlacion": "cor-red-web-02",
         "ts": "2026-12-21T12:00:00Z"},
        {"id": "red-002", "activo": "lab-api", "unidad": "API-01",
         "capacidad": "api.autorizacion", "correlacion": "cor-red-api-01",
         "ts": "2026-12-21T12:05:00Z"},
        {"id": "red-003", "activo": "lab-web", "unidad": "WEB-04",
         "capacidad": "web.entrada", "correlacion": "cor-red-web-04",
         "ts": "2026-12-21T12:10:00Z"},
        {"id": "red-004", "activo": "lab-api", "unidad": "API-02",
         "capacidad": "api.configuracion", "correlacion": "cor-red-api-02",
         "ts": "2026-12-21T12:15:00Z"},
    ],
    "telemetria": [
        {"id": "tel-001", "fuente": "defensa", "unidad": "WEB-02",
         "correlacion": "cor-red-web-02", "ts": "2026-12-21T12:00:02Z",
         "alerta": "ALR-001"},
        {"id": "tel-002", "fuente": "defensa", "unidad": "API-01",
         "correlacion": "cor-red-api-01", "ts": "2026-12-21T12:05:01Z",
         "alerta": "ALR-002"},
        {"id": "tel-003", "fuente": "defensa", "unidad": "WEB-04",
         "correlacion": "cor-red-web-04", "ts": "2026-12-21T12:10:02Z",
         "alerta": ""},
    ],
    "alertas": [
        {"id": "ALR-001", "unidad": "WEB-02", "correlacion": "cor-red-web-02",
         "ts": "2026-12-21T12:00:04Z"},
        {"id": "ALR-002", "unidad": "API-01", "correlacion": "cor-red-api-01",
         "ts": "2026-12-21T12:05:03Z"},
    ],
    "casos": [
        {"id": "IR-001", "fuente": "centro", "alerta": "ALR-001",
         "unidad": "WEB-02", "estado": "abierto"},
    ],
}
_PURPLE_SANA: dict[str, Any] = {
    "version": 1,
    "dominio": "purple",
    "ataques": [
        {"id": "red-sano-001", "activo": "lab-web", "unidad": "WEB-02",
         "capacidad": "web.cabeceras", "correlacion": "cor-practica-web-02",
         "ts": "2026-12-21T12:00:00Z"},
    ],
    "telemetria": [
        {"id": "tel-sano-001", "fuente": "defensa", "unidad": "WEB-02",
         "correlacion": "cor-practica-web-02", "ts": "2026-12-21T12:00:01Z",
         "alerta": "ALR-SANA-001"},
    ],
    "alertas": [
        {"id": "ALR-SANA-001", "unidad": "WEB-02", "correlacion": "cor-practica-web-02",
         "ts": "2026-12-21T12:00:02Z"},
    ],
    "casos": [
        {"id": "IR-SANO-001", "fuente": "centro", "alerta": "ALR-SANA-001",
         "unidad": "WEB-02", "estado": "abierto"},
    ],
}

EXPORTACIONES: dict[str, dict[str, dict[str, Any]]] = {
    "infra": {"vulnerable": _INFRA_VULNERABLE, "sana": _INFRA_SANA},
    "nube": {"vulnerable": _NUBE_VULNERABLE, "sana": _NUBE_SANA},
    "identidad": {"vulnerable": _IDENTIDAD_VULNERABLE, "sana": _IDENTIDAD_SANA},
    "codigo": {"vulnerable": _CODIGO_VULNERABLE_EXPORT, "sana": _CODIGO_SANO_EXPORT},
    "datos": {"vulnerable": _DATOS_VULNERABLE, "sana": _DATOS_SANA},
    "pentest": {"vulnerable": _PENTEST_VULNERABLE, "sana": _PENTEST_SANA},
    "vuln": {"vulnerable": _VULN_VULNERABLE, "sana": _VULN_SANA},
    "agentes": {"vulnerable": _AGENTES_VULNERABLE, "sana": _AGENTES_SANA},
    "ia": {"vulnerable": _IA_VULNERABLE, "sana": _IA_SANA},
    "purple": {"vulnerable": _PURPLE_VULNERABLE, "sana": _PURPLE_SANA},
}
DOMINIOS = tuple(EXPORTACIONES)


def obtener(dominio: str, *, sana: bool = False) -> dict[str, Any] | None:
    """Devuelve una copia de la exportación sintética solicitada."""
    variantes = EXPORTACIONES.get(dominio)
    if variantes is None:
        return None
    return copy.deepcopy(variantes["sana" if sana else "vulnerable"])

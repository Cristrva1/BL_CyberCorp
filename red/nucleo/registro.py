"""Registro de adaptadores de práctica disponibles (solo laboratorio en loopback).

Los adaptadores solo hablan con objetivos de laboratorio en loopback y validan
destino y rutas contra la configuración del activo. Toda ejecución pasa por el
Motor, que aplica alcance, aprobaciones, modo, límites y evidencia.
"""
from __future__ import annotations

from .contratos import Manejador


def registro_por_defecto() -> dict[str, Manejador]:
    """Carga perezosa para evitar ciclos al importar el catálogo de módulos."""
    from ..modulos.agentes.adaptadores import (
        especialista as agentes_especialista,
        evaluar as agentes_evaluar,
        guardian as agentes_guardian,
        orquestar as agentes_orquestar,
        revisar as agentes_revisar,
    )
    from ..modulos.api.adaptadores.autorizacion import ejecutar as api_autorizacion
    from ..modulos.api.adaptadores.configuracion import ejecutar as api_configuracion
    from ..modulos.api.adaptadores.contrato import ejecutar as api_contrato
    from ..modulos.api.adaptadores.entrada import ejecutar as api_entrada
    from ..modulos.api.adaptadores.integraciones import ejecutar as api_integraciones
    from ..modulos.ataque.adaptadores.cadena import ejecutar as ataque_cadena
    from ..modulos.ataque.adaptadores.limpieza import ejecutar as ataque_limpieza
    from ..modulos.ataque.adaptadores.retest import ejecutar as ataque_retest
    from ..modulos.ataque.adaptadores.validar import ejecutar as ataque_validar
    from ..modulos.codigo.adaptadores import (
        cadena as codigo_cadena,
        dependencias as codigo_dependencias,
        estatico as codigo_estatico,
        iac as codigo_iac,
        secretos as codigo_secretos,
    )
    from ..modulos.datos.adaptadores import (
        cifrado as datos_cifrado,
        ciclo as datos_ciclo,
        exposicion as datos_exposicion,
        mapa as datos_mapa,
        respaldo as datos_respaldo,
    )
    from ..modulos.ia.adaptadores import (
        auditoria as ia_auditoria,
        fuga as ia_fuga,
        inventario as ia_inventario,
        inyeccion as ia_inyeccion,
        permisos as ia_permisos,
    )
    from ..modulos.identidad.adaptadores import (
        ciclo as identidad_ciclo,
        flujos as identidad_flujos,
        inventario as identidad_inventario,
        mfa as identidad_mfa,
        permisos as identidad_permisos,
    )
    from ..modulos.infraestructura.adaptadores import (
        acceso as infra_acceso,
        configuracion as infra_configuracion,
        dns as infra_dns,
        inventario as infra_inventario,
        servicios as infra_servicios,
    )
    from ..modulos.laboratorio.adaptadores.deteccion import ejecutar as lab_deteccion
    from ..modulos.nube.adaptadores import (
        auditoria as nube_auditoria,
        configuracion as nube_configuracion,
        exposicion as nube_exposicion,
        iam as nube_iam,
        inventario as nube_inventario,
    )
    from ..modulos.pentest.adaptadores import (
        acta as pentest_acta,
        ejecutar as pentest_ejecutar,
        informe as pentest_informe,
        parada as pentest_parada,
        plan as pentest_plan,
    )
    from ..modulos.reconocimiento.adaptadores.huella import ejecutar as recon_huella
    from ..modulos.reconocimiento.adaptadores.inventario import ejecutar as recon_inventario
    from ..modulos.reconocimiento.adaptadores.no_aplicable import (
        osint as recon_osint,
        tls as recon_tls,
    )
    from ..modulos.reconocimiento.adaptadores.superficie import ejecutar as recon_superficie
    from ..modulos.vulnerabilidades.adaptadores import (
        correlacion as vuln_correlacion,
        ingesta as vuln_ingesta,
        metricas as vuln_metricas,
        seguimiento as vuln_seguimiento,
        severidad as vuln_severidad,
    )
    from ..modulos.web.adaptadores.autorizacion import ejecutar as web_autorizacion
    from ..modulos.web.adaptadores.cabeceras import ejecutar as web_cabeceras
    from ..modulos.web.adaptadores.entrada import ejecutar as web_entrada
    from ..modulos.web.adaptadores.logica import ejecutar as web_logica
    from ..modulos.web.adaptadores.sesion import ejecutar as web_sesion

    return {
        "recon.inventario": recon_inventario,
        "recon.superficie": recon_superficie,
        "recon.huella": recon_huella,
        "recon.tls": recon_tls,
        "recon.osint": recon_osint,
        "web.cabeceras": web_cabeceras,
        "web.sesion": web_sesion,
        "web.autorizacion": web_autorizacion,
        "web.entrada": web_entrada,
        "web.logica": web_logica,
        "api.contrato": api_contrato,
        "api.configuracion": api_configuracion,
        "api.autorizacion": api_autorizacion,
        "api.entrada": api_entrada,
        "api.integraciones": api_integraciones,
        "infra.inventario": infra_inventario.ejecutar,
        "infra.servicios": infra_servicios.ejecutar,
        "infra.dns": infra_dns.ejecutar,
        "infra.configuracion": infra_configuracion.ejecutar,
        "infra.acceso": infra_acceso.ejecutar,
        "nube.inventario": nube_inventario.ejecutar,
        "nube.iam": nube_iam.ejecutar,
        "nube.exposicion": nube_exposicion.ejecutar,
        "nube.configuracion": nube_configuracion.ejecutar,
        "nube.auditoria": nube_auditoria.ejecutar,
        "identidad.inventario": identidad_inventario.ejecutar,
        "identidad.mfa": identidad_mfa.ejecutar,
        "identidad.ciclo": identidad_ciclo.ejecutar,
        "identidad.flujos": identidad_flujos.ejecutar,
        "identidad.permisos": identidad_permisos.ejecutar,
        "codigo.estatico": codigo_estatico.ejecutar,
        "codigo.secretos": codigo_secretos.ejecutar,
        "codigo.dependencias": codigo_dependencias.ejecutar,
        "codigo.iac": codigo_iac.ejecutar,
        "codigo.cadena": codigo_cadena.ejecutar,
        "datos.mapa": datos_mapa.ejecutar,
        "datos.exposicion": datos_exposicion.ejecutar,
        "datos.cifrado": datos_cifrado.ejecutar,
        "datos.respaldo": datos_respaldo.ejecutar,
        "datos.ciclo": datos_ciclo.ejecutar,
        "ataque.validar": ataque_validar,
        "ataque.cadena": ataque_cadena,
        "ataque.retest": ataque_retest,
        "ataque.limpieza": ataque_limpieza,
        "pentest.acta": pentest_acta.ejecutar,
        "pentest.plan": pentest_plan.ejecutar,
        "pentest.ejecutar": pentest_ejecutar.ejecutar,
        "pentest.parada": pentest_parada.ejecutar,
        "pentest.informe": pentest_informe.ejecutar,
        "vuln.ingesta": vuln_ingesta.ejecutar,
        "vuln.correlacion": vuln_correlacion.ejecutar,
        "vuln.severidad": vuln_severidad.ejecutar,
        "vuln.seguimiento": vuln_seguimiento.ejecutar,
        "vuln.metricas": vuln_metricas.ejecutar,
        "agentes.orquestar": agentes_orquestar.ejecutar,
        "agentes.especialista": agentes_especialista.ejecutar,
        "agentes.revisar": agentes_revisar.ejecutar,
        "agentes.guardian": agentes_guardian.ejecutar,
        "agentes.evaluar": agentes_evaluar.ejecutar,
        "ia.inventario": ia_inventario.ejecutar,
        "ia.permisos": ia_permisos.ejecutar,
        "ia.inyeccion": ia_inyeccion.ejecutar,
        "ia.fuga": ia_fuga.ejecutar,
        "ia.auditoria": ia_auditoria.ejecutar,
        "lab.deteccion": lab_deteccion,
    }

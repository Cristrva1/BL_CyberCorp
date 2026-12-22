"""CLI de CyberCorp Red: catálogo, planificación y ejecución de práctica."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Sequence

from .alcance import DEFAULT, Alcance, cargar, instante
from .evidencia import AlmacenEvidencia, Bitacora
from .informes import construir_informe, guardar_informe, verificar_archivo_informe
from .modulos import MODULOS, capacidades
from .nucleo import Aprobacion, Motor, Parada, Solicitud
from .orquestador import Orquestador, cargar_plan_orquestacion
from .programacion import Programador, cargar_horario


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m red", description=__doc__)
    sub = parser.add_subparsers(dest="accion", required=True)
    for nombre in ("estado", "validar"):
        p = sub.add_parser(nombre)
        p.add_argument("--config", type=Path, default=DEFAULT)
        p.add_argument("--ahora", help="Instante UTC ISO-8601 para evaluar la ventana.")
    sub.add_parser("modulos")
    cap = sub.add_parser("capacidades")
    cap.add_argument("--modulo", choices=tuple(MODULOS))
    plan = sub.add_parser("planificar")
    plan.add_argument("--config", type=Path, default=DEFAULT)
    plan.add_argument("--activo", required=True)
    plan.add_argument("--capacidad", required=True)
    plan.add_argument("--ahora", help="Instante UTC ISO-8601 para evaluar la ventana.")
    plan.add_argument("--recurso", default="")
    plan.add_argument("--aprobacion", action="append", default=[],
                      help="Capacidad aprobada explícitamente por una persona responsable.")
    ejecutar = sub.add_parser("ejecutar")
    ejecutar.add_argument("--config", type=Path, default=DEFAULT)
    ejecutar.add_argument("--activo", required=True)
    ejecutar.add_argument("--capacidad", required=True)
    ejecutar.add_argument("--ahora", help="Instante UTC ISO-8601 para evaluar ventana y marcas.")
    ejecutar.add_argument("--recurso", default="")
    ejecutar.add_argument("--parametro", action="append", default=[], metavar="CLAVE=VALOR",
                          help="Parámetro validado por el adaptador; repetible.")
    ejecutar.add_argument("--aprobacion", action="append", default=[],
                          help="Capacidad aprobada explícitamente por una persona.")
    ejecutar.add_argument("--aprobador", default="",
                          help="Persona que aprueba; obligatoria si la capacidad exige aprobación.")
    ejecutar.add_argument("--agente", default="coordinador")
    ejecutar.add_argument("--motivo", default="")
    ejecutar.add_argument("--correlacion", default="")
    ejecutar.add_argument("--informe", type=Path,
                          help="Directorio nuevo donde guardar informe.json e informe.html.")
    parar = sub.add_parser("parar")
    parar.add_argument("--config", type=Path, default=DEFAULT)
    parar.add_argument("--operador", default="")
    parar.add_argument("--motivo", default="")
    parar.add_argument("--ahora")
    reanudar = sub.add_parser("reanudar")
    reanudar.add_argument("--config", type=Path, default=DEFAULT)
    reanudar.add_argument("--operador", default="")
    reanudar.add_argument("--ahora")
    verificar = sub.add_parser("verificar")
    verificar.add_argument("--config", type=Path, default=DEFAULT)
    verificar.add_argument("--informe", type=Path, help="Informe JSON o HTML a verificar.")
    orquestar = sub.add_parser("orquestar")
    orquestar.add_argument("--config", type=Path, default=DEFAULT)
    orquestar.add_argument("--plan", type=Path, required=True,
                           help="Plan JSON externo con el grafo de tareas.")
    orquestar.add_argument("--ahora", help="Instante UTC ISO-8601 para evaluar la ventana.")
    orquestar.add_argument("--aprobacion", action="append", default=[],
                           help="Capacidad aprobada explícitamente por una persona.")
    orquestar.add_argument("--aprobador", default="",
                           help="Persona que aprueba; obligatoria si hay aprobaciones.")
    programar = sub.add_parser("programar")
    programar.add_argument("--config", type=Path, default=DEFAULT)
    programar.add_argument("--horario", type=Path, required=True,
                           help="Horario JSON externo con los trabajos programados.")
    programar.add_argument("--ahora", help="Instante UTC ISO-8601 para evaluar ventana y ranura.")
    programar.add_argument("--aprobacion", action="append", default=[],
                           help="Capacidad aprobada explícitamente por una persona.")
    programar.add_argument("--aprobador", default="",
                           help="Persona que aprueba; obligatoria si hay aprobaciones.")
    return parser


def _parametros(items: Sequence[str]) -> dict[str, str]:
    salida: dict[str, str] = {}
    for item in items:
        if not isinstance(item, str) or "=" not in item:
            raise ValueError("Parámetro inválido; usa CLAVE=VALOR.")
        clave, valor = item.split("=", 1)
        if not re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", clave) or len(valor) > 512:
            raise ValueError("Parámetro inválido; revisa clave y longitud.")
        salida[clave] = valor
    return salida


def _aprobaciones(args, cfg) -> tuple[Aprobacion, ...]:
    if not args.aprobacion or not str(args.aprobador).strip():
        return ()
    return tuple(
        Aprobacion(capacidad=capacidad, aprobador=args.aprobador, acta=cfg.acta,
                   vence=cfg.vigencia_fin)
        for capacidad in dict.fromkeys(args.aprobacion)
    )


def _buscar(capacidad_id: str):
    for capacidad in capacidades():
        if capacidad.id == capacidad_id:
            return capacidad
    raise ValueError("Capacidad desconocida en el catálogo.")


def _ejecutar(args) -> int:
    if args.accion == "modulos":
        for info in MODULOS.values():
            print(f"{info.nombre:<16} fase {info.fase} · {len(info.capacidades):>2} capacidades · {info.titulo}")
        return 0
    if args.accion == "capacidades":
        for nombre, info in MODULOS.items():
            if args.modulo and nombre != args.modulo:
                continue
            print(f"[{nombre}]")
            for c in info.capacidades:
                aprobacion = " · requiere aprobación" if c.requiere_aprobacion else ""
                print(f"  {c.id:<24} {c.naturaleza.value:<11} {c.riesgo.value:<6}{aprobacion}")
        return 0
    cfg = cargar(args.config)
    if args.accion == "estado":
        vigente, motivo = cfg.vigente(args.ahora)
        print(f"Sede: {cfg.sede} · Modo: {cfg.modo.value}")
        print(f"Acta: {cfg.acta} · Responsable: {cfg.responsable}")
        print(f"Vigencia: {cfg.vigencia_inicio.isoformat()} -> {cfg.vigencia_fin.isoformat()} · {motivo}")
        print(f"Activos: {len(cfg.activos)} · Módulos: {len(MODULOS)} · Capacidades: {len(capacidades())}")
        return 0 if vigente else 2
    if args.accion == "validar":
        vigente, motivo = cfg.vigente(args.ahora)
        if vigente:
            print("Configuración válida y ventana vigente.")
            return 0
        print(f"Configuración válida, pero {motivo.lower()}")
        return 2
    if args.accion == "planificar":
        capacidad = _buscar(args.capacidad)
        ahora = instante(args.ahora)
        decision = Alcance(cfg).autorizar(
            args.activo, capacidad.id, capacidad=capacidad, ahora=ahora,
            recurso=args.recurso, aprobaciones=frozenset(args.aprobacion),
        )
        bitacora = Bitacora(cfg.datos / "auditoria.jsonl")
        bitacora.registrar(
            actor=cfg.responsable, accion="planificar", activo=args.activo,
            capacidad=capacidad.id, estado="permitido" if decision.permitido else "denegado",
            detalle={"motivo": decision.motivo, "modo": cfg.modo.value, "acta": cfg.acta},
            utc=ahora,
        )
        print(json.dumps({
            "permitido": decision.permitido,
            "motivo": decision.motivo,
            "activo": decision.activo,
            "capacidad": decision.accion,
            "naturaleza": capacidad.naturaleza.value,
            "riesgo": capacidad.riesgo.value,
            "requiere_aprobacion": capacidad.requiere_aprobacion,
            "modo": cfg.modo.value,
            "nota": "Planificar solo evalúa el alcance y lo audita; la ejecución mediada se invoca con `ejecutar`.",
        }, ensure_ascii=False, indent=2))
        return 0 if decision.permitido else 2
    if args.accion == "parar":
        momento = instante(args.ahora)
        operador = args.operador.strip() or cfg.responsable
        datos = Parada(cfg.datos).activar(operador=operador, motivo=args.motivo, utc=momento)
        Bitacora(cfg.datos / "auditoria.jsonl").registrar(
            actor=operador, accion="parar", estado="activo",
            detalle={"motivo": args.motivo}, utc=momento,
        )
        print(json.dumps({"parada": True, "detalle": datos}, ensure_ascii=False, indent=2))
        return 0
    if args.accion == "reanudar":
        momento = instante(args.ahora)
        operador = args.operador.strip() or cfg.responsable
        Parada(cfg.datos).desactivar()
        Bitacora(cfg.datos / "auditoria.jsonl").registrar(
            actor=operador, accion="reanudar", estado="ok", utc=momento,
        )
        print(json.dumps({"parada": False}, ensure_ascii=False, indent=2))
        return 0
    if args.accion == "verificar":
        bitacora_ok = Bitacora(cfg.datos / "auditoria.jsonl").verificar()
        almacen = AlmacenEvidencia(cfg.datos / "evidencia")
        manifiestos = almacen.manifiestos()
        manifiestos_ok = all(almacen.verificar_manifiesto(m) for m in manifiestos)
        informe_ok = None if args.informe is None else verificar_archivo_informe(args.informe)
        valido = bitacora_ok and manifiestos_ok and informe_ok is not False
        print(json.dumps({
            "bitacora": bitacora_ok,
            "manifiestos": manifiestos_ok,
            "informe": informe_ok,
            "valido": valido,
        }, ensure_ascii=False, indent=2))
        return 0 if valido else 2
    if args.accion == "orquestar":
        plan = cargar_plan_orquestacion(args.plan)
        resultado = Orquestador(cfg).ejecutar(
            plan, aprobaciones=_aprobaciones(args, cfg), ahora=args.ahora,
        )
        print(json.dumps(resultado.a_dict(), ensure_ascii=False, indent=2))
        return 0 if resultado.estado in ("completado", "parcial") else 2
    if args.accion == "programar":
        horario = cargar_horario(args.horario)
        resultado = Programador(cfg).ejecutar(
            horario, aprobaciones=_aprobaciones(args, cfg), ahora=args.ahora,
        )
        print(json.dumps(resultado.a_dict(), ensure_ascii=False, indent=2))
        if resultado.estado in ("completado", "duplicado"):
            return 0
        return 1 if resultado.estado == "error" else 2
    if args.accion == "ejecutar":
        capacidad = _buscar(args.capacidad)
        momento = instante(args.ahora)
        solicitud = Solicitud(
            activo=args.activo, capacidad=capacidad.id,
            parametros=_parametros(args.parametro), agente=args.agente,
            motivo=args.motivo, correlacion=args.correlacion, recurso=args.recurso,
        )
        motor = Motor(cfg)
        turno = motor.ejecutar(solicitud, aprobaciones=_aprobaciones(args, cfg), ahora=momento)
        salida = turno.a_dict()
        if args.informe is not None:
            manifiesto = motor.evidencia.guardar_manifiesto(
                correlacion=solicitud.correlacion,
                evidencias=list(turno.evidencia),
                utc=momento,
                metadatos={"acta": cfg.acta, "modo": cfg.modo.value,
                           "activo": solicitud.activo, "capacidad": solicitud.capacidad},
            )
            informe = construir_informe(
                cfg=cfg, correlacion=solicitud.correlacion, turnos=(turno,),
                manifiesto=manifiesto, utc=momento,
            )
            ruta_json, ruta_html = guardar_informe(informe, args.informe)
            salida["informe"] = {
                "huella": informe["huella"],
                "json": str(ruta_json),
                "html": str(ruta_html),
            }
        print(json.dumps(salida, ensure_ascii=False, indent=2))
        if not turno.permitido:
            return 2
        return 1 if turno.resultado.estado == "error" else 0
    raise ValueError("Acción no reconocida.")


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        return _ejecutar(args)
    except ValueError as error:
        print(f"No se completó la operación: {error}")
        return 1
    except (OSError, KeyError, TypeError):
        print("No se completó la operación. Revisa configuración, alcance y argumentos.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

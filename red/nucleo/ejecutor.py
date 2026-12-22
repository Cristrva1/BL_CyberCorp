"""Núcleo ejecutable Red: guardián, aprobación, presupuesto, tasa, timeout y parada.

El motor no conoce tecnologías concretas: delega en adaptadores registrados y
siempre aplica el alcance antes de ejecutar. En Fase 1 los adaptadores de
ejemplo solo operan objetivos de laboratorio en loopback.
"""
from __future__ import annotations

import json
import threading
import time
from collections import deque
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

from cyber.base import serial
from ..alcance import Alcance, Config, instante
from ..evidencia import AlmacenEvidencia, Bitacora, redactar
from ..modelo import Decision, Resultado
from ..modulos import capacidades as catalogo_capacidades
from .contratos import (
    AccionBloqueada,
    Aprobacion,
    CapacidadDesconocida,
    ContextoEjecucion,
    ErrorNucleo,
    LimiteConcurrencia,
    Manejador,
    ParadaActiva,
    Plan,
    PresupuestoAgotado,
    ResultadoTurno,
    Salida,
    Solicitud,
    Tarea,
    TiempoExcedido,
)
from .registro import registro_por_defecto


class Parada:
    """Interruptor de parada persistente por sede de datos (kill switch)."""

    NOMBRE = "PARADA.json"

    def __init__(self, datos: Path):
        self.directorio = Path(datos)
        self.ruta = self.directorio / self.NOMBRE

    def activa(self) -> bool:
        return self.ruta.is_file()

    def estado(self) -> dict[str, Any]:
        if not self.activa():
            return {"activa": False}
        try:
            detalle = json.loads(self.ruta.read_text("utf-8"))
        except (OSError, ValueError):
            detalle = {}
        return {"activa": True, "detalle": redactar(detalle)}

    def activar(self, *, operador: str, motivo: str = "", utc: str | datetime | None = None) -> dict[str, Any]:
        if not isinstance(operador, str) or not operador.strip() or len(operador) > 64:
            raise ValueError("Operador inválido para la parada.")
        if not isinstance(motivo, str) or len(motivo) > 200:
            raise ValueError("Motivo inválido para la parada.")
        if self.activa():
            raise ValueError("La parada ya está activa.")
        momento = instante(utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        datos = {"utc": momento, "operador": operador.strip(), "motivo": motivo.strip()}
        self.directorio.mkdir(parents=True, exist_ok=True)
        try:
            with self.ruta.open("x", encoding="utf-8", newline="\n") as archivo:
                archivo.write(serial(datos) + "\n")
        except FileExistsError:
            raise ValueError("La parada ya está activa.") from None
        return datos

    def desactivar(self) -> None:
        if not self.activa():
            raise ValueError("La parada no está activa.")
        self.ruta.unlink()


class LimitadorTasa:
    """Ventana deslizante de peticiones por minuto; espera si se supera el cupo."""

    def __init__(self, maximo_por_minuto: int, *, reloj: Callable[[], float] = time.monotonic,
                 dormir: Callable[[float], None] = time.sleep, ventana: float = 60.0):
        if type(maximo_por_minuto) is not int or maximo_por_minuto < 1:
            raise ValueError("Límite de tasa inválido.")
        self.maximo = maximo_por_minuto
        self.ventana = float(ventana)
        self._reloj = reloj
        self._dormir = dormir
        self._marcas: deque[float] = deque()
        self._lock = threading.Lock()

    def adquirir(self) -> None:
        while True:
            with self._lock:
                ahora = float(self._reloj())
                while self._marcas and ahora - self._marcas[0] >= self.ventana:
                    self._marcas.popleft()
                if len(self._marcas) < self.maximo:
                    self._marcas.append(ahora)
                    return
                espera = self.ventana - (ahora - self._marcas[0])
            self._dormir(max(espera, 0.001))


class Presupuesto:
    """Contador de acciones del turno, seguro para ejecuciones concurrentes."""

    def __init__(self, maximo: int):
        if type(maximo) is not int or maximo < 1:
            raise ValueError("Presupuesto inválido.")
        self.maximo = maximo
        self._usadas = 0
        self._lock = threading.Lock()

    @property
    def usadas(self) -> int:
        with self._lock:
            return self._usadas

    @property
    def restantes(self) -> int:
        with self._lock:
            return max(0, self.maximo - self._usadas)

    def consumir(self) -> int:
        with self._lock:
            if self._usadas >= self.maximo:
                raise PresupuestoAgotado("Presupuesto de acciones agotado para el turno.")
            self._usadas += 1
            return self._usadas


class Motor:
    """Ejecutor mediado: alcance, aprobación humana, límites y evidencia."""

    def __init__(
        self,
        cfg: Config,
        *,
        alcance: Alcance | None = None,
        bitacora: Bitacora | None = None,
        evidencia: AlmacenEvidencia | None = None,
        manejadores: Mapping[str, Manejador] | None = None,
        parada: Parada | None = None,
        reloj: Callable[[], float] = time.monotonic,
        dormir: Callable[[float], None] = time.sleep,
        ahora: Callable[[], datetime] | None = None,
    ):
        self.cfg = cfg
        self.alcance = alcance or Alcance(cfg)
        self.bitacora = bitacora or Bitacora(cfg.datos / "auditoria.jsonl")
        self.evidencia = evidencia or AlmacenEvidencia(cfg.datos / "evidencia")
        self.parada = parada or Parada(cfg.datos)
        self._manejadores: dict[str, Manejador] = dict(
            manejadores if manejadores is not None else registro_por_defecto()
        )
        self._capacidades = {c.id: c for c in catalogo_capacidades()}
        self._presupuesto = Presupuesto(cfg.presupuesto_acciones)
        self._tasa = LimitadorTasa(cfg.max_peticiones_por_minuto, reloj=reloj, dormir=dormir)
        self._semaforo = threading.BoundedSemaphore(cfg.max_concurrencia)
        self._auditoria_lock = threading.Lock()
        self._ahora = ahora or (lambda: datetime.now(timezone.utc))

    @property
    def restantes(self) -> int:
        return self._presupuesto.restantes

    def registrar(self, *, actor: str, accion: str, activo: str = "", capacidad: str = "",
                  estado: str = "ok", detalle: dict[str, Any] | None = None,
                  utc: str | datetime | None = None) -> dict[str, Any]:
        """Registra un evento en la bitácora encadenada con exclusión mutua."""
        with self._auditoria_lock:
            return self.bitacora.registrar(
                actor=actor, accion=accion, activo=activo, capacidad=capacidad,
                estado=estado, detalle=detalle or {}, utc=utc,
            )

    def _ids_aprobados(self, aprobaciones: Sequence[Aprobacion],
                       solicitud: Solicitud, ahora: datetime) -> frozenset[str]:
        """Devuelve las capacidades con aprobación humana válida en este turno."""
        validas: set[str] = set()
        for aprobacion in aprobaciones:
            if not isinstance(aprobacion, Aprobacion):
                continue
            if aprobacion.acta != self.cfg.acta:
                continue
            if aprobacion.aprobador.strip().casefold() == solicitud.agente.strip().casefold():
                continue
            if aprobacion.vence is not None:
                try:
                    if instante(aprobacion.vence) < ahora:
                        continue
                except (TypeError, ValueError):
                    continue
            validas.add(aprobacion.capacidad)
        return frozenset(validas)

    def _bloqueado(self, *, solicitud: Solicitud, decision: Decision, motivo: str,
                   ahora: datetime, estado_auditoria: str = "denegado",
                   resultado: Resultado | None = None) -> ResultadoTurno:
        resultado = resultado or Resultado(estado="bloqueado", resumen=motivo)
        self.registrar(
            actor=solicitud.agente, accion="ejecutar", activo=solicitud.activo,
            capacidad=solicitud.capacidad, estado=estado_auditoria,
            detalle={
                "correlacion": solicitud.correlacion,
                "motivo": motivo,
                "motivo_solicitud": solicitud.motivo,
                "modo": self.cfg.modo.value,
                "decision": decision.motivo,
            },
            utc=ahora,
        )
        return ResultadoTurno(
            correlacion=solicitud.correlacion,
            permitido=False,
            motivo=motivo,
            solicitud=solicitud,
            decision=decision,
            resultado=resultado,
            acciones_restantes=self._presupuesto.restantes,
        )

    def _error(self, *, solicitud: Solicitud, decision: Decision, motivo: str,
               ahora: datetime, duracion_ms: int, permitido: bool = True,
               estado_auditoria: str = "error", metricas: dict[str, Any] | None = None) -> ResultadoTurno:
        resultado = Resultado(estado="error", resumen=motivo, metricas=metricas or {})
        self.registrar(
            actor=solicitud.agente, accion="ejecutar", activo=solicitud.activo,
            capacidad=solicitud.capacidad, estado=estado_auditoria,
            detalle={
                "correlacion": solicitud.correlacion,
                "motivo": motivo,
                "motivo_solicitud": solicitud.motivo,
                "modo": self.cfg.modo.value,
                "duracion_ms": duracion_ms,
            },
            utc=ahora,
        )
        return ResultadoTurno(
            correlacion=solicitud.correlacion,
            permitido=permitido,
            motivo=motivo,
            solicitud=solicitud,
            decision=decision,
            resultado=resultado,
            duracion_ms=duracion_ms,
            acciones_restantes=self._presupuesto.restantes,
        )

    def ejecutar(self, solicitud: Solicitud, *, aprobaciones: Sequence[Aprobacion] = (),
                 ahora: str | datetime | None = None) -> ResultadoTurno:
        """Autoriza y ejecuta una solicitud a través del adaptador registrado."""
        if not isinstance(solicitud, Solicitud):
            raise ValueError("Se requiere una Solicitud Red.")
        if aprobaciones is None:
            aprobaciones = ()
        momento = instante(ahora) if ahora is not None else instante(self._ahora())
        capacidad = self._capacidades.get(solicitud.capacidad)
        if capacidad is None:
            decision = Decision(False, "Capacidad desconocida en el catálogo.",
                                solicitud.activo, solicitud.capacidad)
            return self._bloqueado(solicitud=solicitud, decision=decision,
                                   motivo=decision.motivo, ahora=momento)

        ids_aprobados = self._ids_aprobados(aprobaciones, solicitud, momento)
        decision = self.alcance.autorizar(
            solicitud.activo, capacidad.id, capacidad=capacidad, ahora=momento,
            recurso=solicitud.recurso, aprobaciones=ids_aprobados,
        )
        if not decision.permitido:
            return self._bloqueado(solicitud=solicitud, decision=decision,
                                   motivo=decision.motivo, ahora=momento)

        manejador = self._manejadores.get(capacidad.id)
        if manejador is None:
            motivo = "Capacidad sin adaptador registrado en esta fase."
            decision = Decision(False, motivo, solicitud.activo, capacidad.id,
                                requiere_aprobacion=capacidad.requiere_aprobacion)
            return self._bloqueado(solicitud=solicitud, decision=decision, motivo=motivo,
                                   ahora=momento, estado_auditoria="bloqueado")

        if self.parada.activa():
            motivo = "Parada activa: no se ejecutan nuevas acciones."
            decision = Decision(False, motivo, solicitud.activo, capacidad.id,
                                requiere_aprobacion=capacidad.requiere_aprobacion)
            return self._bloqueado(solicitud=solicitud, decision=decision, motivo=motivo,
                                   ahora=momento, estado_auditoria="bloqueado")

        # El cupo de tasa se espera fuera de los candados; luego se reevalúa la parada.
        self._tasa.adquirir()
        if self.parada.activa():
            motivo = "Parada activa: no se ejecutan nuevas acciones."
            decision = Decision(False, motivo, solicitud.activo, capacidad.id,
                                requiere_aprobacion=capacidad.requiere_aprobacion)
            return self._bloqueado(solicitud=solicitud, decision=decision, motivo=motivo,
                                   ahora=momento, estado_auditoria="bloqueado")

        if not self._semaforo.acquire(timeout=float(self.cfg.timeout_segundos)):
            motivo = "Límite de concurrencia agotado para el turno."
            decision = Decision(False, motivo, solicitud.activo, capacidad.id,
                                requiere_aprobacion=capacidad.requiere_aprobacion)
            return self._bloqueado(solicitud=solicitud, decision=decision, motivo=motivo,
                                   ahora=momento, estado_auditoria="bloqueado")

        liberado_en_hilo = False
        inicio = time.monotonic()
        try:
            if self.parada.activa():
                motivo = "Parada activa: no se ejecutan nuevas acciones."
                decision = Decision(False, motivo, solicitud.activo, capacidad.id,
                                    requiere_aprobacion=capacidad.requiere_aprobacion)
                return self._bloqueado(solicitud=solicitud, decision=decision, motivo=motivo,
                                       ahora=momento, estado_auditoria="bloqueado")
            try:
                self._presupuesto.consumir()
            except PresupuestoAgotado as exc:
                motivo = str(exc)
                decision = Decision(False, motivo, solicitud.activo, capacidad.id,
                                    requiere_aprobacion=capacidad.requiere_aprobacion)
                return self._bloqueado(solicitud=solicitud, decision=decision, motivo=motivo,
                                       ahora=momento, estado_auditoria="bloqueado")

            activo = self.cfg.activo(solicitud.activo)
            if activo is None:  # el guardián ya lo impidió; defensa adicional
                raise ValueError("Activo inexistente.")

            def peticion_extra() -> None:
                self._tasa.adquirir()

            def comprobar_parada() -> None:
                if self.parada.activa():
                    raise ParadaActiva("Parada activa: no se ejecutan nuevas peticiones.")

            contexto = ContextoEjecucion(
                cfg=self.cfg, activo=activo, solicitud=solicitud,
                timeout_segundos=float(self.cfg.timeout_segundos),
                _peticion=peticion_extra, _parada=comprobar_parada,
                aprobaciones=ids_aprobados, ahora=momento,
            )
            caja: dict[str, Any] = {}

            def ejecutar_hilo() -> None:
                try:
                    caja["valor"] = manejador(contexto)
                except BaseException as exc:  # se decide fuera del hilo
                    caja["error"] = exc
                finally:
                    self._semaforo.release()

            hilo = threading.Thread(target=ejecutar_hilo, daemon=True,
                                    name=f"red-{capacidad.id}")
            hilo.start()
            liberado_en_hilo = True
            hilo.join(float(self.cfg.timeout_segundos))
            duracion_ms = int((time.monotonic() - inicio) * 1000)
            if hilo.is_alive():
                return self._error(
                    solicitud=solicitud, decision=decision,
                    motivo="Tiempo máximo excedido por el adaptador.",
                    ahora=momento, duracion_ms=duracion_ms, permitido=True,
                    metricas={"timeout": True, "timeout_segundos": self.cfg.timeout_segundos},
                )
            if "error" in caja:
                error = caja["error"]
                if isinstance(error, AccionBloqueada):
                    motivo = str(error) or "Acción bloqueada por el adaptador."
                    decision = Decision(False, motivo, solicitud.activo, capacidad.id,
                                        requiere_aprobacion=capacidad.requiere_aprobacion)
                    return self._bloqueado(solicitud=solicitud, decision=decision, motivo=motivo,
                                           ahora=momento, estado_auditoria="bloqueado",
                                           resultado=Resultado(estado="bloqueado", resumen=motivo))
                if not isinstance(error, Exception):
                    error = ErrorNucleo("Fallo no controlado del adaptador.")
                return self._error(
                    solicitud=solicitud, decision=decision,
                    motivo=f"Fallo del adaptador ({type(error).__name__}).",
                    ahora=momento, duracion_ms=duracion_ms, permitido=True,
                    estado_auditoria="error",
                )

            salida = caja.get("valor")
            if (not isinstance(salida, Salida) or not isinstance(salida.resultado, Resultado)
                    or not isinstance(salida.resultado.estado, str) or not salida.resultado.estado
                    or not isinstance(salida.datos, dict)):
                return self._error(
                    solicitud=solicitud, decision=decision,
                    motivo="Salida inválida del adaptador.",
                    ahora=momento, duracion_ms=duracion_ms, permitido=True,
                )

            resultado = salida.resultado
            try:
                referencia = self.evidencia.guardar(
                    correlacion=solicitud.correlacion, activo=solicitud.activo,
                    capacidad=capacidad.id, datos=salida.datos, utc=momento,
                )
            except (OSError, ValueError) as exc:
                return self._error(
                    solicitud=solicitud, decision=decision,
                    motivo=f"No se pudo almacenar la evidencia ({type(exc).__name__}).",
                    ahora=momento, duracion_ms=duracion_ms, permitido=True,
                )

            evidencia_ids = tuple(dict.fromkeys((*resultado.evidencia, referencia["id"])))
            hallazgos = tuple(
                replace(h, evidencia=tuple(dict.fromkeys((*h.evidencia, referencia["id"]))))
                for h in resultado.hallazgos
            )
            resultado = replace(resultado, evidencia=evidencia_ids, hallazgos=hallazgos)
            self.registrar(
                actor=solicitud.agente, accion="ejecutar", activo=solicitud.activo,
                capacidad=capacidad.id, estado=resultado.estado,
                detalle={
                    "correlacion": solicitud.correlacion,
                    "motivo_solicitud": solicitud.motivo,
                    "modo": self.cfg.modo.value,
                    "resultado": resultado.estado,
                    "hallazgos": len(resultado.hallazgos),
                    "evidencia": referencia,
                    "duracion_ms": duracion_ms,
                },
                utc=momento,
            )
            return ResultadoTurno(
                correlacion=solicitud.correlacion,
                permitido=True,
                motivo="Ejecutado.",
                solicitud=solicitud,
                decision=decision,
                resultado=resultado,
                evidencia=(referencia,),
                duracion_ms=duracion_ms,
                acciones_restantes=self._presupuesto.restantes,
            )
        finally:
            if not liberado_en_hilo:
                self._semaforo.release()

    def ejecutar_plan(self, plan: Plan, *, ahora: str | datetime | None = None) -> tuple[ResultadoTurno, ...]:
        """Ejecuta tareas en orden; la parada detiene el turno antes de la siguiente."""
        if not isinstance(plan, Plan):
            raise ValueError("Se requiere un Plan Red.")
        resultados: list[ResultadoTurno] = []
        for tarea in plan.tareas:
            if not isinstance(tarea, Tarea):
                raise ValueError("Tarea de plan inválida.")
            if self.parada.activa():
                # Registra el bloqueo de la siguiente tarea y detiene el turno.
                resultados.append(self.ejecutar(tarea.solicitud, aprobaciones=tarea.aprobaciones, ahora=ahora))
                break
            resultados.append(self.ejecutar(tarea.solicitud, aprobaciones=tarea.aprobaciones, ahora=ahora))
            if not resultados[-1].permitido and self.parada.activa():
                break
        return tuple(resultados)


__all__ = [
    "AccionBloqueada", "Aprobacion", "CapacidadDesconocida", "ContextoEjecucion",
    "ErrorNucleo", "LimitadorTasa", "LimiteConcurrencia", "Manejador", "Motor",
    "Parada", "ParadaActiva", "Plan", "Presupuesto", "PresupuestoAgotado",
    "ResultadoTurno", "Salida", "Tarea", "TiempoExcedido", "registro_por_defecto",
]

# 0005 · Orquestador determinista por reglas y turno programado con deduplicación en loopback

- **Estado:** Aceptada (práctica en loopback, Fases 4 y 6 parciales)
- **Fecha:** 2026-12-22
- **Ámbito:** `red/entrada_json.py`, `red/orquestador.py`, `red/programacion.py`, `red/cli.py`, `tests/test_red_fase6.py`, `docs/red/PLAN.md`, `docs/red/README.md`, `docs/red/AGENTES.md`, `docs/red/ARQUITECTURA.md`, `red/modulos/agentes/README.md`

## Contexto

La práctica de Fases 0-5 cubría adaptadores y evaluación sobre exportaciones sintéticas, pero no existía un componente que ejecutara un grafo de tareas de Fase 4 ni un turno programado de Fase 6. Para avanzar sin salir del contrato de seguridad —loopback, sin red externa, sin secretos, sin LLM, sin proveedores y sin tocar el contrato del aula ni la CI pública— había que resolver dos problemas:

1. Despachar un DAG externo aplicando la matriz de permisos por rol fuera del prompt, comprobando aprobaciones humanas antes del primer despacho y dejando trazabilidad redactada sin crear un adaptador "paraguas" que invoque capacidades sin el `Motor`.
2. Ejecutar trabajos periódicos únicamente con alcance vigente y aprobado, sin repetir el mismo turno si se invoca dos veces en la misma ranura o si dos invocaciones coinciden, y bloqueando todo ante pausa o vencimiento, sin añadir un demonio ni dependencias del sistema operativo.

## Decisión

1. **Validación JSON acotada común (`red/entrada_json.py`).** Planes y horarios son archivos JSON externos de máximo 64 KiB con parámetros por tarea de máximo 4 KiB, claves simples (`[A-Za-z0-9_.-]{1,64}`) y rechazo de `NaN`/`Infinity`. Los errores se convierten en `ErrorPlanOrquestacion` o `ErrorHorario` (ambos `ValueError`) aptos para CLI.
2. **Orquestador determinista (`red/orquestador.py`).** `PlanOrquestacion` exige `version: 1`, `correlacion`, `activo` y 1-32 tareas con identificadores únicos, dependencias existentes y sin ciclos. La matriz fija `ROLES` vive en código (no en el plan ni en contenido del objetivo) y `agente_por_capacidad()` asigna el especialista del módulo cuando no se declara agente. Antes de ejecutar la primera tarea se prevalidan todas: capacidad del catálogo, rol conocido, permiso en la matriz y aprobación válida (acta de la configuración, no vencida y aprobador distinto del agente) cuando la capacidad la exige. Cualquier fallo rechaza el plan completo sin llamar al `Motor`. Cada tarea se despacha exclusivamente con `Motor.ejecutar()`; las dependencias solo continúan con estados `{ok, sin_hallazgo, hallazgo}`. La parada (previa o activada durante el turno), un bloqueo o un error detienen el resto; si solo quedan tareas omitidas por dependencia no continuable el estado es `parcial`. El tablero redactado se guarda en `<datos>/tableros/<correlacion>.json` sin duraciones ni contenido crudo, con referencias de evidencia y solo parámetros redactados; la bitácora registra el evento `orquestar`. El plan se trata como dato: ningún texto del objetivo o de parámetros cambia el DAG ni se interpreta como instrucción.
3. **Turno programado (`red/programacion.py`).** `Horario` exige `version: 1` y 1-32 trabajos (`id`, `activo`, `capacidad`, `cada_minutos` entre 1 y 10080, parámetros y metadatos opcionales). `Programador.ejecutar()` calcula la hora en UTC y: (a) si la parada está activa o la ventana no está vigente, no reclama ninguna ranura ni ejecuta nada; (b) para cada trabajo calcula la ranura determinista `floor(minutos_utc / cada_minutos)` y crea `<datos>/programacion/turnos/<id>-<ranura>.json` en modo exclusivo (`x`) antes de ejecutar, de modo que una ranura ya reclamada se informa como `duplicado` sin llamar al `Motor`; (c) ejecuta con `Motor.ejecutar()` y las aprobaciones aportadas, con correlación `prog-<id>-<ranura>`; (d) cierra el reclamo con el resultado y añade una línea redactada a `<datos>/programacion/historial.jsonl`; (e) se detiene si un trabajo queda bloqueado o termina en error, sin reclamar las ranuras restantes. `metricas_historicas()` agrega registros, ejecutados, duplicados, bloqueados, errores, hallazgos, tasa de ejecución y desglose por estado y activo. No hay daemon: la periodicidad la invoca explícitamente el entorno autorizado.
4. **CLI (`red/cli.py`).** Se añaden `orquestar --plan` y `programar --horario`, ambos con `--config`, `--ahora`, `--aprobacion` y `--aprobador`. `orquestar` devuelve `0` en `completado`/`parcial` y `2` en `rechazado`/`detenido`; `programar` devuelve `0` en `completado`/`duplicado`, `2` en `bloqueado`/`detenido` y `1` en `error`; los archivos inválidos o ausentes devuelven `1`.
5. **Sin cambios de catálogo ni de estado.** Los 65 adaptadores registrados y los 15 módulos en estado `base` no cambian; no se añaden dependencias; `config/red.toml.example` mantiene sus literales y solo actualiza el comentario de fase.

## Consecuencias

**Positivas.**
- La Fase 4 cuenta con un orquestador real que aplica permisos fuera del prompt, consume el `Motor` para toda acción y deja tablero reproducible y auditable sin LLM.
- La Fase 6 cubre el criterio operativo básico de ejecución programada autorizada: solo ventana vigente, aprobaciones por capacidad, deduplicación atómica por ranura, bloqueo por kill switch y métricas con denominadores explícitos.
- El mismo patrón de pruebas (positivo, negativo, fuente ausente, permiso denegado, aprobación, parada y reproducibilidad) queda cubierto en `tests/test_red_fase6.py`.

**Costes y límites.**
- La matriz de roles es fija y conservadora; añadir un rol o capacidad exige editar `ROLES` y sus pruebas.
- El tablero se sobrescribe por correlación; no hay histórico de tableros ni índice SQLite todavía.
- La deduplicación y el historial son locales a `<datos>` y no sustituyen custodia externa ni bloqueo entre máquinas.
- No hay planificador del sistema operativo, adaptador LLM, sincronización real de hallazgos con `centro`/`defensa`, retención/borrado aprobados ni aceptación firmada en infraestructura de cliente.
- `programar` y `orquestar` operan solo sobre adaptadores de práctica en loopback o exportaciones sintéticas; no habilitan herramientas reales ni activos fuera del laboratorio.

## Seguimiento

- Añadir histórico de tableros y métricas por periodo cuando exista almacenamiento local dedicado.
- Integrar la invocación explícita de `programar` con el planificador autorizado del entorno del cliente y custodia externa de evidencia.
- Diseñar el adaptador de modelo opcional con proveedor/modelo/endpoint por configuración externa y evaluación contra el laboratorio sintético antes de habilitar LLM.

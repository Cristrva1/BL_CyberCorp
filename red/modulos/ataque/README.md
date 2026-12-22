# Módulo `ataque`

**Fase:** 3–5 · **Estado:** `base` (catálogo y contrato; práctica en loopback) · [Volver al catálogo](../../../docs/red/MODULOS.md)

## Propósito

Validar hallazgos candidatos con la mínima prueba de concepto controlada, reversible y con limpieza; ejecutar cadenas multi-paso solo en modo `ataque_controlado`, con aprobación humana por acción o paso y sin persistencia, daño ni exfiltración.

## Activos y superficies

Cualquier activo autorizado con un hallazgo candidato trazable de los demás módulos; el alcance y las acciones deben estar explícitamente aprobados.

## Capacidades base

| ID | Naturaleza | Riesgo | Modos | Aprobación | Qué comprueba |
|---|---|---|---|---|---|
| `ataque.validar` | explotación | alto | solo ataque controlado | **sí** | Hallazgo candidato con prueba de concepto mínima y reversible |
| `ataque.cadena` | explotación | alto | solo ataque controlado | **sí** | Cadena multi-paso autorizada con control de daño y limpieza |
| `ataque.retest` | validación | medio | simulación, validación, ataque controlado | **sí** | Repetición de la validación tras la corrección en el mismo alcance |
| `ataque.limpieza` | validación | bajo | simulación, validación, ataque controlado | no | Reversión y documentación de artefactos de la prueba |

## Práctica disponible en Fase 3/5

`red/modulos/ataque/adaptadores/` implementa la validación controlada sobre los adaptadores de práctica de `reconocimiento`, `web`, `api` y las superficies de exportación en loopback:

- **`ataque.validar`** (`validar.py`): exige `Modo.ATAQUE_CONTROLADO` y aprobación humana por catálogo. Parámetros `origen` (capacidad validable, nunca `ataque.*` ni desconocida) y `parametros` (objeto o texto JSON acotado). Reejecuta el adaptador de origen y devuelve `hallazgo` con estado `confirmado` y la misma unidad que el origen, `sin_hallazgo` si no reproduce, `no_aplicable` si el origen no aplica o no tiene adaptador, y `sin_datos` si no hay conclusión. Unidad `ATQ-01`.
- **`ataque.retest`** (`retest.py`): acepta modos de validación y `ataque_controlado`, exige aprobación humana y repite la comprobación del origen. Si el origen sigue dando `hallazgo` devuelve `hallazgo` con estado `retest` (persistente, unidad `ATQ-02`); si da `sin_hallazgo`, devuelve `sin_hallazgo` con `remediado: True` y `retest: "remediado"`.
- **`ataque.limpieza`** (`limpieza.py`): sin aprobación; consulta por defecto `/portal/lab/estado` o `/api/lab/estado` (según tipo de activo), y con `limpiar: true` (o `"true"`/`"1"`/`"si"`) envía `POST` a `/portal/lab/limpiar` o `/api/lab/limpiar`, verifica de nuevo el estado y consume cupo de tasa por cada petición adicional. Si quedan artefactos residuales genera hallazgo `ATQ-03`; si el estado queda en cero devuelve `sin_hallazgo` con `revertido: True`. Permite sobrescribir `ruta_estado` y `ruta_limpiar` dentro de `ubicacion.rutas`.
- **`ataque.cadena`** (`cadena.py`): exige `Modo.ATAQUE_CONTROLADO` y aprobación humana. Acepta `pasos` como lista u objeto JSON acotado (máximo 8192 bytes) con 1–5 pasos; cada paso solo admite `capacidad` y `parametros`. Antes del primer paso valida y reautoriza la cadena completa: rechaza capacidades `ataque.*`, desconocidas o fuera de allowlist, exige la aprobación propia de cada paso que la requiera y devuelve `no_aplicable` con `motivo: paso_sin_adaptador` sin ejecutar nada si alguna capacidad no tiene adaptador. Ejecuta cada paso en un subcontexto con límites, parada y tasa del Motor, acumula hallazgos y se detiene si un paso devuelve un estado no continuable (`no_aplicable`, `sin_datos`, etc.). La evidencia guarda `pasos_totales`, `pasos_ejecutados`, `completada`, `detenida_en`, `hallazgos`, `pasos[]` y las métricas de cada paso.

**Reautorización del origen (`_origen.py`).** `validar`, `retest` y `cadena` no invocan adaptadores por nombre libre: `resolver_capacidad` valida el origen contra el catálogo, vuelve a llamar a `Alcance.autorizar()` para esa capacidad con las aprobaciones válidas del turno (`ctx.aprobaciones`) y el instante (`ctx.ahora`), y ejecuta el adaptador en un subcontexto con los mismos límites, parada y tasa del Motor. Un origen que exige aprobación propia (por ejemplo `web.autorizacion`) no se ejecuta con la sola aprobación de `ataque.validar` ni de `ataque.cadena`. Ver ADR 0002 y ADR 0004.

## Contrato a completar en Fase 3/5

- **Entradas:** hallazgo candidato con hipótesis, activo, capacidad de origen, parámetros validados, aprobación humana registrada, ventana y presupuesto.
- **Salidas:** `Resultado` con estado (confirmado, no reproducible, bloqueado, error), evidencia mínima y registro de limpieza.
- **Playbooks:** declarativos, con precondiciones, aserciones, radio de impacto, condición de parada, rollback y verificación de limpieza; sin cargas destructivas.
- **Evidencia:** prueba mínima suficiente para demostrar el efecto sin extraer datos; capturas redactadas y registro de artefactos revertidos.

## Límites y salvaguardas

Solo modo `ataque_controlado` para explotación; sin persistencia, borrado, cifrado de rescate, denegación de servicio, movimiento lateral no aprobado, exfiltración real ni ataque a terceros. Si el activo o la acción no están allowlist, se deniega antes de cualquier paso. La limpieza se verifica; si quedan residuos, se genera hallazgo y se recomienda limpiar y verificar. En la práctica actual toda interacción se limita a `127.0.0.1` y a rutas de la allowlist.

## Criterios de aceptación

- [x] Ninguna capacidad de explotación se planifica fuera de `ataque_controlado` ni sin aprobación (práctica en loopback).
- [x] Playbook de referencia sobre laboratorio sintético con rollback verificado (`ataque.limpieza`).
- [x] Prueba de que un paso fuera de alcance detiene la cadena y activa parada. (Se valida la cadena completa antes del primer paso: un origen no autorizado, sin aprobación propia o sin adaptador bloquea la ejecución sin dejar pasos a medias.)
- [x] Evidencia mínima sin datos reales y bitácora completa por turno.

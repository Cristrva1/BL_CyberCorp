# Módulo `vulnerabilidades`

**Fase:** 3 · **Estado:** `base` (catálogo y contrato; práctica en loopback) · [Volver al catálogo](../../../docs/red/MODULOS.md)

## Propósito

Gestionar el ciclo de vida de los hallazgos de todos los módulos y herramientas externas: ingesta normalizada, deduplicación y correlación, severidad con impacto y confianza, responsable, remediación, excepción con vencimiento, retest, cierre y métricas.

## Activos y superficies

Hallazgos candidatos y confirmados de cualquier superficie; expedientes de práctica y de engagement real separados.

## Capacidades base

| ID | Naturaleza | Riesgo | Modos | Aprobación | Qué comprueba |
|---|---|---|---|---|---|
| `vuln.ingesta` | lectura | bajo | todos | no | Normaliza hallazgos de módulos y herramientas externas |
| `vuln.correlacion` | lectura | bajo | todos | no | Deduplica y agrupa hallazgos equivalentes con trazabilidad |
| `vuln.severidad` | lectura | bajo | todos | no | Propone severidad con CVSS, impacto y confianza |
| `vuln.seguimiento` | lectura | bajo | todos | no | Gestiona estados, responsables, excepciones y retest |
| `vuln.metricas` | lectura | bajo | todos | no | Calcula cobertura, tiempos y tasa de falsos positivos |

## Práctica disponible en Fase 3

`red/modulos/vulnerabilidades/adaptadores/` implementa las cinco capacidades sobre la exportación sintética `vuln` del objetivo `expediente` (`/lab/exportaciones/vuln` vulnerable y `/lab/exportaciones/vuln/sana` control). Solo opera activos de `laboratorio` en loopback y rutas de `ubicacion.rutas`; si la fuente falta o es inválida devuelve `sin_datos`.

| Capacidad | Comprueba en la exportación | Resultado en práctica |
|---|---|---|
| `vuln.ingesta` | Valida forma y campos de los hallazgos; normaliza y cuenta duplicados por huella estable | `ok` con métricas `unicos` y `duplicados` |
| `vuln.correlacion` | Conflicto de severidad, confianza o evidencia entre hallazgos equivalentes | `hallazgo` `OBS-01` en vulnerable; `sin_hallazgo` en sano |
| `vuln.severidad` | Discrepancia entre severidad declarada, CVSS y confianza; ausencia de evidencia | `hallazgo` `OBS-01` en vulnerable; `ok` en sano |
| `vuln.seguimiento` | Transiciones a remediado sin retest, a aceptado sin responsable o excepciones sin vencimiento | `hallazgo` `OBS-01` en vulnerable; `sin_hallazgo` en sano |
| `vuln.metricas` | Cobertura sobre unidades totales y tasa de falsos positivos con periodo | `ok` con `cobertura_pct` y `tasa_falsos_positivos_pct` |

No cierra hallazgos ni modifica estados reales: propone y señala incumplimientos sobre la exportación. Pruebas en `tests/test_red_fase4.py`.

## Contrato a completar en Fase 3

- **Entradas:** `Hallazgo` de módulos, importaciones de escáneres aprobados, política de severidad y responsables.
- **Salidas:** hallazgo normalizado con ID estable, estado, severidad, evidencia, propietario, fecha y vínculo a unidad; métricas con denominador y periodo.
- **Estados:** `candidato`, `validado`, `confirmado`, `falso_positivo`, `aceptado`, `remediado`, `retest`.
- **Evidencia:** trazabilidad entre hallazgo, activo, control, corte, retest y decisión de cierre.

## Límites y salvaguardas

No cierra hallazgos automáticamente ni acepta riesgo por sí solo: el cierre o la excepción requieren responsable y, para hallazgos materiales, verificador independiente. Deduplica sin perder trazabilidad. Separa los resultados de práctica de los de activos reales.

## Criterios de aceptación

- [x] Ingesta idempotente y deduplicación con historial de origen. (Deduplicación por huella sobre la exportación; persistencia real pendiente.)
- [x] Transiciones de estado probadas; cierre sin retest rechazado. (Comprobado en `vuln.seguimiento` sobre fixtures.)
- [x] Excepción exige responsable y vencimiento.
- [x] Métricas con numerador, denominador, periodo y unidades pendientes.

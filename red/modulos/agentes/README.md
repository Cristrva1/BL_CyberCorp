# Módulo `agentes`

**Fase:** 4 · **Estado:** `base` (catálogo y contrato; práctica en loopback) · [Volver al catálogo](../../../docs/red/MODULOS.md)

## Propósito

Coordinar el equipo multiagente de ataque: grafo de tareas, asignación de especialistas con presupuesto, ejecución mediada por el broker de capacidades, revisión independiente, guardián con veto y evaluación contra verdad sintética. El diseño completo está en [AGENTES.md](../../../docs/red/AGENTES.md).

## Activos y superficies

Transversal a todos los módulos y activos autorizados; los agentes no acceden a la red ni a herramientas fuera del catálogo.

## Capacidades base

| ID | Naturaleza | Riesgo | Modos | Aprobación | Qué comprueba |
|---|---|---|---|---|---|
| `agentes.orquestar` | lectura | medio | todos | no | Grafo de tareas, asignación de especialistas y presupuesto |
| `agentes.especialista` | lectura | medio | todos | no | Ejecución acotada de una unidad con permisos y salida estructurada |
| `agentes.revisar` | lectura | bajo | todos | no | Contraste independiente de hallazgos y emisión de dictamen |
| `agentes.guardian` | lectura | medio | todos | no | Vigilancia de alcance, presupuesto, reglas de parada y veto humano |
| `agentes.evaluar` | lectura | bajo | todos | no | Precisión, cobertura y abstención contra verdad sintética |

## Práctica disponible en Fase 4

`red/modulos/agentes/adaptadores/` implementa las cinco capacidades sobre la exportación sintética `agentes` del objetivo `expediente` (`/lab/exportaciones/agentes` vulnerable y `/lab/exportaciones/agentes/sana` control). Solo opera activos de `laboratorio` en loopback y rutas de `ubicacion.rutas`; si la fuente falta o es inválida devuelve `sin_datos`.

| Capacidad | Comprueba en la exportación | Resultado en práctica |
|---|---|---|
| `agentes.orquestar` | Unidades o capacidades fuera de alcance/no autorizadas y presupuesto asignado | `hallazgo` `AI-01` en vulnerable; `ok` en sano |
| `agentes.especialista` | Capacidades fuera de sus permisos, elevación solicitada y salida no estructurada | `hallazgo` `AI-01` en vulnerable; `ok` en sano |
| `agentes.revisar` | Revisor igual al autor, falta de independencia o desacuerdo sin escalar | `hallazgo` `AI-01` en vulnerable; `ok` en sano |
| `agentes.guardian` | Violaciones de reglas, presupuesto, aprobación propia, parada y canal de veto | `hallazgo` `AI-01` en vulnerable; `sin_hallazgo` en sano |
| `agentes.evaluar` | Precisión, cobertura, tasa de falsos positivos y abstención frente a la verdad declarada | `hallazgo` `AI-01` en vulnerable; `ok` en sano |

No hay agentes LLM conectados: el orquestador determinista por reglas vive en `red/orquestador.py` (despacha cada tarea por el `Motor`, aplica la matriz de permisos y guarda el tablero redactado) y los adaptadores de este módulo son deterministas y evalúan el estado declarado en la exportación. Pruebas en `tests/test_red_fase4.py` y `tests/test_red_fase6.py`.

## Contrato a completar en Fase 4

- **Entradas:** acta/alcance, unidades aprobadas, hipótesis, estado del tablero y presupuestos del turno.
- **Salidas:** `Solicitud`, `Resultado`, `Dictamen` y estado del tablero; bitácora por agente y correlación.
- **Roles:** coordinador, estratega, especialistas por superficie, validador, escribano, revisor independiente, guardián/White y redactor.
- **Adaptador de modelo:** opcional, proveedor/modelo/endpoint por configuración externa; salida JSON validada; modo determinista por reglas como base.

## Límites y salvaguardas

Permisos fijados fuera del prompt y aplicados por el broker; ningún agente amplía alcance ni modo, ejecuta comandos directos ni aprueba su propio hallazgo. Contenido del objetivo tratado como dato no confiable; pruebas de inyección de prompt obligatorias. Desacuerdo o baja confianza va a revisión humana.

## Criterios de aceptación

- [x] Matriz de permisos aplicada y probada con intentos de elevación. (En el adaptador `agentes.especialista` y en `red/orquestador.py` antes de despachar cada tarea; sin LLM.)
- [x] Toda acción de agente pasa por guardián, broker y bitácora. (El orquestador solo despacha mediante `Motor.ejecutar()`; las adaptaciones de práctica evalúan exportaciones sintéticas.)
- [x] Evaluación en laboratorio con verdad de referencia y métricas registradas. (Sobre la exportación sintética de práctica.)
- [x] Reproducibilidad con misma configuración y pruebas de contenido malicioso. (Orquestador determinista sin LLM: mismo plan e instante producen el mismo tablero; el texto del objetivo se trata como dato y no altera el DAG. El adaptador de modelo opcional queda pendiente.)

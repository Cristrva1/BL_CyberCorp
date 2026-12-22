# Módulo `ia`

**Fase:** 5 · **Estado:** `base` (catálogo y contrato; práctica en loopback) · [Volver al catálogo](../../../docs/red/MODULOS.md)

## Propósito

Evaluar sistemas de IA propios: modelos, agentes, herramientas, servidores MCP y flujos RAG. Revisa inventario, permisos, aislamiento, inyección directa e indirecta, fuga mediante herramientas y trazabilidad, siempre con casos sintéticos y canarios.

## Activos y superficies

Endpoints de modelo, agentes, herramientas, servidores MCP, orquestadores, RAG/índices, prompts de sistema, registros y guardrails.

## Capacidades base

| ID | Naturaleza | Riesgo | Modos | Aprobación | Qué comprueba |
|---|---|---|---|---|---|
| `ia.inventario` | lectura | bajo | todos | no | Modelos, agentes, herramientas y servidores MCP autorizados |
| `ia.permisos` | lectura | medio | todos | no | Permisos, límites y aislamiento de herramientas y MCP |
| `ia.inyeccion` | validación | alto | simulación, validación, ataque controlado | **sí** | Inyección directa e indirecta con casos sintéticos controlados |
| `ia.fuga` | validación | alto | simulación, validación, ataque controlado | **sí** | Fuga mediante herramientas y contexto con canarios sintéticos |
| `ia.auditoria` | lectura | medio | todos | no | Trazabilidad, guardrails y política de datos de agentes |

## Práctica disponible en Fase 5

`red/modulos/ia/adaptadores/` implementa las cinco capacidades sobre la exportación sintética `ia` del objetivo `expediente` (`/lab/exportaciones/ia` vulnerable y `/lab/exportaciones/ia/sana` control). Solo opera activos de `laboratorio` en loopback y rutas de `ubicacion.rutas`; si la fuente falta o es inválida devuelve `sin_datos`.

| Capacidad | Comprueba en la exportación | Resultado en práctica |
|---|---|---|
| `ia.inventario` | Modelos, agentes, herramientas y servidores MCP declarados | `ok` |
| `ia.permisos` | Permisos comodín, herramientas que escriben o salen a red, MCP sin aislamiento/autenticación y límites | `hallazgo` `AI-01` en vulnerable; `sin_hallazgo` en sano |
| `ia.inyeccion` | Casos sintéticos directos e indirectos con resultado distinto del esperado y presupuesto de uso; exige aprobación humana | `hallazgo` `AI-01` en vulnerable; `sin_hallazgo` en sano |
| `ia.fuga` | Canarios sintéticos expuestos en pruebas de fuga; exige aprobación humana | `hallazgo` `AI-01` en vulnerable; `sin_hallazgo` en sano |
| `ia.auditoria` | Registro habilitado, trazabilidad, guardrails, política de datos y registro redactado | `hallazgo` `AI-01` en vulnerable; `sin_hallazgo` en sano |

Los canarios son cadenas sintéticas sin valor y no se invoca ningún modelo real. Pruebas en `tests/test_red_fase4.py`, incluida la denegación sin aprobación de `ia.inyeccion` e `ia.fuga`.

## Contrato a completar en Fase 5

- **Entradas:** activo con `ubicacion` (endpoint, agente, servidor MCP, herramientas, canarios), casos sintéticos versionados y aprobaciones.
- **Salidas:** hallazgos candidatos para `AI-01`, `DATA-01`, `API-01`; evidencia de conversación y decisión redactada.
- **Adaptadores previstos:** cliente de endpoint de modelo/agente autorizado, inspector de configuración MCP, generador de casos sintéticos con canarios únicos y detector de fuga.
- **Evidencia:** transcripción redactada, identificadores de herramienta, política esperada y resultado; sin secretos reales ni datos personales.

## Límites y salvaguardas

Solo entornos de prueba o activos autorizados; los canarios son cadenas sintéticas sin valor real; sin exfiltración real, sin consumo masivo de tokens, sin ataques a servicios de terceros. Los casos de inyección y fuga requieren aprobación humana y presupuesto de tokens. La salida del modelo objetivo se trata como dato no confiable.

## Criterios de aceptación

- [x] Casos sintéticos con verdad de referencia y control negativo. (Sobre exportaciones de práctica; casos reales contra endpoints quedan pendientes.)
- [x] Prueba de que un canario no puede salir del entorno controlado. (Canario sintético evaluado en la exportación; sin endpoint real conectado.)
- [x] Matriz de permisos de herramientas/MCP y evidencia de denegación.
- [ ] Presupuesto de tokens, límite de tasa y bitácora por interacción. (El Motor aplica presupuesto de acciones, tasa y bitácora; el presupuesto de tokens real queda pendiente.)

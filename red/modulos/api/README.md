# Módulo `api`

**Fase:** 2 · **Estado:** `base` (catálogo y contrato; práctica en loopback) · [Volver al catálogo](../../../docs/red/MODULOS.md)

## Propósito

Evaluar APIs REST, GraphQL, gRPC y WebSocket: contrato, autenticación, autorización por objeto y función, validación de esquema, límites e integraciones, con identidades y objetos de prueba.

## Activos y superficies

APIs propias, SaaS, servicios internos autorizados, webhooks, integraciones y contratos declarados (OpenAPI, GraphQL, gRPC).

## Capacidades base

| ID | Naturaleza | Riesgo | Modos | Aprobación | Qué comprueba |
|---|---|---|---|---|---|
| `api.contrato` | lectura | bajo | todos | no | Lee y contrasta OpenAPI, GraphQL o gRPC declarados por el propietario |
| `api.configuracion` | lectura | bajo | todos | no | Autenticación, rate limit, CORS y errores de la API |
| `api.autorizacion` | validación | alto | simulación, validación, ataque controlado | **sí** | BOLA, BFLA e IDOR con cuentas y objetos de prueba |
| `api.entrada` | validación | medio | simulación, validación, ataque controlado | no | Validación de esquema, mass assignment y límites de petición |
| `api.integraciones` | validación | medio | simulación, validación, ataque controlado | no | Idempotencia, reintentos y estados inciertos en integraciones |

## Práctica disponible en Fase 2

`red/modulos/api/adaptadores/` implementa las cinco capacidades contra la API sintética en loopback. Todas exigen activo de `laboratorio`, host de loopback, esquema `http` y ruta en `ubicacion.rutas`.

| Capacidad | Adaptador | Unidad | Entrada y comportamiento |
|---|---|---|---|
| `api.contrato` | `contrato.py` | `API-03` | `ruta` (por defecto `/api/contrato`); lee OpenAPI y genera hallazgo si no declara `securitySchemes` ni requisito de seguridad global |
| `api.configuracion` | `configuracion.py` | `API-02` | `ruta` (por defecto `/api/configuracion`); comprueba CORS abierto, CORS con credenciales, `X-Powered-By` y ausencia de `Cache-Control: no-store` |
| `api.autorizacion` | `autorizacion.py` | `API-01` | `identidad` sintética (por defecto `alfa`), `ruta_propia` (por defecto `/api/notas/alfa`) y `ruta` ajena (por defecto `/api/notas/beta`) en la cabecera `ubicacion.cabecera_identidad`; valida primero el control positivo y luego el acceso cruzado; exige aprobación humana |
| `api.entrada` | `entrada.py` | `API-04` | `ruta` (por defecto `/api/entrada`) e `identidad` sintética; envía `rol=admin` y genera hallazgo si la API aplica ese rol |
| `api.integraciones` | `integraciones.py` | `INT-01` | `ruta` (por defecto `/api/integraciones/pedidos`) y `idempotencia` sintética (por defecto `lab-idem-1`); repite la entrega con la misma clave y genera hallazgo si crea otro recurso; la repetición consume otro cupo de tasa |

Estados: `hallazgo` cuando se reproduce la debilidad, `sin_hallazgo` en los controles sanos (`/api/contrato/sano`, `/api/configuracion/sana`, `/api/sanas/notas/<id>`, `/api/entrada/sana`, `/api/integraciones/pedidos/sano`), `sin_datos` si el objetivo no responde o devuelve una respuesta inesperada. Los casos están versionados en `verdad.json` y las pruebas en `tests/test_red_fase2.py`.

## Contrato a completar en Fase 2

- **Entradas:** activo con `ubicacion` (base URL, esquema/contrato, rutas, tenant), cuentas de prueba referenciadas, límites del turno.
- **Salidas:** hallazgos candidatos para `API-01` a `API-04` e `INT-01`; evidencia con pares petición/respuesta redactados.
- **Adaptadores previstos:** lector OpenAPI/GraphQL/gRPC, cliente HTTP con rate limit, generador de casos de autorización con objetos de prueba, simulador de entrega incierta.
- **Evidencia:** correlación, códigos de estado, decisión observada y diferencias entre identidades; sin tokens ni payloads sensibles.

## Límites y salvaguardas

Solo objetos y tenants de prueba; sin enumeración masiva de identificadores fuera de tasa; sin escritura destructiva; las pruebas de autorización requieren aprobación. Las integraciones se prueban con endpoints de sandbox o dobles locales. `api.integraciones` crea pedidos sintéticos que deben revertirse con `ataque.limpieza`.

## Criterios de aceptación

- [x] Contrato validado y rutas fuera de allowlist denegadas.
- [ ] Casos positivos, negativos y de fuente ausente (contrato ausente, API caída, credencial ausente). (Cubiertos positivos, negativos y fuente ausente por API caída; faltan contrato ausente y credencial ausente reales.)
- [x] Prueba de que no se usan objetos reales ni credenciales fuera de las referencias de prueba. (Los adaptadores de práctica solo usan identidades y datos sintéticos.)
- [x] Evidencia normalizada y verificable.

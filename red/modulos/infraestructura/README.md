# Módulo `infraestructura`

**Fase:** 2 · **Estado:** `base` (catálogo y contrato; práctica en loopback) · [Volver al catálogo](../../../docs/red/MODULOS.md)

## Propósito

Revisar la superficie de red e infraestructura propia: inventario de IP/hosts, servicios expuestos dentro del alcance, DNS y correo, configuración de red y controles de acceso, con tasa limitada y sin intrusión.

## Activos y superficies

IP, hosts, rangos/CIDR, DNS, TLS, correo, servicios de red, segmentación y configuraciones exportadas por el propietario.

## Capacidades base

| ID | Naturaleza | Riesgo | Modos | Aprobación | Qué comprueba |
|---|---|---|---|---|---|
| `infra.inventario` | lectura | bajo | todos | no | Hosts, IP y rangos declarados dentro del alcance |
| `infra.servicios` | lectura | medio | todos | no | Puertos y servicios autorizados con tasa limitada |
| `infra.dns` | lectura | bajo | todos | no | Registros DNS, delegación y correo (SPF, DKIM y DMARC) |
| `infra.configuracion` | lectura | medio | todos | no | Configuración de red, exposición y segmentación en exportaciones |
| `infra.acceso` | validación | alto | simulación, validación, ataque controlado | **sí** | Controles de acceso y aislamiento con pruebas puntuales |

## Práctica disponible en Fase 2

`red/modulos/infraestructura/adaptadores/` implementa las cinco capacidades sobre la exportación sintética `infra` del objetivo `expediente` (`/lab/exportaciones/infra` vulnerable y `/lab/exportaciones/infra/sana` control). Solo opera activos de `laboratorio` en loopback y rutas de `ubicacion.rutas`; si la fuente falta o es inválida devuelve `sin_datos`.

| Capacidad | Comprueba en la exportación | Hallazgo |
|---|---|---|
| `infra.inventario` | Hosts y rangos declarados; devuelve inventario normalizado | sin hallazgo |
| `infra.servicios` | Servicios expuestos fuera de loopback o no cifrados | `INF-01` |
| `infra.dns` | SPF, DKIM y DMARC ausentes o débiles | `INF-02` |
| `infra.configuracion` | Firewall por defecto permisivo, sin segmentación o reglas abiertas | `INF-03` |
| `infra.acceso` | Aislamiento ausente o pruebas de acceso permitidas; exige aprobación humana | `INF-04` |

Pruebas en `tests/test_red_fase4.py` (positivo, control sano, aprobación, fuente ausente, allowlist y redacción).

## Contrato a completar en Fase 2

- **Entradas:** activo con `ubicacion` (hosts/CIDR, puertos, dominios, exportaciones de configuración), límites de tasa y ventana.
- **Salidas:** inventario de servicios, exposición, configuraciones y hallazgos candidatos para `WEB-01`, `CLD-01`, `OBS-01`.
- **Adaptadores previstos:** lector DNS/registros, TLS, enumeración de puertos solo sobre allowlist con límite estricto, exportación de configuración de firewall/red (sin iniciar sesión en dispositivos).
- **Evidencia:** tabla de host/puerto/servicio por alias, registros DNS y fragmentos de configuración redactados.

## Límites y salvaguardas

Sin escaneos de rangos no declarados, sin fuerza bruta, sin explotación de servicios, sin cambios de configuración ni de red. La enumeración de servicios usa solo hosts y puertos autorizados, concurrencia y tasa bajas; los puertos cerrados no se reinterpretan como vulnerabilidad.

## Criterios de aceptación

- [ ] Guardián de host y puerto en el adaptador (no solo en configuración).
- [ ] Pruebas con servidor local de puertos y respuestas fijas. (La práctica actual lee exportaciones del objetivo `expediente`; la enumeración real de puertos queda pendiente.)
- [x] Exportaciones de configuración tratadas como datos no confiables.
- [x] Evidencia redactada y límites de tasa verificados. (Controles del Motor y redacción comprobados en `tests/test_red_fase4.py`.)

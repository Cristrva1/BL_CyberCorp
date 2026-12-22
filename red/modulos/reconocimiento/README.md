# Módulo `reconocimiento`

**Fase:** 2 · **Estado:** `base` (catálogo y contrato; práctica en loopback) · [Volver al catálogo](../../../docs/red/MODULOS.md)

## Propósito

Construir el inventario y la superficie observable del activo autorizado antes de cualquier validación. Prioriza fuentes pasivas y declaradas por el propietario; las activas respetan allowlist, tasa y ventana.

## Activos y superficies

Web, API, SaaS, dominios, DNS, TLS, IP/hosts, rangos y activos cloud declarados en el alcance.

## Capacidades base

| ID | Naturaleza | Riesgo | Modos | Aprobación | Qué comprueba |
|---|---|---|---|---|---|
| `recon.inventario` | lectura | bajo | todos | no | Importa y normaliza el inventario autorizado de activos |
| `recon.superficie` | lectura | medio | todos | no | Dominios, subdominios, certificados y rangos declarados en alcance |
| `recon.huella` | lectura | bajo | todos | no | Huella pasiva de tecnologías, servicios y versiones |
| `recon.tls` | lectura | bajo | todos | no | Certificados, protocolos y configuración TLS de un host autorizado |
| `recon.osint` | lectura | medio | todos | no | Fuentes públicas limitadas al activo autorizado |

## Práctica disponible en Fase 2

`red/modulos/reconocimiento/adaptadores/` implementa los adaptadores de práctica contra la configuración del activo y el objetivo sintético en loopback:

- **`recon.inventario`** (`inventario.py`): normaliza el activo autorizado desde la configuración (tipo, entorno, propietario, hosts, puertos, esquemas, rutas, acciones y número de exclusiones) sin salir a la red. Devuelve `ok`.
- **`recon.superficie`** (`superficie.py`): declara hosts, puertos, esquemas y rutas permitidas. Devuelve `sin_datos` si la superficie declarada está incompleta.
- **`recon.huella`** (`huella.py`): consulta una `ruta` de `ubicacion.rutas` (por defecto `/portal`) y busca `X-Powered-By`; un valor expuesto genera hallazgo `RECON-01`, el control sin cabecera `sin_hallazgo` y un fallo de conexión `sin_datos`. Exige activo de `laboratorio`, loopback y esquema `http`.
- **`recon.tls` y `recon.osint`** (`no_aplicable.py`): devuelven `no_aplicable` con motivo (`herramienta_no_habilitada`, `sin_fuentes_externas`) porque la práctica no usa TLS real ni fuentes externas.

Los casos positivos, negativos y `no_aplicable` están en `verdad.json`; las pruebas de inventario, superficie, fuente ausente y allowlist están en `tests/test_red_fase2.py`.

## Contrato a completar en Fase 2

- **Entradas:** activo con `ubicacion` (hosts, dominios, rangos, fuentes declaradas), límites del turno y ventana.
- **Salidas:** `Resultado` con inventario normalizado, `evidencia` referenciada y estados `sin_datos`/`no_aplicable` explícitos.
- **Adaptadores previstos:** DNS/CT, TLS (lectura de certificado), inventario de proveedor, exportaciones propias, fuentes públicas acotadas.
- **Evidencia:** alias de activo, huellas de certificados y metadatos mínimos; sin direcciones internas en informes compartidos.

## Límites y salvaguardas

Solo activos allowlist; sin fuerza bruta de subdominios ni rangos fuera del inventario; sin consultas a terceros no declarados; toda petición de red exige configuración y activo con `red_externa` permitida. Los resultados de terceros no se interpretan como hallazgo propio. En la práctica actual solo se contacta el objetivo sintético en loopback y las rutas deben estar en la allowlist.

## Criterios de aceptación

- [x] Cada capacidad tiene adaptador o `no_aplicable` con motivo (en la práctica en loopback).
- [ ] Dobles locales para DNS/TLS/inventario; pruebas positivas, negativas y de fuente ausente. (Cubierto inventario, superficie y huella; DNS y TLS reales están pendientes.)
- [x] Prueba de que un host fuera de `ubicacion` se deniega en el guardián y en el adaptador (el adaptador exige loopback y `ubicacion.rutas`).
- [x] Evidencia redactada y verificable.

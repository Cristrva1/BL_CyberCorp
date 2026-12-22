# Módulo `datos`

**Fase:** 2–3 · **Estado:** `base` (catálogo y contrato; práctica en loopback) · [Volver al catálogo](../../../docs/red/MODULOS.md)

## Propósito

Revisar el ciclo de vida y la protección de los datos: mapa y clasificación, accesos y exposición, cifrado, respaldo y restauración aislada, retención, borrado y minimización. La validación de exposición y la restauración se incorporan en Fase 3.

## Activos y superficies

Bases de datos, almacenamiento, backups, exportaciones, logs, catálogos de datos y flujos entre servicios.

## Capacidades base

| ID | Naturaleza | Riesgo | Modos | Aprobación | Qué comprueba |
|---|---|---|---|---|---|
| `datos.mapa` | lectura | bajo | todos | no | Mapa de datos, clasificación y flujos autorizados |
| `datos.exposicion` | validación | alto | simulación, validación, ataque controlado | **sí** | Accesos, consultas y exposición de datos con objetos de prueba |
| `datos.cifrado` | lectura | medio | todos | no | Cifrado en reposo y tránsito desde configuración autorizada |
| `datos.respaldo` | validación | medio | simulación, validación, ataque controlado | **sí** | Respaldos, retención y restauración en entorno aislado |
| `datos.ciclo` | lectura | medio | todos | no | Retención, borrado, minimización y redacción de registros |

## Práctica disponible en Fases 2-3

`red/modulos/datos/adaptadores/` implementa las cinco capacidades sobre la exportación sintética `datos` del objetivo `expediente` (`/lab/exportaciones/datos` vulnerable y `/lab/exportaciones/datos/sana` control). Solo opera activos de `laboratorio` en loopback y rutas de `ubicacion.rutas`; si la fuente falta o es inválida devuelve `sin_datos`. El control de `datos.mapa` devuelve `ok` cuando no hay problemas.

| Capacidad | Comprueba en la exportación | Hallazgo |
|---|---|---|
| `datos.mapa` | Flujos con clasificación desconocida o sin propietario | `DATA-01` |
| `datos.exposicion` | Objetos de prueba públicos o sin cifrar, acceso cruzado y consultas sin límite; exige aprobación humana | `DATA-01` |
| `datos.cifrado` | Cifrado en reposo, en tránsito y gestión de claves | `DATA-01` |
| `datos.respaldo` | Respaldo verificado, restauración aislada, integridad, antigüedad y filas de prueba; exige aprobación humana | `REC-01` |
| `datos.ciclo` | Retención definida, borrado verificado, minimización y redacción de logs | `DATA-01` |

La restauración se valida sobre la postura declarada en la exportación; no se montan respaldos reales. Pruebas en `tests/test_red_fase4.py`.

## Contrato a completar en Fase 2/3

- **Entradas:** activo con `ubicacion` (almacén, esquema, clasificación, respaldo, exportaciones), objetos de prueba y aprobaciones.
- **Salidas:** hallazgos candidatos para `DATA-01`, `REC-01`, `REC-02`; evidencia minimizada.
- **Adaptadores previstos:** lectores de exportaciones de configuración/catálogo, consultas de metadatos (no de datos de negocio), verificación de restauración en contenedor aislado como el patrón de `laboratorio/`.
- **Evidencia:** conteos, huellas, esquemas y decisiones de acceso; sin filas reales ni datos personales.

## Límites y salvaguardas

Sin extraer ni copiar datos reales; las pruebas de exposición usan objetos y tenants de prueba; la restauración ocurre en entorno aislado con usuarios de práctica y se verifica integridad. Los respaldos de producción no se montan ni modifican fuera de la ventana aprobada.

## Criterios de aceptación

- [x] Pruebas de exposición y restauración solo con aprobación y objetos sintéticos.
- [x] Evidencia minimizada; prueba de que no aparecen filas reales.
- [x] Medición de restauración con integridad y comparación de filas de prueba. (Sobre la postura declarada en la exportación; restauración real en contenedor aislado pendiente.)
- [ ] Casos de fuente ausente, respaldo no verificable y retención desconocida. (Cubierta la fuente ausente; faltan los otros dos casos en la práctica.)

# Módulo `informes`

**Fase:** 1–3 · **Estado:** `base` (catálogo y contrato; práctica en loopback) · [Volver al catálogo](../../../docs/red/MODULOS.md)

## Propósito

Registrar, redactar y entregar evidencia y resultados: evidencia encadenada por huella, informe HTML/JSON verificable, versiones mínimas por rol y comparación de retest.

## Activos y superficies

Resultados de todos los módulos, bitácora de auditoría, hallazgos, evidencia referenciada y manifiestos de ejecución.

## Capacidades base

| ID | Naturaleza | Riesgo | Modos | Aprobación | Qué comprueba |
|---|---|---|---|---|---|
| `informes.evidencia` | lectura | bajo | todos | no | Evidencia redactada con huella y cadena de custodia |
| `informes.html` | lectura | bajo | todos | no | Informe HTML y JSON verificable con sello de integridad |
| `informes.entrega` | lectura | bajo | todos | no | Empaquetado mínimo según rol y política de datos |
| `informes.retest` | lectura | bajo | todos | no | Comparación de hallazgo, remediación y resultado de repetición |

## Práctica disponible en Fases 1-3

`red/evidencia.py` (`AlmacenEvidencia`) y `red/informes.py` implementan la base verificable:

- Artefactos redactados `ev-<16 hex>.json` con referencia `{id, sha256}` y manifiesto por correlación en `<datos>/evidencia/manifiestos/`.
- Informe JSON canónico con huella SHA-256 del cuerpo y HTML autocontenido con el JSON embebido y escapado.
- `guardar_informe()` no sobrescribe; `cargar_informe()` y `verificar_archivo_informe()` aceptan JSON o HTML y detectan cualquier alteración.
- `python -m red verificar --config ... [--informe ...]` comprueba bitácora encadenada, manifiestos e informe.
- `tests/test_red_fase3.py` verifica el informe JSON y HTML generado por `ejecutar` para una validación controlada (`ataque.validar`), además de la evidencia redactada y la bitácora.

## Contrato a completar en Fase 1/3

- **Entradas:** evidencia referenciada, hallazgos, bitácora, manifiesto de ejecución, versión de reglas y configuración.
- **Salidas:** JSON canónico con huella SHA-256, HTML autocontenido, resumen ejecutivo/técnico y anexo de evidencia; paquete mínimo por rol.
- **Verificación:** comando local que recalcula y contrasta la huella; conserva copia independiente de la huella aceptada.
- **Evidencia:** sin secretos, sin datos personales, sin salidas crudas; enlaces por identificador y hash.

## Límites y salvaguardas

La huella acredita coherencia, no procedencia por sí sola. El contenido crudo permanece en el repositorio privado autorizado. Las versiones para dirección y para técnicos se generan desde el mismo conjunto de hallazgos, con distinto nivel de detalle. No se elimina incertidumbre ni evidencia faltante del informe.

## Criterios de aceptación

- [x] Informe verificable y prueba de detección de alteración.
- [x] Redacción comprobada con secretos ficticios en la entrada.
- [ ] Separación de versión ejecutiva, técnica y anexo de evidencia. (Fase 1 genera un informe base autocontenido; falta separar versiones por rol.)
- [ ] Retest comparado contra el hallazgo original y la remediación declarada.

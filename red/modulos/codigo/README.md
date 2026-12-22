# Módulo `codigo`

**Fase:** 2 · **Estado:** `base` (catálogo y contrato; práctica en loopback) · [Volver al catálogo](../../../docs/red/MODULOS.md)

## Propósito

Revisar el código propio y la cadena de suministro: análisis estático, secretos, dependencias y SBOM, infraestructura como código, contenedores, CI/CD y procedencia de artefactos.

## Activos y superficies

Repositorios, ramas y commits autorizados, lockfiles, imágenes de contenedor, pipelines CI/CD, IaC, artefactos y registros de despliegue.

## Capacidades base

| ID | Naturaleza | Riesgo | Modos | Aprobación | Qué comprueba |
|---|---|---|---|---|---|
| `codigo.estatico` | lectura | bajo | todos | no | Análisis estático (SAST) sobre el código propio autorizado |
| `codigo.secretos` | lectura | medio | todos | no | Secretos en código e historial con referencias redactadas |
| `codigo.dependencias` | lectura | bajo | todos | no | SBOM y avisos contrastados con el artefacto exacto |
| `codigo.iac` | lectura | medio | todos | no | Infraestructura como código, contenedores y configuración CI |
| `codigo.cadena` | lectura | medio | todos | no | Procedencia, firmas, protección de rama y despliegue |

## Práctica disponible en Fase 2

`red/modulos/codigo/adaptadores/` implementa las cinco capacidades sobre la exportación sintética `codigo` del objetivo `expediente` (`/lab/exportaciones/codigo` vulnerable y `/lab/exportaciones/codigo/sana` control). Solo opera activos de `laboratorio` en loopback y rutas de `ubicacion.rutas`; si la fuente falta o es inválida devuelve `sin_datos`.

| Capacidad | Comprueba en la exportación | Hallazgo |
|---|---|---|
| `codigo.estatico` | Patrones inseguros en Python (eval, concatenación SQL, os.system) | `CI-01` |
| `codigo.secretos` | Asignaciones de credenciales; la evidencia guarda ruta, línea, tipo y huella SHA-256, nunca el valor | `CI-01` |
| `codigo.dependencias` | Dependencias del lockfile frente a avisos por paquete y versión | `DEP-01` |
| `codigo.iac` | IaC pública o sin cifrado, contenedor root, acciones sin fijar y permisos CI amplios | `CI-01` |
| `codigo.cadena` | Firma de commits, protección de rama, revisiones, digest, aprobación y despliegue directo | `CI-01` |

El artefacto exacto (repositorio, commit y digest) se incluye en la evidencia. Pruebas en `tests/test_red_fase4.py`, incluida la comprobación de que el secreto ficticio no aparece en la evidencia.

## Contrato a completar en Fase 2

- **Entradas:** activo con `ubicacion` (url/ruta del repositorio, rama o commit, rutas, lockfile, imagen/digest, pipeline) y credenciales de solo lectura referenciadas.
- **Salidas:** hallazgos candidatos para `DEP-01`, `CI-01`, `CLD-01` y evidencia con ruta, línea, versión y regla.
- **Adaptadores previstos:** Semgrep/CodeQL, Gitleaks, Syft/Cosign, OSV-Scanner, Trivy, Checkov y lectores de configuración de repositorio/CI; todos con versión fijada.
- **Evidencia:** ruta y línea o digest exacto, fragmento redactado, versión de regla y fecha; nunca secretos en claro ni código de cliente innecesario.

## Límites y salvaguardas

Trabaja sobre copias o lecturas autorizadas; sin ejecutar código del repositorio, sin instalar dependencias del objetivo y sin enviar código a servicios externos no aprobados. Los secretos encontrados se reportan como referencia redactada y hash, nunca con su valor. Herramientas y licencias se aprueban antes de su adopción.

## Criterios de aceptación

- [ ] Adaptadores con versión fijada y salida normalizada. (La práctica actual analiza una exportación sintética; herramientas reales con versión fijada quedan pendientes.)
- [x] Pruebas con repositorio fixture: secreto ficticio, dependencia vulnerable, IaC correcta e incorrecta.
- [x] Detección de artefacto exacto (commit/digest) en cada hallazgo.
- [x] Cero secretos en evidencia, logs o informes. (Verificado con el secreto ficticio en `tests/test_red_fase4.py`.)

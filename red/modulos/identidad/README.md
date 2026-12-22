# Módulo `identidad`

**Fase:** 2 · **Estado:** `base` (catálogo y contrato; práctica en loopback) · [Volver al catálogo](../../../docs/red/MODULOS.md)

## Propósito

Revisar identidad y control de acceso: usuarios, grupos, roles, cuentas de servicio, MFA, ciclo de altas y bajas, flujos OAuth/OIDC/SAML y rutas de privilegio, usando lecturas autorizadas e identidades de prueba.

## Activos y superficies

IdP, directorio, cuentas cloud y SaaS, aplicaciones con roles propios, sesiones, tokens, federación y cuentas de servicio.

## Capacidades base

| ID | Naturaleza | Riesgo | Modos | Aprobación | Qué comprueba |
|---|---|---|---|---|---|
| `identidad.inventario` | lectura | bajo | todos | no | Usuarios, grupos, roles y cuentas de servicio autorizados |
| `identidad.mfa` | lectura | bajo | todos | no | Cobertura MFA, métodos y políticas de sesión |
| `identidad.ciclo` | lectura | medio | todos | no | Altas, bajas, aprobaciones y cuentas privilegiadas |
| `identidad.flujos` | validación | alto | simulación, validación, ataque controlado | **sí** | Flujos OAuth, OIDC y SAML con identidades de prueba |
| `identidad.permisos` | lectura | medio | todos | no | Rutas de escalamiento y mínimo privilegio |

## Práctica disponible en Fase 2

`red/modulos/identidad/adaptadores/` implementa las cinco capacidades sobre la exportación sintética `identidad` del objetivo `expediente` (`/lab/exportaciones/identidad` vulnerable y `/lab/exportaciones/identidad/sana` control). Solo opera activos de `laboratorio` en loopback y rutas de `ubicacion.rutas`; si la fuente falta o es inválida devuelve `sin_datos`.

| Capacidad | Comprueba en la exportación | Hallazgo |
|---|---|---|
| `identidad.inventario` | Usuarios, grupos, roles y cuentas de servicio | sin hallazgo |
| `identidad.mfa` | Cobertura MFA y política de sesión | `IAM-01` |
| `identidad.ciclo` | Bajas pendientes, altas sin aprobación y privilegiadas sin revisión | `IAM-01` |
| `identidad.flujos` | OAuth/SAML sin PKCE, state, firma, audiencia o expiración; exige aprobación humana | `INT-01` |
| `identidad.permisos` | Rutas de escalamiento y permisos comodín | `IAM-01` |

Pruebas en `tests/test_red_fase4.py`, incluida la denegación de `identidad.flujos` sin aprobación y el registro por CLI.

## Contrato a completar en Fase 2

- **Entradas:** activo con `ubicacion` (issuer, tenant, protocolos, cuentas de prueba referenciadas) y exportaciones de identidad autorizadas.
- **Salidas:** matriz de permisos, hallazgos candidatos para `IAM-01`, `IAM-02`, `IAM-03`, `INT-01` y evidencia redactada.
- **Adaptadores previstos:** lector de exportaciones IdP/IAM, cliente de metadatos OIDC/SAML, analizador de matriz de roles y rutas de privilegio.
- **Evidencia:** alias de cuenta/rol, privilegio antes/después, decisión del flujo; nunca contraseñas, tokens ni secretos.

## Límites y salvaguardas

Sin atacar contraseñas ni MFA, sin tomar cuentas de terceros, sin modificar roles o usuarios, sin cambios de política. Las pruebas de flujos requieren identidades de prueba y aprobación; los tokens se tratan como secretos y se redactan siempre.

## Criterios de aceptación

- [x] Exportaciones normalizadas y contrastadas con la política declarada.
- [x] Pruebas con IdP simulado o dobles: MFA ausente, baja pendiente, flujo correcto e incorrecto.
- [x] Prueba de denegación sin aprobación para `identidad.flujos`.
- [x] Matriz de permisos y rutas de privilegio verificables.

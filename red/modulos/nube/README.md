# Módulo `nube`

**Fase:** 2 · **Estado:** `base` (catálogo y contrato; práctica en loopback) · [Volver al catálogo](../../../docs/red/MODULOS.md)

## Propósito

Revisar la postura de seguridad en nube y plataformas gestionadas (AWS, Azure, GCP, Cloudflare, Hostinger, Supabase u otras) mediante permisos de lectura: inventario, identidades, exposición, configuración y auditoría.

## Activos y superficies

Cuentas cloud, proyectos, tenants, identidades/roles, almacenamiento, redes, servicios gestionados, registros de auditoría y configuraciones como código.

## Capacidades base

| ID | Naturaleza | Riesgo | Modos | Aprobación | Qué comprueba |
|---|---|---|---|---|---|
| `nube.inventario` | lectura | bajo | todos | no | Inventario de cuentas, proyectos y recursos autorizados |
| `nube.iam` | lectura | medio | todos | no | Identidades, roles y permisos efectivos de la nube |
| `nube.exposicion` | lectura | medio | todos | no | Almacenamiento, redes y servicios expuestos sin aprobación |
| `nube.configuracion` | lectura | medio | todos | no | Configuración efectiva frente a línea base e IaC |
| `nube.auditoria` | lectura | bajo | todos | no | Registro de auditoría, retención y alertas |

## Práctica disponible en Fase 2

`red/modulos/nube/adaptadores/` implementa las cinco capacidades sobre la exportación sintética `nube` del objetivo `expediente` (`/lab/exportaciones/nube` vulnerable y `/lab/exportaciones/nube/sana` control). Solo opera activos de `laboratorio` en loopback y rutas de `ubicacion.rutas`; si la fuente falta o es inválida devuelve `sin_datos`.

| Capacidad | Comprueba en la exportación | Hallazgo |
|---|---|---|
| `nube.inventario` | Cuentas, proveedor, región y recursos declarados | sin hallazgo |
| `nube.iam` | Roles con permisos comodín o no confiables | `IAM-01` |
| `nube.exposicion` | Recursos públicos o sin cifrado en reposo | `CLD-01` |
| `nube.configuracion` | MFA obligatorio, cifrado en reposo y registro de flujo | `CLD-01` |
| `nube.auditoria` | Registro de auditoría, retención y alertas | `OBS-01` |

Pruebas en `tests/test_red_fase4.py`. Los adaptadores reales multi-proveedor con permisos de solo lectura quedan para Fase 5.

## Contrato a completar en Fase 2

- **Entradas:** activo con `ubicacion` (proveedor, cuenta/proyecto, regiones, nombre de variable del perfil de lectura) y límites del turno.
- **Salidas:** hallazgos candidatos para `CLD-01`, `IAM-01`, `DATA-01`, `OBS-01`, `DEP-01`; inventario y evidencia redactada.
- **Adaptadores previstos:** exportaciones nativas, CLI/API de solo lectura con identidad de auditoría, Prowler/ScoutSuite como adaptadores opcionales con permisos de lectura, lectura de IaC.
- **Evidencia:** alias de cuenta/recurso, configuración que demuestra la condición; nunca credenciales, secretos ni datos de clientes.

## Límites y salvaguardas

Solo lectura por defecto; prohibido crear, modificar o borrar recursos, roles, claves o políticas. Sin uso de cuentas de administrador del servidor; sin despertar proyectos inactivos; ante rechazo de autenticación se renueva por el gestor del proveedor y se registra `sin_datos`.

## Criterios de aceptación

- [ ] Adaptador con identidad de solo lectura y lista de acciones permitidas. (La práctica actual lee exportaciones sintéticas; los proveedores reales quedan pendientes.)
- [x] Dobles de proveedor para inventario, IAM, exposición, configuración y auditoría. (Exportaciones sintéticas con variante vulnerable y control sano.)
- [ ] Pruebas de permiso denegado, cuota, ventana vacía y fuente inestable. (Cubierta la fuente ausente; permisos y cuotas reales pendientes.)
- [x] Sin secretos en evidencia; contraste con IaC cuando se aporte. (Sin credenciales en las exportaciones; el contraste real con IaC queda pendiente.)

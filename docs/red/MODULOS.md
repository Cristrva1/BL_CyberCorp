# Catálogo de módulos Red

Los módulos son **separados**: cada uno tiene su carpeta en `red/modulos/<nombre>/`, su README de contrato, su propia lista declarativa de capacidades y, cuando se implemente, sus adaptadores, playbooks y pruebas. Todos siguen en estado `base` (catálogo y contrato). La Fase 1 añadió adaptadores de práctica para `web.cabeceras` y `api.autorizacion`, y los objetivos sintéticos de `laboratorio`; las Fases 2 y 3 ampliaron la práctica en loopback con adaptadores para `reconocimiento`, `web`, `api`, `infraestructura`, `nube`, `identidad`, `codigo`, `datos`, `ataque`, `pentest` y `vulnerabilidades`; las Fases 4 y 5 añadieron los adaptadores de práctica de `agentes`, `ia` y `lab.deteccion` sobre exportaciones sintéticas, además de la cadena controlada `ataque.cadena`. El estado del módulo no cambia hasta completar todas sus capacidades en su fase con herramientas reales, no solo con exportaciones de práctica.

## Mapa de módulos

| Módulo | Qué cubre | Fase | Capacidades | Contrato |
|---|---|---|---|---|
| `reconocimiento` | Inventario, dominios, huella pasiva, TLS, OSINT acotado | 2 | 5 | [README](../../red/modulos/reconocimiento/README.md) |
| `web` | Cabeceras, cookies, CSP/CORS, sesión, autorización, entrada, lógica | 2 | 5 | [README](../../red/modulos/web/README.md) |
| `api` | OpenAPI/GraphQL/gRPC, autenticación, BOLA/BFLA/IDOR, esquema, integraciones | 2 | 5 | [README](../../red/modulos/api/README.md) |
| `infraestructura` | IP/hosts/rangos, puertos, DNS/correo, red, acceso | 2 | 5 | [README](../../red/modulos/infraestructura/README.md) |
| `nube` | Inventario, IAM, exposición, configuración y auditoría cloud | 2 | 5 | [README](../../red/modulos/nube/README.md) |
| `identidad` | Usuarios/roles, MFA, ciclo de cuentas, OAuth/OIDC/SAML, privilegios | 2 | 5 | [README](../../red/modulos/identidad/README.md) |
| `codigo` | SAST, secretos, SBOM/dependencias, IaC/CI, procedencia | 2 | 5 | [README](../../red/modulos/codigo/README.md) |
| `datos` | Mapa, exposición, cifrado, respaldo/restauración, ciclo de vida | 2–3 | 5 | [README](../../red/modulos/datos/README.md) |
| `ia` | Modelos, agentes, MCP, permisos, inyección, fuga con canarios, auditoría | 5 | 5 | [README](../../red/modulos/ia/README.md) |
| `ataque` | Validación de hallazgos, cadenas controladas, retest, limpieza | 3–5 | 4 | [README](../../red/modulos/ataque/README.md) |
| `pentest` | Ciclo del engagement: acta, plan, ejecución, parada, informe | 3 | 5 | [README](../../red/modulos/pentest/README.md) |
| `vulnerabilidades` | Ingesta, correlación, severidad, seguimiento, métricas | 3 | 5 | [README](../../red/modulos/vulnerabilidades/README.md) |
| `agentes` | Orquestación, especialistas, revisión independiente, guardián, evaluación | 4 | 5 | [README](../../red/modulos/agentes/README.md) |
| `laboratorio` | Objetivos sintéticos vulnerables, casos con verdad, detección, regresión | 1 | 4 | [README](../../red/modulos/laboratorio/README.md) |
| `informes` | Evidencia redactada, HTML/JSON verificable, entrega, retest | 1–3 | 4 | [README](../../red/modulos/informes/README.md) |

Total: **15 módulos y 72 capacidades declarativas**. El catálogo vivo se consulta con:

```powershell
python -B -m red modulos
python -B -m red capacidades
python -B -m red capacidades --modulo api
```

## Anatomía y contrato de un módulo

Cada módulo debe contener:

1. **README** con propósito, activos que cubre, tabla de capacidades, contrato de entrada/salida, adaptadores previstos, salvaguardas y criterios de aceptación.
2. **`__init__.py`** con `TITULO`, `FASE`, `ESTADO` y `CAPACIDADES` (tupla de `Capacidad`).
3. **Adaptadores** (al implementar): uno por tecnología o proveedor, con versión fijada, timeout, salida normalizada y sin acceso directo a secretos.
4. **Playbooks** (Fase 3+): pasos declarativos con precondiciones, aserciones, límites, condición de parada y limpieza.
5. **Pruebas**: fixtures locales, casos positivos, negativos, fuente ausente y control de no salir del alcance.

Contrato de toda capacidad:

- **Entrada:** `activo` (alias), `capacidad` (id del catálogo), parámetros validados por el adaptador, límites del turno y contexto de agente.
- **Salida:** `Resultado` con `estado` explícito (`ok`, `sin_hallazgo`, `hallazgo`, `sin_datos`, `no_aplicable`, `omitido`, `bloqueado`, `error`), `hallazgos` candidatos, evidencia referenciada y métricas.
- **Guardia:** toda ejecución pasa por `Alcance.autorizar()` y por el Motor (`red/nucleo/ejecutor.py`). El módulo no decide alcance ni modo.
- **Evidencia:** redactada, referenciada y con huella; nunca salida cruda con secretos.

## Cómo añadir un módulo nuevo

1. Definir el problema, las superficies y las unidades de cobertura que atiende.
2. Crear `red/modulos/<nombre>/README.md` con el contrato.
3. Crear `red/modulos/<nombre>/__init__.py` con `TITULO`, `FASE`, `ESTADO = "base"` y `CAPACIDADES` (IDs únicos `nombre.accion`).
4. Registrarlo en `red/modulos/__init__.py` y en este catálogo.
5. Añadir pruebas del catálogo y, al implementar, pruebas del adaptador y del guardián.
6. No implementar acciones de red, explotación ni acceso a activos reales antes de su fase y sin aprobación de arquitectura y seguridad.

## Convenciones de estado

| Estado | Significado |
|---|---|
| `base` | Catálogo y contrato documentados; puede incluir adaptadores de práctica de Fases 1-5 en loopback sin completar el módulo |
| `lectura` | Capacidades de lectura implementadas y probadas |
| `validacion` | Capacidades de validación implementadas con aprobación y pruebas |
| `explotacion` | Validación controlada y reversible implementada (solo modo `ataque_controlado`) |
| `operativo` | Módulo integrado en turnos programados con métricas y revisión humana |

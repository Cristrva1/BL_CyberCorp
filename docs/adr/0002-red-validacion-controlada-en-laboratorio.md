# 0002 · Validación controlada en laboratorio y reautorización del origen

- **Estado:** Aceptada (práctica en loopback, Fases 2-3 parciales; puntos sobre `ataque.cadena` actualizados por ADR 0004)
- **Fecha:** 2026-12-21
- **Ámbito:** `red/nucleo/contratos.py`, `red/nucleo/ejecutor.py`, `red/nucleo/registro.py`, `red/modulos/ataque/`, `red/modulos/laboratorio/`, `config/red.toml.example`, `tests/test_red_fase2.py`, `tests/test_red_fase3.py`

## Contexto

La Fase 1 dejó el Motor mediado y dos adaptadores de práctica. El siguiente paso acordado fue ampliar las herramientas de ataque en el laboratorio sintético en loopback: adaptadores de lectura/descubrimiento para `reconocimiento`, `web` y `api`, y validación controlada para `ataque.validar`, `ataque.retest`, `ataque.limpieza` y el marcador `ataque.cadena`.

`ataque.validar` y `ataque.retest` reejecutan la comprobación mínima de una capacidad de origen. Si invocaran el adaptador de origen directamente podrían saltarse la aprobación humana que el guardián exige para ese origen (por ejemplo `web.autorizacion` o `api.autorizacion`), o ejecutarlo con un modo distinto al permitido. Además, el `ContextoEjecucion` no exponía al adaptador las aprobaciones válidas del turno ni el instante de evaluación.

## Decisión

1. Ampliar `ContextoEjecucion` con `aprobaciones: frozenset[str]` y `ahora`, con valores por defecto vacíos para no romper adaptadores existentes. El Motor reúne todos los identificadores de capacidad con aprobación humana válida en el turno (acta correcta, aprobador distinto del agente, no vencida) y los inyecta en el contexto.
2. `ataque.validar` y `ataque.retest` no aceptan un adaptador arbitrario: resuelven el `origen` contra el catálogo y el registro, rechazan orígenes desconocidos o del propio módulo `ataque`, vuelven a llamar a `Alcance.autorizar()` para la capacidad de origen con las aprobaciones y el instante del contexto y, solo si lo autoriza, reejecutan el adaptador en un subcontexto con los mismos límites, tasa, parada y timeout del Motor.
3. `ataque.validar` exige `Modo.ATAQUE_CONTROLADO` además del guardián; un origen que requiere aprobación exige su propia aprobación aunque `ataque.validar` esté aprobado. `ataque.retest` acepta los modos de validación y ataque controlado y exige aprobación humana por catálogo. `ataque.limpieza` no exige aprobación y solo consulta o revierte los endpoints sintéticos de estado/limpieza declarados en la allowlist del activo.
4. `ataque.cadena` devuelve `no_aplicable` con motivo y no ejecuta pasos; las cadenas multi-paso quedan reservadas a la Fase 5. *(Actualizado por ADR 0004: implementada como cadena controlada de 1 a 5 pasos con aprobación por paso.)*
5. Los objetivos sintéticos registran artefactos de prueba tanto en rutas vulnerables como en controles sanos para que `ataque.limpieza` pueda observar residuos antes de limpiar y verificar el estado cero después.

## Consecuencias

**Positivas.**
- Las herramientas de ataque de práctica no pueden eludir la aprobación humana del origen ni el modo exigido.
- El contexto incorpora la información necesaria para reautorizar sin duplicar la lógica de validación de aprobaciones.
- La limpieza deja de ser una promesa: se mide antes y después, y un residuo genera hallazgo `ATQ-03`.
- Las pruebas diferencian caso positivo, control negativo, `sin_datos`, `no_aplicable`, origen sin aprobación y modo incorrecto.

**Costes y límites.**
- La reautorización del origen se hace en proceso y con la misma configuración; no sustituye la verificación independiente de Fase 4 ni una revisión humana del resultado.
- `ataque.validar` no demuestra impacto real: reejecuta la comprobación mínima del adaptador de origen sin extraer ni conservar datos.
- El laboratorio sigue siendo dos servidores HTTP en proceso en `127.0.0.1`, sin contenedores ni herramientas externas; `recon.tls`, `recon.osint` y `ataque.cadena` devuelven `no_aplicable` en esta práctica. *(Actualizado por ADR 0004: la práctica añadió `ataque.cadena` controlada y el objetivo `expediente`.)*
- Los módulos permanecen en estado `base`; las capacidades sin adaptador se bloquean por falta de adaptador aunque el guardián las autorice.

## Seguimiento

- Completar los adaptadores de `infraestructura`, `nube`, `identidad`, `codigo` y `datos` en Fase 2.
- Completar `pentest` y `vulnerabilidades`, y las cadenas multi-paso de `ataque`, en Fase 3 y Fase 5.
- Reevaluar la autenticación fuerte de aprobaciones y el aislamiento por contenedores antes de operar con herramientas reales.

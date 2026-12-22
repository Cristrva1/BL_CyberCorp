# 0003 · Adaptadores de práctica sobre exportaciones sintéticas en loopback

- **Estado:** Aceptada (práctica en loopback, Fases 2-5 parciales; dominio Purple, `lab.deteccion` y cadena actualizados en ADR 0004)
- **Fecha:** 2026-12-21
- **Ámbito:** `red/modulos/exportacion.py`, `red/modulos/laboratorio/expedientes.py`, `red/modulos/laboratorio/objetivo.py`, `red/modulos/{infraestructura,nube,identidad,codigo,datos,pentest,vulnerabilidades,agentes,ia}/adaptadores/`, `red/nucleo/registro.py`, `config/red.toml.example`, `tests/test_red_fase4.py`

## Contexto

Tras la práctica de Fases 1-3 sobre los objetivos HTTP `portal` y `api`, faltaba cubrir el resto de superficies declaradas en el catálogo: `infraestructura`, `nube`, `identidad`, `codigo`, `datos`, `pentest`, `vulnerabilidades`, `agentes` e `ia`. El pedido es continuar construyendo todos los sistemas de ataque en laboratorio, pero sin herramientas reales, proveedores externos, credenciales ni red fuera de `127.0.0.1`.

Estas superficies no encajan en un servidor HTTP con rutas vulnerables/sanas: su entrada natural es una exportación de postura (inventario, configuración, IAM, hallazgos, estado del engagement, etc.). Se necesita un mecanismo común, determinista y verificable que ejerza el Motor completo (guardián, aprobación, tasa, timeout, evidencia redactada y bitácora) sin simular proveedores reales ni introducir lógica de ataque fuera del alcance.

## Decisión

1. Añadir al objetivo sintético un tercer tipo, `expediente`, que sirve en loopback `/lab/exportaciones` (índice), `/lab/exportaciones/<dominio>` (variante vulnerable) y `/lab/exportaciones/<dominio>/sana` (control negativo) para los dominios `infra`, `nube`, `identidad`, `codigo`, `datos`, `pentest`, `vuln`, `agentes` e `ia`. Las fixtures viven en `red/modulos/laboratorio/expedientes.py`, son ficticias y se versionan con el repositorio.
2. Centralizar en `red/modulos/exportacion.py` la consulta de exportaciones (`consultar_exportacion`) con las mismas garantías que `red/modulos/comun.py`: activo de `laboratorio`, host de loopback, esquema `http`, ruta en `ubicacion.rutas`, tamaño de respuesta acotado, comprobación de parada y consumo de tasa. Ante fuente ausente, error o forma inválida, el adaptador devuelve `sin_datos` con evidencia redactada en lugar de lanzar una excepción.
3. Implementar un adaptador por capacidad para las nueve superficies y registrarlos en `red/nucleo/registro.py`. Cada adaptador valida la forma de la exportación, compara contra reglas explícitas y devuelve `hallazgo` con una unidad del catálogo (`INF-01..INF-04`, `CLD-01`, `IAM-01`, `INT-01`, `CI-01`, `DEP-01`, `DATA-01`, `REC-01`, `IR-01`, `OBS-01`, `AI-01`), `sin_hallazgo` en el control sano o `ok` cuando la capacidad solo describe estado. Las capacidades marcadas con `requiere_aprobacion` en el catálogo siguen exigiendo aprobación humana válida en el Motor. *(Actualizado por ADR 0004: se añaden el dominio `purple` y el adaptador `lab.deteccion`; el registro pasa a 65 adaptadores.)*
4. No crear adaptadores paraguas que invoquen otros adaptadores con aprobación: cada capacidad se ejecuta por separado a través del Motor y de su propia puerta de aprobación.
5. `codigo.secretos` guarda solo ruta, línea, tipo y huella SHA-256 del valor ficticio; nunca el valor literal. El resto de exportaciones evita credenciales reales y los datos son sintéticos.
6. Declarar en `config/red.toml.example` el activo `lab-expediente` (puerto 8082, `tipo = "otro"`) con las rutas de los nueve dominios en `ubicacion.rutas` y las acciones `infra.*`, `nube.*`, `identidad.*`, `codigo.*`, `datos.*`, `ataque.*`, `pentest.*`, `vuln.*`, `agentes.*` e `ia.*`. Los activos `lab-web` y `lab-api` conservan sus acciones acotadas. *(Actualizado por ADR 0004: se añaden las rutas de `purple` y la acción `lab.deteccion`.)*
7. Mantener todos los módulos en estado `base` y la honestidad documental: estos adaptadores son práctica determinista sobre exportaciones, no integración con proveedores ni herramientas reales.

## Consecuencias

**Positivas.**
- Las 64 capacidades de los 13 módulos operativos tienen adaptador de práctica y se ejercitan de extremo a extremo con el Motor real, aprobaciones, evidencia y bitácora.
- Cada superficie tiene caso positivo, control negativo (`sana`), fuente ausente (`sin_datos`), ruta fuera de allowlist y, donde aplica, denegación sin aprobación.
- El objetivo `expediente` permite ampliar o corregir fixtures sin tocar los adaptadores ni añadir dependencias.

**Costes y límites.**
- Los adaptadores evalúan datos declarados en exportaciones; no descubren el estado real de una nube, un IdP, un repositorio o un agente. Los adaptadores reales con permisos de solo lectura, versiones fijadas y licencias revisadas quedan para sus fases.
- `ataque.cadena` sigue devolviendo `no_aplicable` y no hay agentes LLM, correlación Purple ni restauración real de respaldos. *(Actualizado por ADR 0004: `ataque.cadena` ya ejecuta cadenas controladas de práctica y `lab.deteccion` correlaciona la exportación Purple; siguen pendientes los agentes LLM, la telemetría viva y la restauración real.)*
- Las exportaciones viven en el repositorio y cualquier ampliación debe seguir siendo ficticia, sin secretos ni datos de clientes.
- Los módulos permanecen en `base` hasta completar sus capacidades con herramientas reales y revisión independiente.

## Seguimiento

- Sustituir o complementar los lectores de exportación por adaptadores reales de solo lectura manteniendo el mismo contrato de salida.
- Integrar `ataque.validar`/`retest` con orígenes de las nuevas superficies cuando sus adaptadores reales existan.
- Completar en Fase 5 las cadenas multi-paso, la correlación Purple y la restauración aislada de respaldos. *(Actualizado por ADR 0004: cadenas controladas y correlación Purple de práctica implementadas; resta la restauración aislada real y la integración con telemetría viva.)*

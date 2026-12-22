# 0004 · Cadena multi-paso controlada y correlación Purple de práctica en loopback

- **Estado:** Aceptada (práctica en loopback, Fase 5 parcial)
- **Fecha:** 2026-12-22
- **Ámbito:** `red/modulos/ataque/adaptadores/{cadena,_origen}.py`, `red/modulos/laboratorio/adaptadores/deteccion.py`, `red/modulos/laboratorio/expedientes.py`, `red/modulos/laboratorio/objetivo.py`, `red/nucleo/registro.py`, `config/red.toml.example`, `tests/test_red_fase2.py`, `tests/test_red_fase3.py`, `tests/test_red_fase4.py`

## Contexto

La práctica de Fases 1-4 dejaba `ataque.cadena` como marcador `no_aplicable` y no existía una comprobación de correlación Purple. Para avanzar la Fase 5 sin salir del contrato de seguridad —solo laboratorio en loopback, sin proveedores, credenciales ni red externa— se necesitaba:

1. Ejecutar cadenas multi-paso controladas que reutilicen los adaptadores de práctica sin saltarse la puerta de aprobación de cada paso ni el guardián de alcance.
2. Comprobar que un ataque sintético queda cubierto por telemetría, alerta y caso en `defensa`/`centro`, diferenciando el caso positivo del control negativo y midiendo cobertura y latencia.

## Decisión

1. `ataque.cadena` (`cadena.py`) exige `Modo.ATAQUE_CONTROLADO` y aprobación humana por catálogo. Acepta `pasos` como lista o texto JSON de hasta 8192 bytes, con 1–5 pasos; cada paso solo admite `capacidad` y `parametros` (objeto o JSON acotado por `parametros_origen`).
2. La cadena completa se valida y reautoriza antes del primer paso mediante `resolver_capacidad()` en `_origen.py`: rechaza capacidades `ataque.*`, inexistentes, fuera de allowlist o que requieran una aprobación no presente en el turno. Si una capacidad existe pero no tiene adaptador de práctica devuelve `no_aplicable` con `motivo: paso_sin_adaptador` y no ejecuta ningún paso. La aprobación de `ataque.cadena` no sustituye la aprobación de un paso que la requiera.
3. Cada paso se ejecuta con `reejecutar_origen()` en un subcontexto con los mismos límites, parada, tasa y aprobaciones del Motor; entre pasos se consume cupo y se comprueba la parada. Se acumulan los hallazgos y la cadena se detiene si un paso devuelve un estado no continuable (`no_aplicable`, `sin_datos`, `error`, etc.). El estado final es `hallazgo` si algún paso halló, `sin_hallazgo` si todos concluyeron sin hallazgo, o el estado que detuvo la cadena. La evidencia guarda `pasos_totales`, `pasos_ejecutados`, `completada`, `detenida_en`, `hallazgos`, `pasos[]` (orden, capacidad, parámetros, estado, unidades, hallazgos, métricas y resumen acotado).
4. Añadir el dominio de exportación `purple` al objetivo `expediente` con variante vulnerable y control `sana`: listas `ataques`, `telemetria`, `alertas` y `casos` con correlación por `(correlacion, unidad)`. La variante vulnerable contiene brechas deliberadas de telemetría, alerta y caso; la sana contiene una única cadena completa.
5. Implementar `lab.deteccion` como adaptador de lectura sobre `/lab/exportaciones/purple`. Valida version/dominio, forma, IDs únicos, fuentes `defensa`/`centro`, fechas ISO con zona y ataque presente; exige telemetría, alerta y caso para cada ataque con reloj no anterior al ataque, y devuelve `hallazgo` (`OBS-01`) con brechas explícitas o `sin_hallazgo` si todo está cubierto. Calcula `cobertura_deteccion_porcentaje`, `cobertura_caso_porcentaje`, latencias media y máxima con denominadores explícitos. No modifica `defensa` ni `centro` ni crea casos reales.
6. Registrar `lab.deteccion`, añadir `/lab/exportaciones/purple` y `/lab/exportaciones/purple/sana` a `lab-expediente` en `config/red.toml.example` con la acción `lab.deteccion`, y mantener `lab.objetivos`, `lab.casos` y `lab.regresion` sin adaptador junto con `informes`.
7. Mantener todos los módulos en estado `base` y la documentación honesta: tanto la cadena como Purple operan sobre adaptadores y exportaciones sintéticas en loopback, no sobre herramientas, proveedores ni telemetría viva.

## Consecuencias

**Positivas.**
- La Fase 5 cuenta con práctica verificable de cadenas controladas y correlación Purple con casos positivos y controles negativos.
- `ataque.cadena` reutiliza la reautorización de `_origen.py` y no abre una vía para ejecutar capacidades con aprobación sin suscribirla.
- `lab.deteccion` produce métricas defendibles (denominadores, brechas por ataque y latencias) y evidencia redactada sin tocar los datos de `defensa` o `centro`.
- El registro pasa a 65 adaptadores; la prueba de coherencia del catálogo declara explícitamente los tres adaptadores de `laboratorio` aún ausentes.

**Costes y límites.**
- Las cadenas solo componen adaptadores de práctica en loopback (máximo 5 pasos); no ejecutan herramientas reales ni explotación fuera del laboratorio.
- La correlación Purple evalúa una exportación sintética; no lee telemetría viva de `defensa`/`centro` ni escribe casos en esos sistemas.
- No hay adaptadores multi-proveedor reales, agentes LLM conectados ni restauración aislada real de respaldos.
- Los módulos permanecen en `base` hasta completar sus capacidades con herramientas reales y revisión independiente.

## Seguimiento

- Conectar `lab.deteccion` o un adaptador equivalente con la telemetría real de `defensa`/`centro` manteniendo la separación de datos del aula.
- Sustituir los lectores de exportación por adaptadores reales de solo lectura con versión fijada y licencia documentada.
- Implementar la restauración aislada real de respaldos y el orquestador por reglas sin LLM, con pruebas de permisos y parada.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/marca/binarias-labs-dark.png">
    <img src="docs/marca/binarias-labs.png" width="222" alt="Binarias Labs">
  </picture>
</p>

![CyberCorp · En el ejercicio se abren 40 casos, se conserva la evidencia durante la pérdida de señal y se espera la revisión humana al recuperar el servicio.](docs/marca/cybercorp.svg)

# CyberCorp · Guía de operación

¿Qué ocurre con una alerta si el sensor deja de responder? En la primera práctica de **Binarias Labs** seguirás un caso desde su detección hasta la revisión humana. Aprenderás a distinguir una recuperación comprobada de un periodo sin evidencia. Puedes hacerlo en una sola PC, con datos ficticios y sin instalar servicios.

[Inicio rápido](#inicio-rápido) · [Componentes](#cómo-se-conectan-los-componentes) · [Agentes](#agentes-y-modelo-local) · [Honeycomb](#honeycomb) · [Defensa continua](#defensa-continua) · [Red](#evaluación-ofensiva-autorizada-cybercorp-red) · [Aula](#aula-supervisada) · [Recuperación](#respaldo-y-recuperación) · [Plan](PLAN.md)

| Quiero… | Herramienta | Resultado |
|---|---|---|
| Consultar fuentes autorizadas en modo lectura | [Observación privada](docs/OBSERVACION.md) | 11 fuentes previstas, 20 controles, diario independiente y exportación local |
| Probar aislamiento y recuperación en Docker | [Laboratorios ejecutables](docs/OBSERVACION.md#laboratorios-ejecutables) | 35 comprobaciones con HTTP, SQLite, Redis y PostgreSQL en contenedores desechables |
| Seguir un incidente hasta su revisión | [Centro de operaciones](docs/CENTRO.md) | Panel HTML con nueve vistas, expedientes y evidencia JSON |
| Practicar en equipo con un instructor | [Aula supervisada](#aula-supervisada) | Tres laboratorios locales y cinco espacios de trabajo |
| Evaluar web, identidad, datos, equipos y nube | [Defensa continua](docs/DEFENSA.md) | 16 controles sobre métricas sintéticas o exportaciones autorizadas |
| Comparar señales entre sensores | [Honeycomb](docs/HONEYCOMB.md) | Agregados por hora, salud de los sensores y [tendencias](docs/TENDENCIAS.md) |
| Revisar decisiones por función | [Equipo](docs/EQUIPO.md) y [consejo](docs/CONSEJO.md) | 113 perfiles virtuales con responsables, supervisores y límites |
| Planificar evaluación ofensiva autorizada (Red) | [CyberCorp Red](docs/red/README.md) | Plan por fases (0–6), 15 módulos con contrato y práctica en loopback: 65 adaptadores, orquestador determinista y turno programado |

## Inicio rápido

### 1. Preparar el proyecto

Necesitas **Python 3.11 o posterior con SQLite** y permiso de escritura en la carpeta del proyecto. El ejercicio usa la biblioteca estándar de Python. Puedes dejar Ollama, Docker y las credenciales de GitHub para las funciones opcionales.

Si ya tienes el proyecto, abre una terminal en la carpeta que contiene `README.md`. Para obtener una copia nueva con Git, ejecuta lo siguiente en una carpeta de trabajo.

```shell
git clone https://github.com/Cristrva1/BL_CyberCorp.git
cd BL_CyberCorp
```

También puedes [descargar el ZIP de main](https://github.com/Cristrva1/BL_CyberCorp/archive/refs/heads/main.zip) y extraerlo completo. Conserva la estructura de directorios para que el verificador encuentre los 48 archivos originales.

### 2. Generar los paneles

Elige el bloque de tu sistema operativo. El comando `centro ci` reproduce localmente los escenarios de GitHub Actions. Trabaja en una carpeta nueva para que puedas repetir la demostración sin cambiar el diario de otra sesión.

**Windows · PowerShell**

```powershell
python --version
python -B -m cyber huella
if ($LASTEXITCODE -ne 0) { throw "Comprueba la copia del proyecto." }
$demo = Join-Path .local ("demo-" + [guid]::NewGuid().ToString("N"))
python -B -m centro ci $demo
if ($LASTEXITCODE -ne 0) { throw "No se completó el ejercicio." }
python -B -m centro verificar "$demo/aula/simulacion/informe.json"
if ($LASTEXITCODE -ne 0) { throw "Revisa la integridad del informe." }
Start-Process "$demo/aula/simulacion/panel.html"
```

<details>
<summary><strong>Linux · Bash</strong></summary>

```bash
python3 --version
python3 -B -m cyber huella &&
mkdir -p .local &&
demo="$(mktemp -d .local/demo-XXXXXXXX)" &&
python3 -B -m centro ci "$demo/resultados" &&
python3 -B -m centro verificar "$demo/resultados/aula/simulacion/informe.json" &&
printf 'Abre en tu navegador %s\n' "$PWD/$demo/resultados/aula/simulacion/panel.html"
```

En Linux los dos paneles se guardan bajo `$demo/resultados/`. En los ejemplos posteriores sustituye `python` por `python3` cuando corresponda.

</details>

### 3. Interpretar el primer incidente

El panel abre el último **corte**, una instantánea del ejercicio. Usa el selector superior para recorrer los tres momentos de la sede `aula`.

| Corte | Qué comprobar en el panel |
|---|---|
| Incidente | En **Casos** aparecen 40 expedientes. Proceden de [27 controles técnicos](docs/CONTROLES.md), diez ejercicios de mesa y tres sensores. |
| Sin señal | En **Dictámenes** los responsables se abstienen por falta de evidencia. Los casos siguen abiertos. |
| Normal | Los 40 expedientes quedan para revisión humana. Abre **CT-01** y compara su resultado con el primer corte. |

![Vista del incidente en la sede aula con 40 casos abiertos, tres sensores con señal y 96 solicitudes simuladas](docs/evidencia/centro.png)

**Compara las sedes.** En PowerShell abre también `Start-Process "$demo/ensayo/simulacion/panel.html"`. Selecciona el primer corte en ambos paneles. El mismo incidente genera 96 solicitudes simuladas. La sede [aula](config/centro.toml) admite 1 000 unidades y genera una alerta. La sede [ensayo](config/centro-ensayo.toml) admite 80 y entra en pausa. El guion de prueba registra la reanudación antes de continuar. Son unidades didácticas de consumo.

## Cómo se conectan los componentes

La forma de entrada determina qué puede demostrar cada informe. Los tres programas se ejecutan desde la raíz del repositorio y utilizan configuraciones distintas.

| Comando | Qué recibe y qué hace | Qué conserva |
|---|---|---|
| [`python -m centro`](centro/__main__.py) | Coordina casos técnicos, mesas y señales de Honeycomb. Asigna responsables y consolida los dictámenes. | Diario por sede y origen, panel interactivo y JSON con los últimos 12 cortes de análisis como máximo. |
| [`python -m cyber`](cyber/__main__.py) | Abre el aula para que un instructor y las parejas documenten sus decisiones durante tres laboratorios. | Acta, bitácora UTC, cobertura de las 13 unidades de la metodología y expedientes de grupo. |
| [`python -m defensa`](defensa/__main__.py) | Aplica la política de cinco perfiles a métricas ficticias o a exportaciones locales firmadas. | Estado por activo, alertas, casos pendientes de revisión e informes HTML y JSON. |

En **Laboratorios** hay 36 fichas. Las tres primeras ejecutan pruebas locales del portal, identidad y revisión de código. Las otras 33 combinan reglas y mediciones de práctica. Los **27 controles** del centro describen escenarios técnicos. Los **16 controles** de defensa miden la postura de cinco tipos de activos. Mantén sus resultados separados al informar sobre cobertura.

### Seguir el expediente CT-01

1. En **Controles**, selecciona el corte **Incidente**, busca `CT-01` y abre su ficha. La [regla de autorización](centro/controles.py) exige un rol administrativo y una cuenta en el ámbito correcto. La muestra concede acceso a un lector.
2. En **Dictámenes**, localiza la misma clave. El perfil `identidad-autorizacion` y el revisor `validacion-independiente` coinciden en escalar el caso. En **Organización** puedes inspeccionar quién recibe su informe.
3. Cambia a **Sin señal**. El centro conserva la desviación previa porque falta evidencia para comprobar la corrección.
4. Cambia a **Normal** y abre **Casos**. El nuevo resultado habilita la revisión del expediente. La persona responsable debe contrastar la evidencia y registrar su decisión.

<details>
<summary><strong>Practicar el cierre en un diario persistente</strong></summary>

El siguiente ejercicio usa la base predeterminada de `config/centro.toml`. Reserva esa sede para prácticas. Si ya contiene expedientes de otro grupo, crea una copia del TOML con otra sede y directorio y pásala mediante `python -B -m centro --config ruta-al-archivo.toml` antes del subcomando.

```powershell
python -B -m centro simular incidente ejercicio-01
python -B -m centro simular sin_datos ejercicio-02
python -B -m centro simular normal ejercicio-03
Start-Process .local/centro/aula/simulacion/panel.html
```

Revisa el caso con una persona diferente del autor y del revisor. Cuando haya confirmado la recuperación, registra su alias ficticio y la referencia del acta de práctica.

```powershell
python -B -m centro cerrar cierre-01 CT-01 responsable acta-03
python -B -m centro verificar .local/centro/aula/simulacion/informe.json
```

Recarga **Casos** en el último corte. En un diario nuevo habrá un expediente cerrado y 39 para revisión. Una clave identifica una sola operación. Si necesitas otra ronda, usa claves nuevas. Consulta [pausas, reanudación y revisión](docs/CENTRO.md#gobierno-de-la-práctica).

</details>

## Agentes y modelo local

Los 113 perfiles representan puestos con permisos, tareas y supervisores. Por defecto, [el equipo](centro/equipo.py) aplica reglas reproducibles y [el consejo](centro/consejo.py) consolida las referencias de cada departamento sin contarlas dos veces. Un perfil puede observar, clasificar, proponer o coordinar según su nivel. La práctica funciona sin procesos de IA residentes.

Para probar el modelo opcional, comprueba que Ollama esté disponible en esta PC y que el alias de `modelo` en [centro.toml](config/centro.toml) aparezca en `ollama list`. Elige una consulta por corte.

```powershell
# Revisión de una tarea por su autor y su revisor
python -B -m centro simular incidente revision-01 --ia CT-01

# Revisión departamental por el CISO y su supervisor virtual
python -B -m centro simular incidente consejo-01 --consejo ciso
```

En el panel que indica la consola, abre **Evidencia** para consultar el modelo y los dictámenes. En **Organización**, busca `ciso` para examinar la muestra y su supervisor. Cada turno del mismo modelo recibe únicamente el ID de tarea, el estado ya calculado, el rol y el turno. Si falta evidencia, se agota el presupuesto o los dictámenes discrepan, la tarea requiere revisión. Consulta los [límites del modelo local](docs/CENTRO.md#modelo-opcional).

## Honeycomb

En **Honeycomb** puedes revisar la salud de los sensores, el volumen por familia y las coincidencias por hora. Cada modo conserva un diario separado.

| Modo | Origen y alcance |
|---|---|
| `simulacion` | Genera un lote ficticio en memoria. En el primer corte hay seis visitas y 90 accesos denegados. |
| `loopback` | Sirve respuestas HTTP fijas en esta PC durante una ventana limitada. Guarda conteos por sensor y hora. |
| `agregados` | Lee un archivo JSON local ya saneado. El operador verifica su procedencia antes de importarlo. |

<details>
<summary><strong>Probar los tres sensores en una PC con Windows</strong></summary>

Desde la raíz del proyecto, prepara una configuración separada en PowerShell. El bloque se detiene si el archivo de práctica ya existe. La última línea abre una ventana de observación en la terminal actual.

```powershell
$cfg = "config/loopback.privado.toml"
if (Test-Path -LiteralPath $cfg) { throw "Ya existe la configuración de práctica." }
$texto = Get-Content -Raw -Encoding utf8 config/centro.toml
$texto.Replace('modo = "simulacion"', 'modo = "loopback"') | Out-File -Encoding utf8 -NoClobber $cfg
python -B -m centro --config $cfg observar ventana-01 --puerto 8872 --segundos 60 --maximo 12
```

Mientras esté abierta, visita desde el navegador de **esa misma PC** [el portal](http://127.0.0.1:8872/portal), [la aplicación SaaS](http://127.0.0.1:8872/saas) y [la API](http://127.0.0.1:8872/api). El portal y la API devuelven HTTP 200. La respuesta 403 del SaaS es la denegación prevista del ejercicio.

La práctica termina al alcanzar el límite de solicitudes, el tiempo indicado o el cambio de hora UTC. Abre el panel que imprime la terminal. Para otra ventana, reutiliza el archivo y cambia la clave `ventana-01`. Mantén el puerto en esta PC y usa datos ficticios.

</details>

Para importar agregados, sigue el [contrato del lote](docs/HONEYCOMB.md#contrato-del-lote-pasivo) y la [guía de configuración](docs/CENTRO.md#orígenes-y-configuración). **Cero visitas y ausencia de señal son estados distintos.** La [serie histórica](docs/TENDENCIAS.md) conserva los huecos de información. Las coincidencias entre sensores sirven para priorizar una revisión y por sí solas no identifican personas.

Los nueve perfiles de señuelo adicionales y el alojamiento público siguen en el [plan de adopción](PLAN.md).

## Defensa continua

El [workflow público](.github/workflows/defensa.yml) está programado para las **12:17 UTC** de cada día. También se ejecuta al actualizar `main` o al iniciarlo manualmente en esa rama. En Ubuntu y Windows verifica el kit, ejecuta las pruebas y genera informes sintéticos del centro y del motor de defensa. Los informes HTML y JSON se conservan siete días en [GitHub Actions](https://github.com/Cristrva1/BL_CyberCorp/actions/workflows/defensa.yml).

Para repetir localmente las pruebas y los seis ciclos del motor de defensa, usa una carpeta de salida nueva.

```powershell
python -B -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw "Hay pruebas pendientes de revisión." }
$salida = Join-Path .local ("defensa-" + [guid]::NewGuid().ToString("N"))
python -B -m defensa ci $salida
if ($LASTEXITCODE -ne 0) { throw "No se completaron los ciclos." }
python -B -m defensa verificar "$salida/aula/incidente/informe.json"
Start-Process "$salida/aula/incidente/informe.html"
```

**Cómo leer la CI.** Descarga el paquete del sistema operativo y la revisión que quieres comprobar. Abre `resumen.md` para comparar ambos entornos. El incidente debe mostrar seis desviaciones en aula y cuatro en ensayo. Al perder la señal quedan 16 y 10 controles sin datos, respectivamente. Una ejecución verde indica que la simulación produjo los resultados previstos. El estado de cada activo real depende de las mediciones autorizadas.

| Componente | Qué revisar |
|---|---|
| Web y API | Vigencia del certificado, protección de cookies, permisos y denegaciones |
| Identidad | Cuentas privilegiadas sin MFA, altas sin aprobación y bajas pendientes |
| Datos | Antigüedad de la copia y de la última restauración, cifrado |
| Equipos | Estado de la protección, antigüedad de parches y ausencia de señal |
| Nube | Auditoría, exposición sin aprobación y avisos críticos de dependencias |

**Piloto privado.** El [piloto manual](docs/PILOTO.md) recoge tres métricas de un equipo Windows y el conteo de alertas críticas abiertas de Dependabot de un repositorio autorizado. Un acuse válido confirma la recepción del resultado firmado. Consulta el informe local para conocer el estado de los controles. Mantén las configuraciones, claves y mediciones de cada instalación fuera de Git.

## Evaluación ofensiva autorizada (CyberCorp Red)

La capa [CyberCorp Red](docs/red/README.md) vive separada en `red/` y no forma parte del contrato del aula ni de su CI pública. Practica el ciclo completo con fines de laboratorio en `127.0.0.1`, sin red externa, credenciales ni activos reales:

- **Fases 0–1:** alcance deny-by-default, bitácora encadenada, `Motor` con aprobaciones humanas, presupuesto, tasa, timeout y parada, evidencia redactada e informes JSON/HTML verificables.
- **Fases 2–3:** adaptadores de práctica para reconocimiento, web, API, infraestructura, nube, identidad, código, datos, ataque, pentest y vulnerabilidades; validación controlada y cadena de hasta cinco pasos con aprobación por paso.
- **Fases 4–6:** equipo multiagente determinista por reglas (sin LLM), correlación Purple sobre exportación sintética, turno programado con deduplicación por ranura, bloqueo por pausa o vencimiento e historial de métricas.

```powershell
python -B -m red.modulos.laboratorio.objetivo --tipo portal --puerto 8080
python -B -m red ejecutar --config config/red.toml.example --activo lab-web --capacidad web.cabeceras --parametro ruta=/portal --ahora 2026-12-21T12:00:00Z --correlacion practica
python -B -m red orquestar --config config/red.toml.example --plan .local/plan.json --ahora 2026-12-21T12:00:00Z
python -B -m red programar --config config/red.toml.example --horario .local/horario.json --ahora 2026-12-21T12:00:00Z
```

Los adaptadores de postura y Purple leen exportaciones sintéticas del objetivo `expediente`; el orquestador y el turno programado se invocan explícitamente, sin demonio ni proveedores externos. Consulta el [plan por fases](docs/red/PLAN.md), la [arquitectura](docs/red/ARQUITECTURA.md) y el [catálogo de módulos](docs/red/MODULOS.md) para el alcance y los límites de la práctica.

## Aula supervisada

Consola de práctica para que una pareja siga un lead ficticio, tome decisiones ante cambios de privilegios y verifique una corrección de privacidad. El instructor maneja una PC y puede separar cinco expedientes de grupo. [Análisis de los documentos](docs/ANALISIS.md) · [Curso y evaluación](docs/CURSO.md) · [Pruebas y evidencia](docs/TESTING.md) · [Mapa del proyecto](INDEX.md).

### Iniciar en Windows

Extrae la carpeta completa en una ubicación local con permiso de escritura. El único requisito para el aula es Python 3.11 o posterior con SQLite. Desde la carpeta que contiene este archivo, abre PowerShell y ejecuta

```powershell
python --version
python -B -m cyber huella
python -B -m cyber servir
```

Entra en [CyberCorp](http://127.0.0.1:8765/) desde esta misma PC. Si ya hay una instancia de esta aula, utiliza su dirección. Para terminar una sesión de trabajo guarda el expediente y pulsa Ctrl+C en la consola del servidor. El arranque manual no instala servicios. El equipo que aloja el aula debe estar bajo el control de White. Ninguna función necesita credenciales o acceso a Internet. No uses túneles ni compartas el puerto.

![Inicio de la consola](docs/evidencia/inicio.png)

### Primera práctica

1. White elige el espacio y pulsa **Abrir acta**. Escribe el objetivo y tres alias ficticios diferentes. El acta fija la huella de los programas y el material, la ventana, las exclusiones y el contacto de aula. Solo se simula la aprobación. Si aparecen datos reales, inestabilidad o una pérdida de señales, entra en **Acta de alcance**, pausa con motivo y confirma la estabilidad antes de reanudar.
2. En **Portal y CRM** ejecuta la prueba. Busca el identificador de correlación, las denegaciones, el acuse incierto, la confirmación única y la lectura del registro restaurado. [Criterios del flujo](docs/FLUJO.md).
3. En **Cambio de privilegios** White entrega tres rondas. Blue consulta los tickets y decide qué conservar, alertar o revisar. La referencia aparece después de clasificar las tres rondas. En **Casos y retest** prioriza la señal, propone severidad, registra los hechos y decide escalamiento y recuperación. El ticket es local. [Guía del instructor con respuestas](docs/PURPLE.md).
4. En **Auditoría de fuente** revisa el reparto y las tres unidades del ejemplo. En **Casos y retest** compara las líneas de H-01 y H-02, prueba la máscara en una copia y pide el dictamen de otra persona. Una devolución permite repetir. H-02 queda pendiente por falta de política efectiva.
5. Abre **Cobertura**. Imprime el resumen o exporta el JSON del último expediente y verifica su integridad. La bitácora usa UTC. **Archiva con motivo antes de abrir otra práctica**. La exportación web solo ofrece la sesión más reciente. Conserva la anterior antes de iniciar la siguiente. El respaldo de sede retiene el historial.

El resultado inicial es 0/13 hasta que se ejecutan las prácticas. Cada unidad tiene un dueño didáctico, un motivo y referencias a eventos. Un resultado parcial merece revisión. El número de unidades demostradas mide el guion local, aunque queden decisiones de seguimiento. Ningún indicador acredita producción. Cada repetición evaluada usa un expediente nuevo.

### Configuración del aula

Todas las claves TOML son obligatorias. Para elegir otra sede usa `python -B -m cyber --config config/ensayo.toml servir` y abre [ensayo](http://127.0.0.1:8766/). [Aula](config/aula.toml) y [ensayo](config/ensayo.toml) tienen destinos, grupos, ventanas y límites distintos. Usa una copia de configuración para personalizar. La aplicación rechaza otros modos, claves desconocidas y valores inválidos.

| Clave | Tipo y unidad | Restricción |
|---|---|---|
| modo | texto | Solo `practica` |
| sede | texto | 1–32 caracteres, minúsculas ASCII, dígitos, guion o guion bajo. Inicia con letra o dígito. Determina el nombre de base |
| espacios | lista de textos | 1–50 identificadores distintos con el mismo formato. Mantener los que tengan historial |
| datos | ruta local | Relativa al TOML o absoluta, fuera del código. El directorio debe ser privado y escribible |
| puerto | entero TCP | 1024–65535. Solo 127.0.0.1 |
| ventana_horas | entero de horas | 1–168 desde la apertura. Las pausas cuentan |
| max_bytes | entero de bytes | 4096–65536 por comando JSON |
| timeout_segundos | entero de segundos | 1–30 para operaciones de socket |

## Respaldo y recuperación

El HTML y el JSON permiten revisar un resultado. Para recuperar el historial necesitas una copia de la base SQLite correspondiente. Los datos locales permanecen en `.local/` al cerrar el navegador.

- **Centro de operaciones.** Sigue la [guía de respaldo del centro](docs/RESPALDO_CENTRO.md). Conserva la huella SHA-256 por separado y restaura en una carpeta vacía con la misma sede y modo.
- **Aula supervisada.** Sigue la [guía de conservación del aula](docs/DATA_RECOVERY.md). White y el responsable de la sede acuerdan qué conservar y durante cuánto tiempo.

## Si algo falla

- **El panel conserva datos anteriores.** Comprueba la sede, el modo y la clave del corte. Para el diario predeterminado usa `python -B -m centro panel` y recarga la ruta que imprime. Las demostraciones de `centro ci` usan sus propias carpetas.
- **No aparecen consultas al modelo.** El inicio rápido usa reglas. En una práctica con IA revisa el alias, el puerto de Ollama y si el caso tenía evidencia suficiente.
- **El centro está en pausa.** Consulta el motivo y el presupuesto de la sede. Antes de reanudar, White debe confirmar que la causa quedó resuelta y documentar la decisión.
- **Puerto ocupado**. Comprueba si el aula ya está abierta. Si es otro proceso, selecciona un puerto local libre en la configuración. No cierres servicios ajenos.
- **Versión desactualizada o envío incierto**. Recarga el espacio y consulta la última entrada antes de intentar el paso de nuevo. La versión rechaza una segunda escritura desde una vista anterior.
- **Acta vencida o cambió el artefacto**. Exporta, archiva con motivo y abre otra. Si cambió un original, coteja [el inventario](docs/inventario-original.json) y recupera la edición correcta por separado. Evita actualizar las huellas para ocultar diferencias.
- **Base incompatible, dañada o de otra sede**. Conserva el archivo y su configuración. Revisa la recuperación en una carpeta nueva. No inicialices sobre datos existentes.
- **No aparecen respuestas**. Revisa el grupo y las tres rondas. El material impreso de White debe mantenerse separado durante la evaluación.

## Fronteras del aula supervisada

Las sesiones, cuentas, CRM, DNS, TLS, nube, avisos y canal de entrega son dobles de práctica. SQLite, los archivos del kit, las comparaciones de perfiles, las copias, la consola y las pruebas sí se ejecutan localmente. Los roles son pedagógicos. Quien tenga acceso a la PC puede leer el material, cambiar de grupo o abrir la base local. No hay autenticación multiusuario, cifrado propio, firma digital, agentes instalados, modelo conectado, SIEM externo ni infraestructura virtual provisionada. Para operar fuera del aula se requiere el [alcance correspondiente](Material-de-Arranque.md) y la [aceptación por etapas](PLAN.md). La capa [CyberCorp Red](docs/red/README.md) se mantiene separada en `red/` con su propia configuración y no forma parte del contrato del aula ni de su CI pública.

## Referencia externa

[ARTEX · BaaRai](https://github.com/BaaRai/ARTEX) documenta cómo relacionar hallazgos, activos y evidencias. El [plan de CyberCorp](PLAN.md#artex) recoge los criterios de revisión aplicables a los expedientes defensivos. Esta referencia es documental. CyberCorp y su CI no descargan ni ejecutan ARTEX.

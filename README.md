# BL CyberCorp · Laboratorios y centro de ciberdefensa

CyberCorp permite practicar la respuesta a incidentes, evaluar controles defensivos y revisar la evidencia de cada decisión. Puedes empezar en una sola PC con datos ficticios. **La práctica predeterminada funciona sin credenciales, modelos de IA ni conexiones a sistemas externos.**

[Inicio rápido](#inicio-rápido) · [Aula supervisada](#aula-supervisada) · [Plan y pendientes](PLAN.md) · [Mapa del proyecto](INDEX.md) · [GitHub Actions](https://github.com/Cristrva1/BL_CyberCorp/actions/workflows/defensa.yml)

| Quiero… | Herramienta | Resultado |
|---|---|---|
| Seguir un incidente hasta su revisión | [Centro de operaciones](docs/CENTRO.md) | Panel HTML con nueve vistas, expedientes y evidencia JSON |
| Practicar en equipo con un instructor | [Aula supervisada](#aula-supervisada) | Tres laboratorios locales y cinco espacios de trabajo |
| Evaluar web, identidad, datos, equipos y nube | [Defensa continua](docs/DEFENSA.md) | 16 controles sobre métricas sintéticas o exportaciones autorizadas |
| Comparar señales entre sensores | [Honeycomb](docs/HONEYCOMB.md) | Agregados por hora, salud de los sensores y [tendencias](docs/TENDENCIAS.md) |
| Revisar decisiones por función | [Equipo](docs/EQUIPO.md) y [consejo](docs/CONSEJO.md) | 113 perfiles virtuales con responsables, supervisores y límites |

## Inicio rápido

Necesitas **Python 3.11 o posterior con SQLite** y permiso de escritura en la carpeta del proyecto. En PowerShell, desde la raíz del repositorio, ejecuta esta demostración. Cada ejecución crea una carpeta nueva y conserva los expedientes anteriores.

```powershell
python --version
$demo = Join-Path .local ("demo-" + [guid]::NewGuid().ToString("N"))
python -B -m centro ci $demo
if ($LASTEXITCODE -ne 0) { throw "No se completó el ejercicio." }
python -B -m centro verificar "$demo/aula/simulacion/informe.json"
if ($LASTEXITCODE -ne 0) { throw "Revisa la integridad del informe." }
Start-Process "$demo/aula/simulacion/panel.html"
```

El panel abre el último **corte**, una instantánea del ejercicio. Usa el selector superior para recorrer los tres momentos de la sede `aula`.

| Corte | Qué comprobar en el panel |
|---|---|
| Incidente | En **Casos** aparecen 40 expedientes. Proceden de [27 controles técnicos](docs/CONTROLES.md), diez ejercicios de mesa y tres sensores. |
| Sin señal | En **Dictámenes** los responsables se abstienen por falta de evidencia. Los casos siguen abiertos. |
| Normal | Los 40 expedientes quedan para revisión humana. Abre **CT-01** y compara su resultado con el primer corte. |

En **Laboratorios** hay 36 fichas. Las tres primeras ejecutan las pruebas del aula. Las otras 33 evalúan escenarios simulados. El segundo panel, en `$demo/ensayo/simulacion/panel.html`, muestra además una pausa por presupuesto. Cada sede conserva su propio diario SQLite.

Para trabajar con un diario persistente, sigue el [ejercicio paso a paso](docs/CENTRO.md#primer-ejercicio). Incluye comandos para pausar, reanudar, cerrar un caso y regenerar el panel.

## Motores y modos de uso

**Coordinación de agentes.** El centro aplica reglas reproducibles por defecto. Los 113 perfiles representan puestos y responsabilidades. El modelo local es opcional y solo se consulta al seleccionar una tarea con `--ia` o un puesto con `--consejo`. Si ya tienes Ollama en esta PC y el modelo indicado en [centro.toml](config/centro.toml), puedes revisar una tarea ficticia en dos turnos del mismo modelo, uno como autor y otro como revisor.

```powershell
python -B -m centro simular incidente revision-01 --ia CT-01
```

Abre la ruta del panel que aparece en la consola y selecciona **Evidencia**. Ahí puedes consultar el modelo y sus dictámenes. La revisión humana sigue siendo necesaria para cerrar el caso. Consulta los [límites del modelo local](docs/CENTRO.md#modelo-opcional).

**Honeycomb.** El modo `simulacion` usa datos ficticios. El modo `loopback` sirve tres respuestas fijas de portal, SaaS y API en esta PC durante una ventana acotada. El modo `agregados` analiza archivos locales saneados cuya procedencia debe verificar el operador. Cada modo tiene un diario separado. Los nueve señuelos adicionales y el alojamiento público siguen [en planificación](PLAN.md). Consulta la [configuración de los tres modos](docs/CENTRO.md#orígenes-y-configuración).

## Defensa continua

El [workflow público](.github/workflows/defensa.yml) está programado para las **12:17 UTC** de cada día. También se ejecuta al actualizar `main` o al iniciarlo manualmente en esa rama. En Ubuntu y Windows verifica el kit, ejecuta las pruebas y genera informes sintéticos del centro y del motor de defensa. Los informes HTML y JSON se conservan siete días en [GitHub Actions](https://github.com/Cristrva1/BL_CyberCorp/actions/workflows/defensa.yml).

Para repetir localmente las pruebas y los seis ciclos del motor de defensa, usa una carpeta de salida nueva.

```powershell
python -B -m unittest discover -s tests -v
python -B -m defensa ci .local/mi-ensayo
Start-Process .local/mi-ensayo/aula/incidente/informe.html
```

**Piloto privado.** El [piloto manual](docs/PILOTO.md) recoge tres métricas de un equipo Windows y el conteo de alertas críticas abiertas de Dependabot de un repositorio autorizado. Un acuse válido confirma la recepción del resultado firmado. Consulta el informe local para conocer el estado de los controles. Mantén las configuraciones, claves y mediciones de cada instalación fuera de Git.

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

- **Puerto ocupado**. Comprueba si el aula ya está abierta. Si es otro proceso, selecciona un puerto local libre en la configuración. No cierres servicios ajenos.
- **Versión desactualizada o envío incierto**. Recarga el espacio y consulta la última entrada antes de intentar el paso de nuevo. La versión rechaza una segunda escritura desde una vista anterior.
- **Acta vencida o cambió el artefacto**. Exporta, archiva con motivo y abre otra. Si cambió un original, coteja [el inventario](docs/inventario-original.json) y recupera la edición correcta por separado. Evita actualizar las huellas para ocultar diferencias.
- **Base incompatible, dañada o de otra sede**. Conserva el archivo y su configuración. Revisa la recuperación en una carpeta nueva. No inicialices sobre datos existentes.
- **No aparecen respuestas**. Revisa el grupo y las tres rondas. El material impreso de White debe mantenerse separado durante la evaluación.

## Fronteras del aula supervisada

Las sesiones, cuentas, CRM, DNS, TLS, nube, avisos y canal de entrega son dobles de práctica. SQLite, los archivos del kit, las comparaciones de perfiles, las copias, la consola y las pruebas sí se ejecutan localmente. Los roles son pedagógicos. Quien tenga acceso a la PC puede leer el material, cambiar de grupo o abrir la base local. No hay autenticación multiusuario, cifrado propio, firma digital, agentes instalados, modelo conectado, SIEM externo ni infraestructura virtual provisionada. Para operar fuera del aula se requiere el [alcance correspondiente](Material-de-Arranque.md) y la [aceptación por etapas](PLAN.md).

## Referencia externa

[ARTEX · BaaRai](https://github.com/BaaRai/ARTEX) documenta cómo relacionar hallazgos, activos y evidencias. El [plan de CyberCorp](PLAN.md#artex) recoge los criterios de revisión aplicables a los expedientes defensivos. Esta referencia es documental. CyberCorp y su CI no descargan ni ejecutan ARTEX.

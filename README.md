# CyberCorp · aula de defensa

## Centro de operaciones

El [centro de práctica](docs/CENTRO.md) reúne el observatorio Honeycomb, los expedientes, 27 controles, diez mesas y 113 perfiles virtuales. El panel separa tres pruebas locales y 33 simulaciones de política. La IA local es opcional. Los agregados pasivos y la práctica HTTP en esta PC tienen diarios independientes.

```powershell
python -B -m centro simular incidente ejercicio-01
Start-Process .local/centro/aula/simulacion/panel.html
```

Consulta el [plan de adopción y pendientes](PLAN.md), los [controles](docs/CONTROLES.md), [Honeycomb](docs/HONEYCOMB.md), el [consejo de agentes](docs/CONSEJO.md) y la [guía de restauración](docs/RESPALDO_CENTRO.md).

## Defensa continua

Para el piloto manual con evidencia real, consulta [Recolección privada y acuse firmado](docs/PILOTO.md). La configuración de cada instalación y sus informes permanecen fuera de Git.

[Guía de supervisión y alcance](docs/DEFENSA.md) · [Ejecuciones en GitHub Actions](https://github.com/Cristrva1/BL_CyberCorp/actions/workflows/defensa.yml) · [Workflow](.github/workflows/defensa.yml)

En la rama principal, GitHub Actions comprueba el kit y ejecuta pruebas defensivas programadas en Linux y Windows. Simula incidentes, pérdida de telemetría y recuperación con métricas ficticias de aplicaciones, identidades, bases de datos, equipos y nube. Cada ejecución publica un resumen y reportes HTML y JSON de práctica. Las mediciones privadas se procesan por separado.

Para reproducir los seis ciclos desde la raíz, usa `python -B -m defensa ci .local/mi-ensayo` con una carpeta de salida nueva. Abre el informe `.local/mi-ensayo/aula/incidente/informe.html`. El módulo funciona sin cambiar los expedientes existentes del aula.

## Práctica supervisada

Consola de práctica para que una pareja siga un lead ficticio, tome decisiones ante cambios de privilegios y verifique una corrección de privacidad. El instructor maneja una PC y puede separar cinco expedientes de grupo. [Análisis de los documentos](docs/ANALISIS.md) · [Curso y evaluación](docs/CURSO.md) · [Pruebas y evidencia](docs/TESTING.md) · [Mapa del proyecto](INDEX.md).

## Iniciar en Windows

Extrae la carpeta completa en una ubicación local con permiso de escritura. El único requisito para el aula es Python 3.11 o posterior con SQLite. Desde la carpeta que contiene este archivo, abre PowerShell y ejecuta

```powershell
python --version
python -B -m cyber huella
python -B -m cyber servir
```

Entra en [CyberCorp](http://127.0.0.1:8765/) desde esta misma PC. Si ya hay una instancia de esta aula, utiliza su dirección. Para terminar una sesión de trabajo guarda el expediente y pulsa Ctrl+C en la consola del servidor. El arranque manual no instala servicios. El equipo que aloja el aula debe estar bajo el control de White. Ninguna función necesita credenciales o acceso a Internet. No uses túneles ni compartas el puerto.

![Inicio de la consola](docs/evidencia/inicio.png)

## Primera práctica

1. White elige el espacio y pulsa **Abrir acta**. Escribe el objetivo y tres alias ficticios diferentes. El acta fija la huella de los programas y el material, la ventana, las exclusiones y el contacto de aula. Solo se simula la aprobación. Si aparecen datos reales, inestabilidad o una pérdida de señales, entra en **Acta de alcance**, pausa con motivo y confirma la estabilidad antes de reanudar.
2. En **Portal y CRM** ejecuta la prueba. Busca el identificador de correlación, las denegaciones, el acuse incierto, la confirmación única y la lectura del registro restaurado. [Criterios del flujo](docs/FLUJO.md).
3. En **Cambio de privilegios** White entrega tres rondas. Blue consulta los tickets y decide qué conservar, alertar o revisar. La referencia aparece después de clasificar las tres rondas. En **Casos y retest** prioriza la señal, propone severidad, registra los hechos y decide escalamiento y recuperación. El ticket es local. [Guía del instructor con respuestas](docs/PURPLE.md).
4. En **Auditoría de fuente** revisa el reparto y las tres unidades del ejemplo. En **Casos y retest** compara las líneas de H-01 y H-02, prueba la máscara en una copia y pide el dictamen de otra persona. Una devolución permite repetir. H-02 queda pendiente por falta de política efectiva.
5. Abre **Cobertura**. Imprime el resumen o exporta el JSON del último expediente y verifica su integridad. La bitácora usa UTC. **Archiva con motivo antes de abrir otra práctica**. La exportación web solo ofrece la sesión más reciente. Conserva la anterior antes de iniciar la siguiente. El respaldo de sede retiene el historial.

El resultado inicial es 0/13 hasta que se ejecutan las prácticas. Cada unidad tiene un dueño didáctico, un motivo y referencias a eventos. Un resultado parcial merece revisión. El número de unidades demostradas mide el guion local, aunque queden decisiones de seguimiento. Ningún indicador acredita producción. Cada repetición evaluada usa un expediente nuevo.

## Configuración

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

Usa la [guía de conservación](docs/DATA_RECOVERY.md). La exportación individual sirve para revisión. Para continuidad se necesita una copia SQLite de la sede. Los datos de trabajo están en `.local/` de manera predeterminada. No se borran al cerrar el navegador o archivar. White revisa al cierre qué conservar y durante cuánto tiempo. Cualquier plazo institucional debe acordarse por separado.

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

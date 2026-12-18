# Centro de operaciones local

La edición de práctica utiliza Python 3.11 o posterior y SQLite. Funciona en Windows y Linux. El panel HTML es una instantánea interactiva, sin llamadas a Internet. Ábrelo después de cada corte o recarga la página. Las nueve vistas permiten cambiar de corte, buscar y abrir el detalle de cada fila.

## Primer ejercicio

Desde la raíz de la copia de trabajo, ejecuta en PowerShell

```powershell
python -B -m centro simular incidente ejercicio-01
python -B -m centro simular sin_datos ejercicio-02
python -B -m centro simular normal ejercicio-03
python -B -m centro verificar .local/centro/aula/simulacion/informe.json
Start-Process .local/centro/aula/simulacion/panel.html
```

El primer ejercicio plantea 27 desviaciones de controles, diez de mesa y tres señales de Honeycomb. El segundo conserva esos casos y suspende el dictamen por falta de evidencia. Al recuperar la señal del tercero, quedan 40 expedientes para revisión. Elige un corte en la esquina superior derecha para comparar. En el último corte, Casos incorpora las decisiones humanas posteriores. Los cortes anteriores muestran el estado en el instante del análisis.

- [Controles](CONTROLES.md) relaciona las 27 reglas con las 13 unidades de la metodología. El panel permite abrir la muestra, el criterio, la decisión y el laboratorio.
- [Equipo](EQUIPO.md) describe los roles, límites y las diez mesas entre usuarios ficticios. [Consejo](CONSEJO.md) explica la consolidación de las tareas por puesto.
- [Honeycomb](HONEYCOMB.md) describe los tres sensores y los nueve diseños adicionales. [Tendencias](TENDENCIAS.md) cubre lagunas y patrones recurrentes.
- [Recuperación](RESPALDO_CENTRO.md) describe cómo conservar y verificar el diario. [Plan de adopción](../PLAN.md) separa las capacidades disponibles de las pendientes.

El registro SQLite de cada sede y origen es independiente del aula anterior y del piloto privado. Solo se escriben archivos en el directorio configurado. El panel resume hasta doce cortes de análisis. El diario conserva el historial. Cada entrada enlaza la huella de la anterior. La huella autocontenida sirve para detectar incoherencia local, sin autenticar al operador. Resguarda una copia independiente y el valor SHA-256.

## Gobierno de la práctica

White registra el alcance en el [acta](../Material-de-Arranque.md), usa alias ficticios y comprueba los objetivos de recuperación antes de comenzar. Las identidades son pedagógicas y se presupone una PC de confianza. El cierre exige un retest conforme, un operador distinto del autor y del revisor, y una referencia externa al acta.

```powershell
python -B -m centro pausar pausa-01 white acta-01
python -B -m centro reanudar permiso-01 white acta-02
python -B -m centro cerrar cierre-01 CT-01 responsable acta-03
python -B -m centro panel
```

Usa claves únicas por actividad. Repetir la misma petición con la misma versión devuelve el comprobante existente. Un cambio de contenido, configuración o versión exige otra clave. Si se interrumpe una exportación, regenera el panel antes de repetir acciones. La pausa impide iniciar ejercicios posteriores. La reanudación requiere comprobar la causa. El límite de consumo y la cobertura parcial de sensores provocan pausa del diario. La falta total de señal mantiene el estado sin datos.

## Modelo opcional

Los ejercicios usan reglas por defecto. Solo una selección explícita de tarea o puesto activa consultas a un modelo Ollama ya instalado en esta PC. El ejemplo usa un alias de modelo reemplazable en el TOML. El servicio debe ser local y estar bajo control del operador. No se instalan modelos ni se inicia Ollama.

```powershell
python -B -m centro simular incidente local-01 --ia CT-01
python -B -m centro simular incidente local-02 --consejo ciso
```

La clasificación recibe una tarea sintética con su estado, rol y turno. La comparación con una regla conocida limita los dictámenes a registrar, escalar o abstenerse. Una discrepancia se presenta para revisión. En Evidencia se conservan el digest de modelo, la huella de la instrucción, la huella de cada solicitud y el resultado acotado. Ambos turnos pueden compartir sesgos del modelo. Los puestos son representaciones lógicas, sin procesos autónomos residentes ni autoridad para cambiar infraestructura.

## Orígenes y configuración

Copia [centro.toml](../config/centro.toml) o [centro-ensayo.toml](../config/centro-ensayo.toml). Cada clave es obligatoria. Las rutas relativas parten de la carpeta del TOML. Conserva configuraciones privadas fuera del repositorio. No uses la misma carpeta para distintas instalaciones.

| Campo | Contrato |
|---|---|
| sede | 1 a 32 caracteres ASCII en minúsculas, números y guiones. Comienza por letra o número |
| datos | Directorio local privado y escribible |
| modo | simulacion, loopback o agregados |
| presupuesto | 1 a mil millones de unidades ficticias por lote, una por solicitud |
| limite_tareas | 1 a 49 tareas por ronda. Los excedentes se abstienen |
| max_bytes | 1024 a 1048576 bytes por lote o respuesta de modelo |
| timeout_segundos | 1 a 120 segundos para espera de SQLite y presupuesto de consulta |
| puerto_local | 1024 a 65535 para el modelo en loopback |
| modelo | Alias local con etiqueta de versión. No se admiten nombres de nube |
| max_consultas | 2 a 98 como techo del adaptador. La interfaz solicita una pareja de dictámenes por corte |

Para practicar con HTTP usa una copia de configuración con modo `loopback`. Ejemplo con un archivo guardado en la misma carpeta de configuración.

```powershell
python -B -m centro --config config/loopback.privado.toml observar ventana-01 --puerto 8872 --segundos 60 --maximo 12
```

Visita desde esta PC las rutas /portal, /saas y /api de la dirección impresa. Las tres respuestas fijas comparten un puerto. La respuesta del SaaS es una denegación de práctica. Una ventana termina al consumir su cupo, alcanzar el límite de tiempo o cambiar la hora UTC. El sensor solo escucha en 127.0.0.1 y se cierra al terminar. No uses túneles, exposición pública ni datos reales. La clasificación por respuesta es didáctica.

Para analizar un archivo local ya saneado usa el modo `agregados` y el contrato de [Honeycomb](HONEYCOMB.md). Solo se admite un arreglo JSON de agregados por hora UTC sin metadatos adicionales. Si ya existe una ventana en el diario, la siguiente debe ser posterior y sin solapamiento. Las importaciones se presentan como fuente sin autenticar. No se envían al modelo ni se incluyen en la CI pública.

```powershell
python -B -m centro --config config/datos.privado.toml importar entradas/lote.json lote-01
```

## Verificación de entrega

```powershell
python -B -m unittest discover -s tests -v
python -B -m centro ci .local/verificacion-nueva
```

El destino debe ser nuevo. CI ejecuta dos configuraciones, comprueba el incidente, la falta de señal y el retest. En ensayo se espera además una pausa por presupuesto. El workflow solo adjunta los informes sintéticos. Para la comprobación visual adicional usa Node con Playwright y Chrome disponibles y ejecuta `node tests/centro.cjs .local/verificacion-nueva/aula/simulacion/panel.html .local/captura.png`.

# Respaldo y recuperación del centro

La copia contiene el diario SQLite de una sola sede y un solo modo, incluidos cortes, pausas y decisiones. El panel exportado y la configuración se conservan por separado. Guarda el archivo en almacenamiento local con acceso restringido. Custodia la huella SHA-256 en un registro independiente y confiable. Quien pueda sustituir ambos también podría falsificar la referencia.

## Ensayo en otra carpeta

Para usar la CLI, prepara una copia de `config/centro.toml` en un archivo nuevo `config/recuperar-centro.privado.toml` con una raíz de datos diferente y vacía. Mantén la sede y el modo originales. Desde PowerShell, en la raíz del proyecto y con un diario ya creado, ejecuta lo siguiente.

```powershell
$huella = python -B -m centro --config config/centro.toml respaldar .local/copias/corte-01.sqlite3
if ($LASTEXITCODE -ne 0) { throw "Respaldo fallido" }
$huella
python -B -m centro --config config/recuperar-centro.privado.toml restaurar .local/copias/corte-01.sqlite3 $huella
```

## Uso de la API

Desde la raíz del proyecto, abre Python 3.11 o superior. El ejemplo presupone un diario existente con la configuración predeterminada. Elige nombres nuevos en cada ensayo. Usa una carpeta local privada en un volumen que admita enlaces físicos, como NTFS.

```python
from dataclasses import replace
from pathlib import Path
from centro.config import cargar
from centro.respaldo import respaldar, restaurar

actual = cargar()
copia = Path(".local/copias/ensayo-01.sqlite3")
huella = respaldar(actual, copia)
print(huella)

ensayo = replace(actual, datos=Path(".local/recuperacion-01").absolute())
recuperada = restaurar(ensayo, copia, huella)
assert recuperada == huella
print(ensayo.base)
```

Para recuperar en otra sesión utiliza la huella que conservaste al respaldar. Cambia únicamente la raíz de datos. La ruta final es `<datos>/<sede>/<modo>/centro.sqlite3`. El directorio del modo debe estar vacío o no existir. Evita abrir el destino con otros procesos durante la recuperación. Comprueba el último corte y la pausa antes de continuar. Mantén intactos el original y el respaldo para poder regresar a ellos.

## Qué se comprueba

1. La API de respaldo de SQLite toma una instantánea de datos confirmados. El plazo de copia usa `timeout_segundos`. El respaldo no crea un diario faltante.
2. Al recuperar se copia primero el archivo a un área temporal privada y se comprueba la huella sobre esos bytes. Se valida el esquema y la versión contra un diario nuevo desechable, se ejecuta `PRAGMA integrity_check` y se verifican sede, modo y cadena completa del historial.
3. El archivo sincronizado se publica mediante un enlace físico exclusivo. Si el nombre ya existe, la operación falla sin reemplazarlo. Ante una interrupción verifica si el archivo final llegó a publicarse y compara su huella antes de decidir cómo continuar. Una carpeta temporal puede quedar tras un cierre abrupto.

Solo utiliza discos locales. Se rechazan rutas UNC, enlaces simbólicos y unidades de red mapeadas en Windows. En otros sistemas verifica que el volumen sea local. La recuperación no migra versiones ni prueba la resistencia frente a fallas del dispositivo.

Ejecuta `python -B -m unittest tests.test_respaldo_centro -v` para reproducir los casos de escritura pendiente, recuperación de la pausa, huella incorrecta, alteración interna, incompatibilidad, destino ocupado, interrupción y competencia al publicar.

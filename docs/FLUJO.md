# Portal de leads y recuperación

La práctica sigue el [recorrido de referencia](../Guia-Final-Red-Blue-Purple.md#parte-ii-05). Usa Python 3.11 o posterior con SQLite y la biblioteca estándar. Ejecuta desde la raíz del proyecto.

```powershell
python -m unittest discover -s tests -p test_flujo.py
python -c "import json; from cyber.flujo import ejecutar; print(json.dumps(ejecutar('curso-a'), ensure_ascii=False, indent=2))"
```

El único parámetro de `ejecutar` es un espacio ficticio de 1 a 32 letras ASCII, dígitos, guiones o guiones bajos. El sistema anfitrión puede restringirlo a sus grupos configurados. El espacio determina el tenant, el receptor simulado y la identidad del entorno. Las rutas se generan dentro de un directorio temporal por ejecución. Todas las bases se cierran y se eliminan al salir. El comando directo devuelve el informe por consola. El sistema anfitrión puede incorporarlo al expediente.

## Revisión en equipo

1. Infraestructura comprueba el dominio reservado, el origen, la revisión y la huella en `detalle.configuracion`. Las pruebas WEB-01 y CLD-01 distinguen cambios de destino, vigencia, cifrado, identidad, red y rol. CI-01 compara autor, revisor, identidad de entrega y huellas de versión y retorno. DEP-01 exige que el inventario de componentes (SBOM) corresponda al lock y al digest antes de cotejar avisos por versión exacta.
2. QA sigue `detalle.correlacion` en `detalle.auditoria`. El alta acepta exclusivamente un correo ficticio y consentimiento afirmativo. La clave de repetición pertenece al tenant. WEB-02 y API-01 verifican el panel del operador, el acceso denegado desde otra cuenta, la revocación y la caducidad a los 900 segundos del reloj simulado.
3. El equipo de IA comprueba los eventos `tool`. AI-01 solo permite al analista obtener un agregado del propio espacio. El servidor limita la salida a un resultado y rechaza escritura, campos extra, ámbitos ajenos y sesiones caducadas. Se ensaya una frontera de autorización determinista, sin invocar modelos ni conectores.
4. Integraciones verifica en `detalle.crm` un envío aceptado y un recibo. INT-01 reserva en SQLite antes de enviar. Una indisponibilidad previa a la aceptación deja la solicitud pendiente. Tras perder el acuse, el estado incierto bloquea envíos incluso después de reabrir la base. Solo la consulta de un recibo coincidente permite confirmar. Si falta o difiere, el responsable debe revisar la recepción sin repetirla.
5. Continuidad revisa `detalle.recuperacion`. REC-01 registra el corte UTC y SHA-256 de la copia. Rechaza una copia truncada, restaura la válida en una base nueva, ejecuta `PRAGMA integrity_check` y lee el lead confirmado con una sesión del dueño. El reloj monotónico mide la duración hasta verificar esa lectura y la antigüedad desde el inicio de la copia hasta el inicio de la restauración. Los objetivos didácticos son 30 s de RTO y 60 s de RPO. El ejercicio recupera un registro y no introduce escrituras posteriores al corte. La antigüedad expresa la ventana potencial de pérdida.
6. Privacidad verifica DATA-01. El contacto ficticio se trata como dato restringido. Al día 30 del reloj simulado se elimina lógicamente el correo de los registros confirmados y permanece la clave para deduplicar. Los pendientes o inciertos requieren revisión. La auditoría conserva rol, acción, correlación y resultado. Esta prueba no acredita borrado físico ni define la conservación del expediente externo.

El revisor compara `esperado` y `observado` en cada prueba. Un rechazo previsto con `ok=true` acredita el control negativo. Si falla una prueba, conservar la evidencia, revisar el paso afectado y repetir en un espacio de práctica. Para reproducir los límites, [las pruebas](../tests/test_flujo.py) incluyen dos espacios, dos conexiones concurrentes, un recibo incompatible, un destino ocupado y objetivos de recuperación imposibles.

## Alcance de la evidencia

El panel es una función local y el emisor de sesiones es un doble de confianza. Las configuraciones, el artefacto de CI, los avisos, el CRM y los perfiles son ficticios. La persistencia, concurrencia, copia y recuperación se ejecutan con SQLite local. La huella del artefacto de práctica identifica un manifiesto sintético. La revisión del código real corresponde al expediente anfitrión. Quedan fuera DNS y TLS efectivos, navegador, autenticación real, nube, canal CI, despliegue, reversión operativa, SIEM y restauración de producción. El ejercicio Purple utiliza señales propias del kit.

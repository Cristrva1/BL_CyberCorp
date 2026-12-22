# Mapa de lectura

| Necesidad | Fuente principal |
|---|---|
| Empezar, configurar o resolver un fallo | [README](README.md) |
| Verificar controles de forma periódica | [Defensa continua](docs/DEFENSA.md) · [Workflow](.github/workflows/defensa.yml) · [Política](defensa/politica.py) · [Motor](defensa/motor.py) |
| Alcance y criterios verificables | [Contrato](PROJECT.md) · [Decisiones](HUMAN_DECISIONS.md) · [Plan único](PLAN.md) |
| Localizar los 48 originales y sus diferencias | [Kit original](LEEME.md) · [Manifiesto](docs/inventario-original.json) · [Análisis](docs/ANALISIS.md) |
| Preparar la formación y el despliegue organizacional | [Curso y 90 días](docs/CURSO.md) · [Plantillas](operacion/Plantillas.md) |
| Examinar los laboratorios | [Portal y CRM](docs/FLUJO.md) · [Purple y auditoría](docs/PURPLE.md) |
| Verificar entrega o recuperar datos | [Pruebas](docs/TESTING.md) · [Respaldo](docs/DATA_RECOVERY.md) |
| Arranque y persistencia | [CLI](cyber/__main__.py) · [Configuración y SQLite](cyber/base.py) · [Servidor](cyber/servidor.py) |
| Revisar reglas, estados y evidencia | [Expediente](cyber/practica.py) · [Flujo](cyber/flujo.py) · [Purple](cyber/purple.py) · [Índice Blue](cyber/blue.py) · [Auditoría](cyber/auditoria.py) |
| Interfaz y pruebas | [HTML](web/index.html) · [Controlador](web/app.js) · [Estilos](web/app.css) · [Pruebas](tests/) |
| Planificar la capa Red ofensiva autorizada | [Plan Red](docs/red/PLAN.md) · [Arquitectura](docs/red/ARQUITECTURA.md) · [Agentes](docs/red/AGENTES.md) · [Módulos](docs/red/MODULOS.md) |
| Ejecutar y probar la capa Red de práctica | [Guardián](red/alcance.py) · [Modelo](red/modelo.py) · [Motor](red/nucleo/ejecutor.py) · [Registro](red/nucleo/registro.py) · [Configuración](config/red.toml.example) · [Uso](docs/red/README.md) |

Los archivos originales siguen en las rutas de distribución. El manifiesto y las reglas de la aplicación fijan la edición del material de práctica. El servidor sirve la interfaz y los resultados permitidos. No expone el árbol de archivos.

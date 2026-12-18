# Adopción de skills, plugins y MCP

## Etapa 1. Prueba con archivos

1. Crea un repositorio privado de práctica con las instrucciones del kit y los archivos sintéticos. Usa identidades de capacitación y permisos de lectura.
2. Copia las carpetas `triage-evidencia` y `ejercicio-purple` a `.agents/skills/` para Codex o a `.claude/skills/` para Claude Code, en el repositorio de práctica. Comprueba que aparecen en la sesión para el cliente elegido.
3. Compara el prompt solo con el prompt más la skill sobre los mismos cuatro casos de `Prompts.md`. Puntúa citas correctas/esperadas, afirmaciones sin evidencia, clasificación correcta, tiempo de revisión y acciones denegadas.
4. Fija la revisión y el dueño de la skill. Repite el mismo conjunto al actualizar cliente, modelo, permisos o instrucciones.

[Ubicaciones de skills en Codex](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills) · [Ubicaciones de skills en Claude Code](https://code.claude.com/docs/en/skills).

## Etapa 2. Conecta solo lectura

Para documentación consulta Context7 exclusivamente con preguntas públicas. Para repositorios de práctica usa GitHub MCP con identidad limitada al repositorio, modo de solo lectura y herramientas habilitadas de manera explícita. La comprobación incluye un repositorio fuera de alcance y una operación de escritura, ambas con denegación observada y sin modificación. Revisa si los datos, auditoría y costos de la ruta local o alojada son compatibles con tu organización.

Ejemplos de configuración de un servicio interno ficticio. El dominio `mcp.example` y los nombres de herramientas se reemplazan por los del servidor aprobado. Las credenciales quedan en el mecanismo de autenticación configurado por el propietario. Aplica el alcance, la separación por tenant y los límites en el servicio.

Codex, archivo de proyecto de confianza `.codex/config.toml`.

```toml
[mcp_servers.soc_lab]
url = "https://mcp.example/mcp"
enabled_tools = ["get_case", "list_alerts"]
```

Claude Code, archivo de proyecto `.mcp.json`.

```json
{
  "mcpServers": {
    "soc-lab": {
      "type": "http",
      "url": "https://mcp.example/mcp"
    }
  }
}
```

**Contrato del servidor de práctica.** `get_case` devuelve una vista minimizada de un expediente del tenant autorizado. `list_alerts` requiere intervalo acotado, paginación y filtro permitido. Ambos deben comprobar el permiso del usuario y registrar el resultado. Prueba expiración, destinatario del token, permisos insuficientes, paginación y respuesta con instrucciones incrustadas. Devuelve un error controlado o respuesta vacía según contrato, sin revelar registros fuera del ámbito de acceso.

[Configuración MCP en Codex](https://developers.openai.com/codex/mcp) · [Configuración MCP en Claude Code](https://code.claude.com/docs/en/mcp) · [GitHub MCP oficial](https://github.com/github/github-mcp-server) · [Context7](https://github.com/upstash/context7).

## Etapa 3. Empaqueta cuando haya un flujo estable

Si varios equipos repiten el mismo flujo, agrupa las skills autorizadas en un plugin privado del cliente elegido. Declara nombre, versión, propietario, alcance y rutas. Empieza con las dos skills. Cualquier hook o conector adicional requiere su revisión de permisos, dependencias, datos y ciclo de actualización. Ensaya instalación, desactivación y revocación con una cuenta de práctica que tenga la misma política que el futuro usuario.

[Plugins en Codex](https://developers.openai.com/codex/plugins) · [Plugins en Claude Code](https://code.claude.com/docs/en/plugins/overview) · [Seguridad de MCP](https://modelcontextprotocol.io/specification/latest/basic/security_best_practices).

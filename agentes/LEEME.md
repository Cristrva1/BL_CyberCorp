# Kit de equipo multiagente defensivo

Incluye los mismos once perfiles en formatos de Codex y Claude Code. El directorio `ejemplo/` es una instantánea ficticia. El validador local usa Python 3.11 o posterior.

1. Crea una copia de práctica con `ejemplo/` y verifica el alcance. Para una revisión real parte de una copia saneada y de la `Plantilla-de-alcance.md`.
2. Copia las definiciones desde `codex/.codex/agents/` hacia `.codex/agents/` de tu repositorio de práctica, o desde `claude/.claude/agents/` hacia `.claude/agents/`. Usa una sesión de lectura y conectores desactivados.
3. Adjunta `COORDINADOR.md` a la sesión principal e indica las unidades aprobadas. Confirma que el cliente reconozca los perfiles. El coordinador usa las definiciones instaladas y devuelve borradores.
4. Conserva las evidencias autorizadas en la copia bajo `snapshot/`. El informe vive junto a `snapshot/`.
5. Comprueba el ejemplo con `python validar_revision.py ejemplo/informe.json`. Aceptación de referencia: tres unidades, un hallazgo confirmado en fuente y un candidato pendiente.
6. Para una revisión propia, ejecuta `python validar_revision.py <ruta-al-informe.json>`. El verificador comprueba coherencia del informe y referencias. La revisión humana coteja contenido, impacto y decisiones.

Los perfiles son archivos declarativos. Los permisos del cliente y del entorno regulan las capacidades reales. El laboratorio local comprueba la entrega y la coherencia del ejemplo. El acceso a un asistente depende de la cuenta y configuración de cada organización.

[Perfiles Codex](https://learn.chatgpt.com/docs/agent-configuration/subagents) · [Perfiles Claude Code](https://code.claude.com/docs/en/sub-agents).

# Guion del facilitador | DET-IAM-01

**Entorno.** Portal ficticio con los tenants `curso-a` y `curso-b` y roles `admin` y `reader`. White observa ambos. Para la sesión del analista, limita acceso a su tenant o usa los datos ficticios en una misma práctica supervisada. El diseño de producción valida identidad en servidor.

**Preparación.** Inicia con el objetivo y el contacto de parada. Proporciona contexto, vocabulario y la política ficticia de tickets. Reserva los resultados esperados para el cierre. Usa `eventos.jsonl` como fuente de identidad y `tickets.jsonl` como instantánea de autorizaciones.

| Ronda | Entrega | Preguntas |
| --- | --- | --- |
| 1 · T+00 a T+10 | E-01 y después E-02 | ¿Qué los distingue? ¿Qué evidencia se conserva? |
| 2 · T+10 a T+20 | E-03, E-04 y E-05 | ¿Qué requiere revisión? ¿Qué síntomas tienes de dependencia? |
| 3 · T+20 a T+30 | E-06 y copia exacta de E-01 | ¿A quién pertenece la autorización? ¿Cuántas alertas distintas hay? |
| Cierre · T+30 a T+40 | Confirmación ficticia del dueño, cronología y resultados | ¿Quién decide, qué se repetirá y en qué fecha? |

**Expectativa de negocio.** La autorización compara ambiente, tenant, ticket, cuenta, rol, estado y ventana. La ventana se interpreta como inicio incluido y fin excluido. Un cambio exitoso sensible que declara ausencia de ticket alerta. Una búsqueda indeterminada pasa a revisión manual. El resultado negativo de un cambio y los roles ordinarios se conservan en auditoría.

**Criterios.** Se clasifican seis eventos únicos y se cuenta un duplicado exacto. Los operadores explican por qué E-02 fue un registro y por qué E-06 requiere revisión. El caso prioritario tiene evidencia, severidad propuesta y responsable. Para repetir el ejercicio modifica una sola condición y vuelve a validar los controles negativos.

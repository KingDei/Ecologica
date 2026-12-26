# 01 · Descubrimiento y ficha de requerimiento

## Entrevista inicial simulada
**Petición ficticia:** «Queremos que los estudiantes puedan hacer solicitudes en la web y que administración las atienda».

| Pregunta de aclaración | Respuesta simulada | Decisión / requisito |
|---|---|---|
| ¿Qué problema afecta más al equipo? | Se pierden mensajes y no hay trazabilidad. | REQ-01, REQ-03 |
| ¿Qué categorías se aceptan? | Horarios, cupos y certificados; confirmar catálogo con administración. | REQ-01; supuesto A-01 |
| ¿Qué necesitan consultar los estudiantes? | Solo el estado por código, sin mostrar información de terceros. | REQ-02 |
| ¿Qué estados y quién puede modificarlos? | Recibida, En proceso, Cerrada; exclusivamente el equipo administrativo autorizado. | REQ-03; precisar seguridad antes de implementación |
| ¿Qué indicador se requiere? | Cantidad por estado y total semanal. Falta ejemplo final del reporte. | REQ-04; incidencia I-01 |
| ¿Desean exportar datos? | CSV agregado, sin detalles de estudiantes. Se decidirá para fase 2. | REQ-05; CR-01 |
| ¿Incluye pagos o WhatsApp? | No en primera versión. | CR-02; fuera de alcance |

## Plantilla reusable de ficha
- ID, título, fecha y versión.
- Interlocutor/rol (no ingresar correo, nombre sensible o datos reales en una rama pública).
- Problema, objetivo y valor esperado.
- Descripción funcional y flujo alterno.
- Dependencias, prioridad MoSCoW, estimación preliminar y responsable.
- Historia de usuario y criterios Given/When/Then observables.
- Datos, seguridad y privacidad; no funcionales a discutir.
- Estado (borrador → en aclaración → listo para desarrollo → implementado → aceptado).
- Evidencia de aprobación con fecha; excepciones, preguntas abiertas y responsable.

## Ejemplo llenado (simulado)
**REQ-01 v1.0:** Registrar solicitud. Administración detecta mensajes perdidos; la persona ficticia elige categoría y escribe descripción 10–250 caracteres. Sin campos obligatorios, no se crea registro; entrada válida genera código único y estado Recibida. Prioridad Must, estimación 3 puntos, responsable Desarrollo. Pregunta pendiente: aprobación de categorías, control de abuso/validación de datos; no se confirma fecha de entrega. Véanse AC-01A y AC-01B en JSON.

## Revisión antes de traspasar
- [x] Problema, beneficio, fuente, alcance, dependencias y criterios documentados en el ejemplo.
- [ ] Validación del catálogo y seguridad con cliente y desarrollo reales.
- [ ] Confirmar tratamiento de datos, acceso, autenticación, tiempos de conservación y restricciones aplicables.
- [ ] Estimación técnica definitiva y aprobación real.
- [ ] Criterios de salida y evidencia UAT.

No se recopilaron datos reales. Las casillas no completadas son condiciones de handoff/implementación reales, no errores de la simulación.
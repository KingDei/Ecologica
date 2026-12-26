# Plan funcional y matriz de trazabilidad

## Sprint de práctica
Historia HU-01: como agente de soporte quiero registrar, priorizar y cerrar incidencias sin duplicar solicitudes abiertas para mantener una cola confiable.

**Criterios de aceptación (AC)**

| AC | Criterio observable |
|---|---|
| AC-01 | Asunto válido y prioridad baja/media/alta generan un ticket abierto (HTTP 201) visible en la lista (200). |
| AC-02 | Asunto de 3–80 caracteres tras recortar espacios; prioridad inválida o asunto fuera de rango devuelve 400 sin insertar registros. |
| AC-03 | Duplicado del mismo asunto abierto ignorando mayúsculas y espacios exteriores devuelve 409 y no modifica la cola. |
| AC-04 | Cerrar un ticket existente devuelve 200 y actualiza estado; cerrar de nuevo devuelve 409. Un asunto cerrado admite nuevo ticket. |
| AC-05 | Cerrar ID inexistente devuelve 404. |
| AC-06 | Entrada con marcas HTML se presenta como texto literal y la lista sobrevive a recarga mientras está activo el servidor. |

## Casos funcionales
Precondición: servidor local activo sin tickets. Para repetir aisladamente, reiniciar servidor o ejecutar unittest (crea uno nuevo por caso). Prioridad P1 alta; P2 media.

| ID | AC | Pasos/datos | Resultado esperado | Automatización | Prioridad |
|---|---|---|---|---|---|
| CP-01 | AC-01 | Crear "Caso sintético", alta; listar | 201, abierto; 200 contiene ticket | API01 / UI01 | P1 |
| CP-02 | AC-02 | Enviar vacío, espacios, 2, 81 caracteres y número; luego 3 y 80 caracteres | 400 para inválidos; 201 para válidos | API02 / UI02 | P1 |
| CP-03 | AC-02 | Prioridad urgente vía POST | 400, lista vacía | API03 | P1 |
| CP-04 | AC-03 | Crear "Consulta de ejemplo"; repetir con espacios y mayúsculas | 409, exactamente 1 ticket | API04 / UI03 | P1 |
| CP-05 | AC-04 | Crear, cerrar, repetir cierre, crear mismo asunto | 200 cerrado; 409; nuevo 201 | API05 / UI01 | P1 |
| CP-06 | AC-05 | PATCH ID 99 inexistente | 404 sin cambios | API06 | P2 |
| CP-07 | AC-06 | Crear asunto "<b>Ejemplo</b>"; recargar página | Texto literal sin nodo b; ticket visible | UI04 | P2 |
| CP-08 | AC-03 | Activar fixture de defecto; repetir CP-04 | Evidenciar violación: segundo 201 y dos tickets (no aceptación) | DEF01 | P1 |

## Ejecución manual
1. Abrir localhost, revisar que la lista está vacía.
2. Ejecutar CP-01, CP-04 y CP-05 en interfaz mediante el formulario y botón Cerrar; capturar resultado esperado/observado.
3. En cada sesión limpia probar CP-02 y CP-07; para casos API usar unittest o solicitudes HTTP directas.
4. Registrar estado real No ejecutado / Aprobado / Fallido / Bloqueado, entorno, fecha, evidencia y defecto relacionado. No marcar pruebas manuales como ejecutadas automáticamente.

## Flujo ágil / SDLC
Refinamiento: acordar HU-01 y AC. Planificación: priorizar AC-01 a AC-04 por impacto. Desarrollo: entregar funcionalidad local y probar contratos. Verificación: ejecutar suite y prueba exploratoria; documentar defectos con pasos reproducibles y alcance. Retest: comparar fixture defectuoso con versión normal. Cierre del sprint: revisión de evidencia, retrospectiva sobre brechas y autorización de entrega. Definition of Done propuesta: AC trazados, CI verde, defecto de alta severidad sin reproducirse en variante normal, documentación reproducible. No representa un sprint empresarial real.

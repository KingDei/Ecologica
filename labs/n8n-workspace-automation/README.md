# n8n Workspace Automation Lab

Proyecto asistido por IA para practicar automatización en n8n, con datos sintéticos de solicitudes. No usa credenciales, cuentas Google, ni realiza envíos o escrituras en sistemas reales. No equivale a experiencia laboral.

## Ejecutar
Abrir un n8n local aislado con la versión de la etiqueta `1.123.0` (contenedor oficial). Importar `workflow.json` mediante Import from File; ejecutar Manual Trigger. El flujo emite dos filas de ejemplo para Google Sheets, un borrador no enviado para Gmail y tres resultados de control de errores (duplicado, conflicto e inválido) por lote. Importar `webhook.json` para la ruta Webhook POST synthetic-workspace. En una instancia de prueba local, pulsar Listen for test event y enviar únicamente un payload ficticio a la URL de test que indica la interfaz. Ejemplo JSON:
```json
[{"id":"x","subject":"Synthetic request","priority":"urgent"}]
```
El flujo devuelve estructuras JSON; no se conecta a Google. Deduplicación **dentro de un lote**, no entre ejecuciones. No activar en servidores públicos: webhook sin autenticación y sin persistencia.

## Integración Google Workspace propuesta (blueprint manual)
En tenant autorizado de prueba, añadir un nodo Google Sheets Append or Update Row con ID único y mapeo id/subject/priority/state. Para garantizar idempotencia entre ejecuciones, usar un almacén transaccional con restricción única antes de la escritura; no suponer que una búsqueda previa es atómica. Añadir el nodo Gmail Create Draft y revisión humana explícita, nunca Send. Separar filas/drafts/errors con nodos Split Out y routing y ejecutar cada efecto sólo tras comprobar estado. El credential OAuth se configura en la interfaz de n8n y debe tener permisos mínimos. Nunca exportarlo o incluirlo en Git.
Validar primero duplicados, fallos HTTP 429/503, permisos 401/403 y timeouts; aplicar backoff limitado y registrar errores sin datos personales. Sólo repetir efectos después de verificar que no se ejecutaron o que son idempotentes. Esta integración manual no fue probada con Google.

## Pruebas y CI
`node --test test.mjs` ejecuta literalmente el JavaScript de los Code nodes contra entradas sintéticas. CI realiza además importación y ejecución del flujo manual con el runtime oficial de n8n mediante Docker. El webhook sólo se valida por igualdad del código de transformación; no se afirma haber probado su endpoint HTTP.
Referencia: https://docs.n8n.io/hosting/cli-commands/

## Revisión personal
Eduardo: ejecutar el flujo manual en n8n, revisar las salidas y el historial; importar el webhook, enviar el ejemplo local y verificar la salida. Proponer un escenario negativo y añadir una prueba, explicar idempotencia y permisos. Registrar su propio commit y resultado después. No afirmar integración Google productiva ni atribuirse como experiencia independiente un laboratorio aún no revisado.

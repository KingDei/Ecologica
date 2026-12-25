# Automation Support Lab · Power Automate

Laboratorio de portafolio asistido por IA con datos ficticios. La parte ejecutable utiliza Python y CSV (simula una tabla Excel de Microsoft 365). Los diseños Cloud y Desktop son **blueprints de configuración manual**, no paquetes importables ni flujos desplegados. No se probó en un tenant Microsoft ni se conectó un servicio externo. No acredita experiencia laboral ni certificación Power Platform.

## Ejecución real (Python 3.11+)
```sh
python monitor.py demo
python -m unittest -v
```
La demostración usa un reloj controlado y un archivo CSV de ejemplo, genera incidencias, aplica límites de reintento con espera exponencial, escala por SLA, deduplica eventos y simula recuperación.

## Blueprint manual · Power Automate Cloud
1. Crear una tabla **FlowRuns** en un Excel ficticio en OneDrive/SharePoint con EventId, RunId, Status, ErrorClass. Configurar columnas como texto y acceso restringido.
2. Crear flujo programado Recurrence (cada 5 minutos en un entorno de prueba). Conector Excel Online (Business), List rows present in a table, filtrar registros pendientes y ordenar. Evitar concurrencia en la ejecución inicial; controlar paginación y límites del conector. No usar filas de usuario reales.
3. Para cada fila, obtener un registro de procesamiento por EventId en una lista SharePoint de laboratorio con valor único. Crear estado pendiente sólo si no existe. El patrón durable evita duplicados; la atomicidad y carreras deben probarse en un tenant.
4. Usar un Scope Try y Scope Catch con Configure run after (has failed, timed out). Registrar código de error y RunId en el historial; no guardar contenido sensible. Para errores transitorios 429/503, reintento acotado; para errores permanentes o SLA vencido, escalar a revisión humana. La expresión de fecha usa utcNow() y addMinutes(); no confundir UTC con hora local.
5. Crear ticket en una lista de ensayo (no correo/productivo). Definir una clave única y actualizar la fila tras confirmar éxito. Registrar que se agotó el plazo si fallan las dependencias. Antes de activar, probar escenarios nominales y negativos, permisos y concurrencia.
6. Validación manual: dos eventos iguales, evento con RunId distinto, 429 recuperable, timeout, 401 permanente y vencimiento del SLA. Revisar el historial del flujo y verificar que ningún ticket duplicado se cree.

## Blueprint manual · Power Automate Desktop
- Abrir un archivo Excel ficticio con Launch Excel; Read from Excel worksheet extrae las filas; For each recorre la tabla; If valida columnas obligatorias.
- Para cada fila BDD/CSV local, procesar sin datos sensibles. Configurar On block error para registrar error controlado; cerrar Excel incluso si ocurre un error. Mantener la interacción de UI de escritorio separada de las decisiones de negocio.
- Una alternativa usa acciones de archivo para CSV. Documentar versión de interfaz y selectores, tiempos de espera y condición de finalización; no afirmar que funciona hasta ejecutar en Windows con PAD y el conector disponible.
- Escalar los fallos a revisión. Nunca reintentar automáticamente una escritura cuya idempotencia no fue comprobada.

## Runbook
1. Detectar: RunId, entorno, timestamp UTC, error. Revisar el historial del flujo y el Scope Catch fallido.
2. Clasificar: red, 429 o 503 → transitorio; permisos, credenciales o esquema inválido → permanente. No registrar ni pedir credenciales en texto.
3. Mitigar: observar límite de reintentos y SLA. Si transitorio, reintentar con backoff; si permanente o SLA vencido, asignar ticket a revisión. Confirmar aprobación y deduplicación antes de repetir efectos.
4. Verificar: corroborar recuperado/escala y la evidencia del historial; actualizar ticket. No cerrar sin señal de recuperación.
5. Comunicar: incluir impacto observado, acciones y riesgo residual; especificar que los datos son ficticios.

## Revisión personal
Reproducir la demo y explicar cada transición. Añadir un caso de error y su prueba. Si Eduardo dispone de un tenant de prueba autorizado, configurar el blueprint manual y verificar las hipótesis; registrar resultados y versiones en un commit propio. No incluir capturas con datos privados.

## Límites
Sin cuentas Microsoft, Excel real, ejecución PAD/Cloud, integración productiva, autenticación de Microsoft 365, notificaciones reales ni certificación Power Platform. SLA y tickets viven en memoria; CSV es sustituto de entrada; no hay garantía de concurrencia o durabilidad.

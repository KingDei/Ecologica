# ClínicaFlow AI · Demo

Demo de portafolio asistida por IA para una clínica completamente ficticia. Interfaz responsive, atención administrativa guiada, agenda con prevención SQLite de doble reserva, cola humana y dashboard de solicitudes/tiempo de procesamiento del servidor. El asistente usa intenciones predefinidas, **no un LLM ni WhatsApp real**. No acepta texto libre ni datos personales o clínicos; no brinda diagnóstico, tratamiento ni recomendaciones médicas. La derivación se registra en una cola local ficticia, no envía mensajes externos.

## Probar
```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --host 127.0.0.1 --port 8000
```
Abre http://127.0.0.1:8000. API Swagger en /docs. Pulsa Horario, Consulta médica, Resolver y Confirmar cita ficticia. El archivo demo.sqlite se crea localmente. No se solicitan nombres/teléfonos. Las fechas disponibles son días hábiles en las próximas dos semanas; el horario es ilustrativo. Métrica media = tiempo de procesamiento de solicitudes exitosas, no tiempo de respuesta humana.

## Docker
```sh
docker build -t clinicaflow-demo .
docker run --rm -p 127.0.0.1:8000:8000 -v clinicaflow-demo:/data clinicaflow-demo
```
Sin autenticación; no publicar en redes externas. El volumen mantiene la demo. No apto para uso clínico.

## Verificación
```sh
pytest -q
pip install playwright==1.51.0
python -m playwright install chromium
python e2e.py
```
CI prueba API, SQL, persistencia, prevención doble reserva, rechazo de campos extra, derivación humana y experiencia real con Chromium móvil.

## Integración futura (no implementada)
- WhatsApp Business Cloud API: webhook autenticado con verificación de firma, idempotencia de message ID y permisos mínimos. Canal habilitado sólo con consentimiento y autorización.
- n8n / OpenClaw: orquestador externo recibe sólo eventos administrativos permitidos, herramientas separadas para disponibilidad y reserva, revisión humana, gestión de error/reintentos. Evitar compartir secretos. Prohibir cualquier instrucción clínica.
- Para clínica real: autenticación/RBAC, cifrado, trazabilidad, gestión de citas con capacidad/horarios por profesional, seguridad, contratos y cumplimiento Ley 1581, protección de datos y protocolos humanos verificados. No recopilar datos reales sin evaluación y habilitación.
- No monetización ni despliegue comercial realizado. La demo permite validar un piloto administrativo, pero no acredita resultados comerciales ni tiempo de empleo.

## Ejercicio de revisión
Eduardo puede reproducir la demo, revisar el esquema SQL y la restricción UNIQUE, agregar una intención administrativa y una prueba, y registrar su contribución personal con fechas reales.

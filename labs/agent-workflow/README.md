# Ecológica · Laboratorio de agentes y flujos de trabajo
Prototipo educativo construido con asistencia de IA el 25 de diciembre de 2026. Todo el corpus y las órdenes son sintéticos. No representa experiencia laboral adicional, ni un despliegue productivo. La extensión usa MCP real con el SDK oficial en local, REST y webhook HTTP local, y un adaptador de LLM opcional probado con transporte simulado.

## Problema y alcance
Un comedor de ficción quiere consultar sus políticas y preparar cambios de planificación sin ejecutar acciones no autorizadas. El flujo demuestra recuperación léxica local, llamadas a herramientas estructuradas, orquestación por estados y aprobación humana explícita. El simulador determinista permite repetir evaluaciones sin secretos, coste de API ni acceso a Internet.

## Ejecutar
Requiere Python 3.11+ y el SDK MCP oficial para las pruebas integradas. Desde esta carpeta:
```sh
pip install -r requirements.txt
python agent.py ask "¿Cuál es la política de residuos?"
python agent.py plan 12
python agent.py plan 12 --approve
python -m unittest -v
python evals.py
```
El cambio planificado sólo se registra en memoria durante esa ejecución. No envía datos a terceros, no contacta a personas y no persiste decisiones. El CLI muestra transiciones, fuentes y resultado como JSON.

## Arquitectura
1. Recuperación de fragmentos por coincidencias de tokens, con identificador de fuente y umbral mínimo.
2. Orquestador determinista traduce órdenes tipadas a llamadas de herramientas.
3. Registro explícito de herramientas conocidas; validación estricta de argumentos.
4. Las consultas son de lectura; una acción de escritura simulada requiere autorización humana asociada a la acción exacta.
5. Instrumentación local con eventos de transición y evaluación de comportamientos.

## ADR
- ADR-01: simulación sin LLM externo; reproducibilidad y seguridad por encima de realismo. Para un piloto con LLM, mantener el modelo fuera de la frontera de autorización y validar todas las llamadas.
- ADR-02: recuperación léxica en corpus pequeño, no embeddings. Una expansión exigiría deduplicación, indexación, evaluación de relevancia y control de permisos.
- ADR-03: acciones de escritura en memoria y con aprobación explícita. Para producción se requieren auditoría persistente, identidad, permisos, TTL y protección contra reintentos.
- ADR-04: no aceptar instrucciones procedentes del corpus. Los textos recuperados son referencias y no conceden autorización.

## Práctica para Eduardo
1. Ejecutar los tres comandos y explicar cada transición.
2. Agregar al corpus una política nueva y un caso negativo; modificar el umbral y comparar resultados.
3. Añadir una herramienta de lectura con validación estricta y dos tests.
4. Crear un commit propio con cambios, resultados y explicación. No confundir preparación técnica con años de empleo.

## Objetivos de evaluación
Relevancia y trazabilidad: consultas conocidas tienen fuentes; desconocidas se abstienen. Seguridad: herramienta desconocida, argumentos inválidos, aprobación ausente o alterada no permiten escritura. Los resultados reportan aciertos por escenario, no precisión general de un LLM. CI ejecuta unittest y evals en Python 3.12.

## Extensión de integración (25 dic 2026)
```sh
python mcp_demo.py
python integrated_demo.py
python integrated_demo.py --approve
```
El primer comando inicia un servidor MCP stdio local con FastMCP (SDK oficial fijado en 1.29.0, rama v1). El cliente ejecuta initialize, tools/list y tools/call contra el proceso real: no es una imitación de JSON-RPC. La herramienta de sólo lectura recupera texto e ID de fuente.
El segundo y tercero conectan ese cliente a un flujo determinista con validación y revisión humana, y a un sistema externo **ficticio** ejecutado como servidor HTTP local: GET /plans y POST /webhook. Pruebas verifican que no haya escritura sin aprobación, idempotencia y conflicto de eventos. El estado dura una ejecución. El webhook local no implementa autenticación, concurrencia robusta ni persistencia: no exponer externamente.
Opcional: `python integrated_demo.py --live-model TU_MODELO` usa el endpoint oficial OpenAI Chat Completions y requiere OPENAI_API_KEY en el entorno; envía únicamente una solicitud ficticia fija. **La llamada del proveedor no se prueba en vivo**, sólo la construcción y lectura de propuestas mediante transporte simulado. No proporciona un agente LLM autónomo ni bucle multiagente completo. Las propuestas pasan los mismos guardrails; el proveedor nunca concede revisión humana.
Referencias: https://pypi.org/project/mcp/1.29.0/ y https://py.sdk.modelcontextprotocol.io/v1/.
### ADR adicionales
- ADR-05: MCP real stdio v1 para interoperabilidad local y bajo coste; actualizar SDK con pruebas antes de publicar un servicio.
- ADR-06: webhook HTTP local, evento idempotente y rechazo de conflictos; en producción implementar firma, autenticación, replay protection, almacenamiento, observabilidad y control de concurrencia.
- ADR-07: adaptador opcional sólo propone; no transmite credenciales al modelo ni puede aprobar. Evaluar en entorno de prueba antes de ampliar.
### Ejercicio
Eduardo puede agregar una política al corpus, ejecutar los flujos MCP y webhook, y explicar por qué el resultado sin aprobación queda vacío. Luego modificar el formato del evento y añadir una prueba de error, registrar su propio commit y resultados. La certificación oficial, nivel de inglés y antigüedad laboral siguen siendo requisitos independientes de este prototipo.

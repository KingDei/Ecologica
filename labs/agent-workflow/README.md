# Ecológica · Laboratorio de agentes y flujos de trabajo
Prototipo educativo construido con asistencia de IA el 25 de diciembre de 2026. Todo el corpus y las órdenes son sintéticos. No representa experiencia laboral adicional, ni integración real con un proveedor de LLM, MCP o sistemas productivos.

## Problema y alcance
Un comedor de ficción quiere consultar sus políticas y preparar cambios de planificación sin ejecutar acciones no autorizadas. El flujo demuestra recuperación léxica local, llamadas a herramientas estructuradas, orquestación por estados y aprobación humana explícita. El simulador determinista permite repetir evaluaciones sin secretos, coste de API ni acceso a Internet.

## Ejecutar
Requiere Python 3.11+ y ninguna dependencia externa. Desde esta carpeta:
```sh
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

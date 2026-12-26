# Security Alert Triage · Laboratorio defensivo

Proyecto de portafolio asistido por IA. No genera ataques, realiza exploración de redes ni analiza vulnerabilidades reales. Usa exclusivamente señales ficticias; no requiere ni acepta credenciales, nombres, IPs, identificadores de usuarios o mensajes privados.

## Uso local
```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python triage.py evaluate
python triage.py analyze alerts.csv
python triage.py faq handoff
pytest -q
```
El CSV incluye indicadores inventados: número de fallos de autenticación (0-20) y presencia binaria de nuevo dispositivo, aviso de política y hora inusual. La salida JSON identifica el índice de fila, prioridad, señal de revisión humana, razones y contribución logit de cada variable más intercepto. Las contribuciones explican la decisión del modelo lineal, no causalidad ni probabilidad de un incidente real. No se ejecutan bloqueos, cambios de cuentas ni acciones externas.

## Metodología
Regresión logística scikit-learn sobre 400 observaciones simuladas por semilla: 300 entrenamiento, 100 test estratificado. Etiqueta de prioridad derivada de una regla ficticia más ruido, no de ataques reales. Accuracy, F1 y matriz de confusión sobre test. Reglas conservadoras complementan el modelo para enviar a revisión señales definidas; un analista humano verifica contexto antes de cualquier mitigación. Los resultados sólo caracterizan datos artificiales, no un sistema de seguridad productivo.

## Runbook
1. Revisar el indicador, explicación y nivel de prioridad; preservar evidencia permitida.
2. Validar contexto y alcance con personal autorizado, sin copiar secretos o datos privados.
3. Escalar a revisión humana los casos priorizados o inciertos; no asumir ataque, culpabilidad ni intrusión.
4. Registrar decisión humana, límites y evidencia. Este laboratorio sólo emite recomendación, no ejecuta respuesta.
5. Evaluar falsos positivos/negativos en una prueba autorizada antes de considerar uso real.

El FAQ es un conjunto fijo de respuestas administrativas de seguridad y escalamiento; no es un LLM ni un SOC real.

## Revisión personal
Eduardo puede ejecutar los comandos, explicar las métricas y contribuciones, crear un escenario ficticio negativo con prueba y documentar su contribución. No afirmar certificación, experiencia laboral, análisis de incidentes reales ni dominio independiente sin realizar el ejercicio.

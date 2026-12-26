# Synthetic ML & Agent Lab

Proyecto AI-assisted para portafolio. Los datos se generan por semilla y no representan personas ni producción. El modelo aprende una etiqueta sintética basada en una regla ruidosa: sus métricas sólo evalúan ese entorno. No acredita tiempo de trabajo profesional.

## Ejecutar
Python 3.12 recomendado; desde este directorio:
```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
dvc repro
cat artifacts/metrics.json
pytest -q
uvicorn api:app --host 127.0.0.1 --port 8000
```
Swagger: http://127.0.0.1:8000/docs. Probar /health, POST /predict con {"age_hours":20,"events":3,"importance":1}, POST /retrieve con {"text":"privacy personal data"}, POST /agent con {"tool":"retrieve_policy","query":{"text":"privacy"}}. El agente es un router determinista de herramientas de sólo lectura, no un LLM ni LangChain. Recupera documentos con TF-IDF/coseno y se abstiene si no hay relevancia. No implementa generación RAG; es un componente recuperador listo para experimentar. Todas las predicciones requieren revisión humana; no hay efectos externos.

## Arquitectura y métricas
ETL de 600 registros sintéticos a dos tablas SQLite con relación, JOIN y array NumPy. Separación estratificada train/test 450/150, semilla fija y escalado aprendido sólo en train. Dos modelos reales: regresión logística y MLP 12/6. Accuracy, F1 y ROC-AUC calculados sobre holdout. No optimizar con el conjunto de prueba ni extrapolar métricas a empresas. DVC repro encadena ETL/entrenamiento y genera dvc.lock; artefactos locales ignorados. No cargar archivos joblib externos (riesgo de ejecución de código).

## Contenedor y Azure
```sh
docker build -t ml-agent-lab .
docker run --rm -p 127.0.0.1:8000:8000 ml-agent-lab
```
Azure IaaS conceptual: VM Linux aislada, identidad de mínimo privilegio, firewall/NSG, red privada, TLS, observabilidad, secretos en Key Vault, registro de imágenes y almacenamiento de artefactos seguro. No se creó VM ni servicio Azure. Docker local de laboratorio no provee autenticación ni TLS.

## Revisión personal
Eduardo puede reproducir dvc repro y tests, explicar separación train/test y modificar una fuente o feature, añadir prueba, comparar métricas sin usar el mismo holdout para ajustar hiperparámetros, y registrar su contribución en Git. No afirmar experiencia independiente antes de ese trabajo, ni dominio de LangChain/n8n en este laboratorio.

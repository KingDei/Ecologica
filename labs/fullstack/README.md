# Ecológica · Laboratorio Full Stack
Prototipo de análisis de desperdicio alimentario con datos exclusivamente sintéticos; desarrollado el 25 de diciembre de 2026 con ayuda de IA. No representa un despliegue productivo ni experiencia laboral adicional. No modifica el producto original.

Stack: Python 3.11+, Flask, SQLite, React, Vite. Importación CSV transaccional e idempotente, consultas parametrizadas, API REST/JSON, tablero de indicadores y flujo CI. Los datos son ficticios y no se requieren credenciales.

## Ejecutar
Desde esta carpeta:
```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py import sample.csv
python app.py serve
```
En otra terminal, desde esta carpeta:
```sh
npm install
npm run dev
```
Abre http://localhost:5173. El proxy de Vite conecta al backend local 5000. El botón Actualizar consulta los datos. Para probar la API: curl http://127.0.0.1:5000/api/summary. El backend no se publica en Internet; antes de producción necesita autenticación, HTTPS y gestión operativa del almacenamiento.

## Datos y automatización
Importar regularmente el mismo CSV actualiza las jornadas por fecha sin duplicarlas. Una fila inválida rechaza toda la carga. No procesa nombres, direcciones ni identificadores personales. La métrica gramos/ración usa totales ponderados y devuelve null si no hay raciones.
```sh
python -m unittest -v
npm run build
npm test
```
El flujo CI ejecuta las pruebas de backend y frontend y compila el proyecto. La API GET /api/days devuelve {"days":[...]}; GET /api/summary devuelve dias, raciones, restos_g y g_por_racion.

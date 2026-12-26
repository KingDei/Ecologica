# Laboratorio didáctico · IA y Excel para analizar datos

Mini-clase de 35 minutos para estudiantes de últimos grados de colegio, a partir de un conjunto de datos sintéticos de una campaña escolar de reciclaje. Portafolio de enseñanza asistido por IA, preparado el 26 de diciembre de 2026; no representa una clase impartida, experiencia docente, evaluación real ni resultados de estudiantes.

## Material listo para usar

- [Guía docente (35 min)](GUIA-DOCENTE.md): objetivos, preparación, dinámica, apoyos y evaluación.
- [Actividad del estudiante](ACTIVIDAD.md): instrucciones, fórmulas y ejercicio de verificación de IA; no contiene la solución final.
- [Datos sintéticos](reciclaje.csv): descargarlos e importarlos a Excel o a una hoja de cálculo compatible.
- [Clave y rúbrica](CLAVE-Y-RUBRICA.md): uso del docente; mostrar solo después de realizar la actividad.
- [Demostración web](demo.html): descargar y abrir localmente; calcula totales y permite cambiar la meta. No requiere red ni datos reales; utilizar después del ejercicio o de forma guiada.
- [Validación reproducible](test_lesson.py): verifica integridad del CSV, cálculos de referencia y coherencia de los datos con la demo.

## Reproducibilidad

Desde esta carpeta, con Python 3.10+:

```sh
python -m unittest -v test_lesson
```

La validación comprueba cálculos con datos ficticios; no evalúa el desempeño docente, la ejecución de Excel ni la accesibilidad completa de la demo. El flujo de integración continua se encuentra en la [rama de portafolio](https://github.com/KingDei/Ecologica/actions/workflows/digital-skills-teaching.yml?query=branch%3Aportfolio%2Fdigital-skills-teaching-lab).

## Enfoque pedagógico

La IA propone explicaciones; los estudiantes comprueban los resultados con fórmulas y registran evidencia. No introducir datos personales de compañeros, docentes o instituciones, ni subir documentos reales a un chatbot. La versión sin IA usa una respuesta ficticia ya incluida en la actividad. No es necesario crear cuentas ni contratar servicios.

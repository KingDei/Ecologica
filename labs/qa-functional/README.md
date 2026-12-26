# Functional QA Lab · Mesa de ayuda
Proyecto de portafolio asistido por IA, iniciado el 26 de diciembre de 2026. No representa experiencia laboral ni un sistema de producción. Todos los casos y datos son sintéticos.

## Objetivo
Practicar el ciclo QA de una historia de usuario: criterio de aceptación, diseño funcional (positivo, negativo y valores límite), ejecución automatizada API y navegador, defecto reproducible, regresión y entrega CI. El sistema bajo prueba es una mesa de ayuda mínima (Python/HTTP/HTML); no usa cuentas, red externa ni persistencia. El repositorio principal Ecológica no se modifica.

## Ejecutar
Python 3.12. Desde esta carpeta:

```bash
python -m pip install -r requirements.txt
python -m playwright install chromium
python -m unittest -v test_qa
python app.py
```

Abre http://127.0.0.1:8765; registra, valida y cierra un ticket ficticio. Reiniciar el servidor borra los datos. En Linux puede hacer falta `python -m playwright install --with-deps chromium`. No exponer el servicio fuera de localhost.

## Evidencia y trazabilidad
- [Plan de pruebas, criterios de aceptación, casos manuales y matriz](QA_PLAN.md)
- [Registro de defecto simulado y regresión](DEFECTS.md)
- [Código y pruebas](test_qa.py): 6 casos API, 4 pruebas reales de Chromium con Playwright y 1 prueba de reproducción de defecto controlado.
- [CI de la rama](https://github.com/KingDei/Ecologica/actions/workflows/qa-functional.yml?query=branch%3Aportfolio%2Fqa-functional-lab): instalación, ejecución y log. Los resultados sólo se consideran aprobados cuando Actions termina correctamente.

## Alcance y límites
Pruebas HTTP reales contra servidor aislado por caso y navegador headless Chromium. El caso de defecto utiliza una variante deliberadamente incorrecta, no un incidente real. No se afirma cobertura completa, compatibilidad con todos los navegadores, seguridad formal, pruebas de carga, experiencia profesional QA ni despliegue productivo. Revisar futuros cambios con pruebas exploratorias y regresión.

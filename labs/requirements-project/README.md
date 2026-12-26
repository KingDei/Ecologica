# Requirements & Project Coordination Lab

Prototipo de portafolio asistido por IA preparado el 26 de diciembre de 2026. **Caso completamente ficticio**, no proyecto ejecutado para un cliente, no experiencia laboral nueva ni aplicación implementada. Las estimaciones, acuerdos y responsables son simulados.

## Caso de estudio
Una academia ficticia solicita centralizar solicitudes de estudiantes. El laboratorio transforma una petición inicialmente ambigua en requisitos trazables y un plan de entrega, distinguiendo alcance, cambios y preguntas pendientes.

- [01 Descubrimiento y ficha](DESCUBRIMIENTO.md)
- [02 Handoff, plan y estado](ENTREGA.md)
- [03 Registro estructurado](project.json): requisitos, historias, criterios de aceptación, estimaciones, dependencias, casos de prueba propuestos, cambios y RAID.
- [04 Validación y reporte](tracker.py): verifica campos, trazabilidad, dependencias, identificadores y consistencia.
- [05 Tests](test_tracker.py)
- [CI](https://github.com/KingDei/Ecologica/actions/workflows/requirements-project.yml?query=branch%3Aportfolio%2Frequirements-project-lab) registra las pruebas ejecutadas.

## Ejecutar localmente (Python 3.10+)
Desde este directorio:

```sh
python -m unittest -v
python tracker.py project.json --output reporte.md
```

El reporte incluye backlog MoSCoW con orden de dependencia, escenarios de aceptación, trazabilidad requisito → criterio → prueba, avance documental, riesgos y cambios. El estado de los casos es «No ejecutado» porque la aplicación del cliente **no existe**. Las pruebas automatizadas validan únicamente los datos y el generador de reporte, no la aplicación hipotética.

## Reutilizar
Duplica el JSON, reemplaza la información ficticia con datos autorizados y completa una ficha por requisito. Revisa la salida con cliente y equipo antes de comprometer plazos. No guardes datos personales o información comercial real en un repositorio público. El reporte no sustituye la aprobación humana, la estimación de desarrolladores ni la gestión de accesos.
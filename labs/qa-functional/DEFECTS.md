# Registro de defecto de práctica

## DEF-01 · El mismo asunto permite duplicar tickets abiertos
- Estado: reproducible en variante defectuosa controlada; caso de regresión de la variante normal incluido.
- Severidad: alta (duplicación de trabajo y métricas incorrectas); prioridad P1.
- Entorno: servidor Python local, almacenamiento en memoria, datos ficticios.
- Historia: HU-01; AC-03; CP-04/CP-08.
- Precondición: ejecutar `python app.py --simulate-defect` en sesión limpia.
- Pasos: crear ticket con asunto "Caso sintético", prioridad alta; crear otro idéntico. Consultar lista.
- Esperado: HTTP 409, mensaje "Ya existe un ticket abierto", un único ticket.
- Observado en fixture: segundo HTTP 201; dos tickets. La prueba DEF01 reproduce y comprueba esta discrepancia explícita (aprobación de la reproducción no significa aprobación del producto defectuoso).
- Causa del fixture: se desactiva deliberadamente la comprobación de duplicados.
- Corrección de referencia: rama normal sin el flag; normalización con trim/casefold y verificación de duplicado bajo bloqueo.
- Retest: API04/UI03 verifican rechazo y lista sin duplicados; API05 prueba que un asunto de ticket cerrado puede registrarse de nuevo. Revisar resultados en Actions antes de declarar regresión aprobada.

No se ha atribuido este defecto a Softtek ni a un cliente, y no es un incidente real.

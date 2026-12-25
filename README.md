# Ecológica · Comedores · v0.2.0

¿Cuánta comida queda en los platos por cada ración servida? Una herramienta en español para comedores escolares y comunitarios que disponen de una balanza y un navegador. Sin cuentas, servidor ni conexión obligatoria.

## Probar en un minuto

1. Descarga el [archivo HTML](https://github.com/KingDei/Ecologica/blob/main/index.html) con el botón de descarga de GitHub y ábrelo en tu navegador.
2. Pulsa **Ver ejemplo** para explorar 14 jornadas ficticias. Vuelve a tus datos para registrar mediciones.
3. Usa un mismo navegador, archivo y dispositivo para cada comedor. Exporta el CSV al terminar la semana.

Los registros usan almacenamiento local. Al mover el archivo, cambiar de perfil o limpiar el navegador puedes perder acceso a ellos. El CSV permite analizar datos en una hoja de cálculo. Aún no hay importación ni sincronización.

## Cómo interpretar el resultado

Divide los gramos totales de restos entre el total de raciones. Si el lunes sobró 1 kg entre 10 raciones y el martes no sobró nada entre 30, el resultado conjunto es **25 g por ración**. El gráfico redondea cada jornada al gramo más cercano.

## Piloto propuesto en Pasto

Durante cinco jornadas mide los restos de platos por separado de las pérdidas de cocina. Descuenta el peso del recipiente y evita incluir servilletas o líquidos. Mantén el mismo criterio todos los días.

Durante otras cinco jornadas prueba un cambio acordado con el comedor, por ejemplo recoger opiniones sobre el menú antes de planificar la semana. Selecciona cinco jornadas por grupo y compara los promedios en la aplicación. Anota diferencias de menú o asistencia que puedan explicar el resultado. Una variación por sí sola no prueba causalidad.

## Desarrollo

Ejecuta `node test.mjs` con Node.js 20 o posterior. Prueba la lógica con una interfaz simulada. Para comprobar la interfaz en Chromium ejecuta en un entorno virtual de Python:

```sh
python -m pip install playwright
python -m playwright install chromium
python test_app.py
```

## Próximas mejoras

- Permitir intervalos de fechas personalizados.
- Restaurar registros desde CSV con vista previa y detección de duplicados.
- Validar las etiquetas y el flujo de captura con personal de un comedor.

Para reportar un problema [abre una incidencia](https://github.com/KingDei/Ecologica/issues/new) con navegador, pasos, datos ficticios y resultado esperado. Omite nombres y datos personales.

Licencia pendiente de elección.

## Análisis y pronóstico experimental

El selector compara los últimos 3, 5, 7 o 14 registros con el grupo inmediatamente anterior del mismo tamaño. Los días sin medición se omiten. El cambio porcentual toma como referencia el primer grupo. Cuando su promedio es cero se muestra la diferencia absoluta.

Para estimar las raciones servidas en una fecha posterior al historial se necesitan siete jornadas. Se usa regresión por tres vecinos más cercanos entre las últimas 28 jornadas. La distancia es la separación circular entre días de la semana (domingo y lunes distan un día). En empates se prefieren registros recientes. Se promedian las tres cantidades y se redondea a raciones enteras.

A partir de 12 registros se simulan entre 5 y 28 predicciones históricas, usando únicamente información anterior a cada jornada. Se calcula el error absoluto medio en raciones para ese modelo y para repetir el último valor observado. Gana el error menor, con preferencia por el último valor en empates. Es una comparación retrospectiva para elegir el método, sin garantía de precisión futura. Las raciones servidas pueden subestimar la demanda si se agotó la comida.

## Compartir datos voluntariamente

El CSV diario contiene mediciones exactas y es para uso interno. La opción de datos abiertos prepara otro archivo local tras revisar y confirmar la vista previa. El ejemplo ficticio no habilita esta descarga.

| Campo | Significado |
| --- | --- |
| mes | Año y mes de los registros (AAAA-MM) |
| raciones_aprox | Total servido redondeado a decenas |
| restos_kg_aprox | Peso total redondeado al kilogramo |

Solo se incluyen meses con al menos 5 jornadas y 50 raciones. Pueden ser meses incompletos. Son límites de diseño para reducir el detalle, sin garantía de anonimato. Evita publicar versiones sucesivas del mismo mes que permitan deducir una jornada por diferencia. Antes de publicar, revisa permisos, riesgo de identificación y condiciones de reutilización. La aplicación no envía datos ni asigna licencias.

Para probar las funciones nuevas pulsa **Ver ejemplo**. Las 14 jornadas son ficticias y sirven para explorar la comparación y el pronóstico.

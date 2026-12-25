# Ecológica · Comedores

¿Cuánta comida queda en los platos por cada ración servida? Una herramienta en español para comedores escolares y comunitarios que disponen de una balanza y un navegador. Sin cuentas, servidor ni conexión obligatoria.

## Probar en un minuto

1. Descarga el [archivo HTML](https://github.com/KingDei/Ecologica/blob/main/index.html) con el botón de descarga de GitHub y ábrelo en tu navegador.
2. Pulsa **Ver ejemplo** para explorar siete jornadas ficticias. Vuelve a tus datos para registrar mediciones.
3. Usa un mismo navegador, archivo y dispositivo para cada comedor. Exporta el CSV al terminar la semana.

Los registros usan almacenamiento local. Al mover el archivo, cambiar de perfil o limpiar el navegador puedes perder acceso a ellos. El CSV permite analizar datos en una hoja de cálculo. Aún no hay importación ni sincronización.

## Cómo interpretar el resultado

Divide los gramos totales de restos entre el total de raciones. Si el lunes sobró 1 kg entre 10 raciones y el martes no sobró nada entre 30, el resultado conjunto es **25 g por ración**. El gráfico redondea cada jornada al gramo más cercano.

## Piloto propuesto en Pasto

Durante cinco jornadas mide los restos de platos por separado de las pérdidas de cocina. Descuenta el peso del recipiente y evita incluir servilletas o líquidos. Mantén el mismo criterio todos los días.

Durante otras cinco jornadas prueba un cambio acordado con el comedor, por ejemplo recoger opiniones sobre el menú antes de planificar la semana. Compara los totales por ración de cada período en el CSV. Anota diferencias de menú o asistencia que puedan explicar el resultado. Una variación por sí sola no prueba causalidad.

## Desarrollo

Ejecuta `node test.mjs` con Node.js 20 o posterior. Prueba la lógica con una interfaz simulada. Para comprobar la interfaz en Chromium ejecuta en un entorno virtual de Python:

```sh
python -m pip install playwright
python -m playwright install chromium
python test_app.py
```

## Próximas mejoras

- Comparar dos períodos directamente desde la aplicación.
- Restaurar registros desde CSV con vista previa y detección de duplicados.
- Validar las etiquetas y el flujo de captura con personal de un comedor.

Para reportar un problema [abre una incidencia](https://github.com/KingDei/Ecologica/issues/new) con navegador, pasos, datos ficticios y resultado esperado. Omite nombres y datos personales.

Licencia pendiente de elección.

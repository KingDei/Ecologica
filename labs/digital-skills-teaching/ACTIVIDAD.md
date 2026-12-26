# Actividad del estudiante · Datos, Excel e IA

Una campaña de reciclaje registró kilogramos de papel y plástico durante dos semanas. Todos los datos son ficticios. ¿Cómo verificamos una conclusión automatizada?

## Parte 1. Construye la hoja
1. Descarga reciclaje.csv; impórtalo a una hoja de cálculo. Comprueba que A1:D1 contienen Semana, Equipo, Papel_kg y Plastico_kg, y que las seis filas de datos son numéricas donde corresponde.
2. Coloca en E1 `Total_kg` y en F1 `Cumple_meta`. En E2 escribe `=SUMA(C2:D2)` y copia hasta E7.
3. En F2 escribe `=SI(E2>=25;"Sí";"No")` y copia hasta F7. La meta por registro es 25 kg.
4. En H1:I4 crea un resumen con una etiqueta por fila:
   - H2 Total → I2 `=SUMA(E2:E7)`
   - H3 Promedio → I3 `=PROMEDIO(E2:E7)`
   - H4 Cumplen → I4 `=CONTAR.SI(F2:F7;"Sí")`
5. Inserta un gráfico de columnas a partir de los seis totales E2:E7. Etiqueta las categorías con la combinación semana/equipo y el eje vertical en kg. Usa un título claro; no dependas exclusivamente del color.
6. Calcula los totales por equipo (opcional): escribe A/B/C en H7:H9 e introduce en I7 `=SUMAR.SI(B$2:B$7;H7;E$2:E$7)`, copiando hasta I9.

**Si Excel está en inglés**, las funciones equivalentes son SUM, IF, AVERAGE, COUNTIF y SUMIF; puedes necesitar comas en lugar de punto y coma. El texto "Sí" debe coincidir en IF y COUNTIF. Si la aplicación no acepta la tilde, conserva el mismo texto en ambas funciones.

## Parte 2. Verifica la IA

Respuesta hipotética (inventada deliberadamente, no obtenida de un chatbot real):
> «En total se reciclaron 145 kg y cuatro registros alcanzaron la meta. El equipo B fue el mejor; eso demuestra que su método causa mejores resultados».

- Comprueba el total y el número de registros que cumplen la meta, mostrando celdas o cálculos.
- ¿Qué afirmación se puede verificar y cuál excede lo que estos datos permiten conocer? Explica por qué.
- Si tu escuela permite una IA, utiliza solo el CSV sintético y solicita: «Resume en tres frases los registros de reciclaje, muestra tus operaciones y señala límites». Compáralo con tu hoja; no copies la conclusión sin validar.

## Entrega
Una hoja con fórmulas, gráfico y conclusión de 2–3 frases con evidencia. Alternativamente, presenta una tabla en papel, cálculos escritos y un gráfico con cuadrícula. Ninguna de las opciones exige compartir información personal.

## Ticket de salida
¿Qué fórmula te ayudó a detectar un error? Si agregáramos un séptimo registro, ¿qué referencias tendrías que actualizar?

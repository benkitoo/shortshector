# Caso Diego Fernández Lima (Coghlan): plan de tomas

Dura 63 segundos, a 30 cuadros por segundo. Los tiempos salen de la narración grabada (58,2 s) más el cierre.

| # | Tiempo | Voz | Imagen | Escenario |
|---|---|---|---|---|
| 1 | 0 a 2,7 s | En 1984 desapareció | Diego espera el colectivo y mira hacia la avenida | `parada_colectivo_dia` |
| 2 | 2,7 a 5,0 s | un chico de 16 años. | Funde a la misma parada, de noche y vacía | `parada_colectivo_noche` |
| 3 | 5,0 a 9,3 s | Estaba enterrado en el jardín de un compañero de colegio. | Cámara a ras del pasto hacia la medianera | `jardin_medianera_noche` |
| 4 | 9,3 a 13,0 s | Se llamaba Diego Fernández Lima. | Diego en su banco del aula levanta la vista | `aula_dia` |
| 5 | 13,0 a 15,8 s | La policía lo tomó como una fuga de hogar. | La denuncia, en la máquina de escribir | `oficina_policial_noche` |
| 6 | 15,8 a 18,8 s | Su familia lo buscó más de 40 años. | El teléfono que no suena, mientras pasan días y noches | `living_dia` |
| 7 | 18,8 a 24,4 s | En mayo de 2025, unos albañiles trabajaban en una casa de Coghlan | Un albañil de espaldas frente a la medianera | `obra_medianera` |
| 8 | 24,4 a 27,2 s | donde había vivido Gustavo Cerati. | Una calle de barrio, inventada | `calle_barrio_dia` |
| 9 | 27,2 a 31,4 s | Y aparecieron huesos. Venían del terreno de al lado. | La tierra del jardín se desmorona. No se ven huesos | `obra_medianera` |
| 10 | 31,4 a 36,1 s | Eran de Diego. Los peritos confirmaron que tuvo una muerte violenta. | Un reloj con calculadora y una corbata de colegio | `laboratorio_dia` |
| 11 | 36,1 a 40,2 s | Ahí vivía la familia de Cristian Graf, su excompañero. | Los bancos vacíos del aula | `aula_noche` |
| 12 | 40,2 a 47,4 s | La Justicia lo investigó por encubrimiento y lo sobreseyó, pero la Cámara anuló esa decisión. | La sala vacía. En «pero», corte al martillo | `juzgado_dia` |
| 13 | 47,4 a 50,4 s | Él dice que no sabía que el cuerpo estaba ahí. | La cámara sube y muestra los dos terrenos | `jardin_medianera_dia` |
| 14 | 50,4 a 54,2 s | La causa sigue abierta y no hay ningún condenado. | La pared de la investigación | `pizarra_investigacion` |
| 15 | 54,2 a 56,2 s | Diego volvió con su familia. | Flores en el cementerio, al atardecer | `cementerio_atardecer` |
| 16 | 56,2 a 63,0 s | Falta saber quién lo enterró ahí. | El jardín del comienzo. Se va la luz y queda el cierre | `jardin_medianera_dia` |

## Qué se creó para este caso

- **Escenarios:** `jardin_medianera` (día y noche) y `obra_medianera`, con el efecto `desmoronar`.
- **Personajes:** `diego`, con cara inventada, y `albanil`, siempre de espaldas.

## Voz, música y textos

- **Voz:** Reynaldo, de ElevenLabs, con el mismo modelo que el caso Madaf.
- **Música:** nueva. Oscura hasta la toma 14, con un silencio corto antes de «Y aparecieron huesos» (27,4 s). Se abre en la 15.
- **Fechas en pantalla:** 1984 (toma 1) y 2025 (toma 7).
- **Aviso:** «Reconstrucción» arriba. Al cierre: personajes ficticios, causa abierta y sin condenas.

## Control según `aprendizaje`

- Ninguna toma tiene comida, puertas que se abren ni manos que usan objetos: ahí estuvieron los errores del Short anterior.
- La tierra que cae necesita una causa visible: primero cede el borde y después caen los cascotes. Revisar cuadro por cuadro.
- Las tomas 5, 6 y 10 son detalles: comprobar el foco sobre el objeto en un cuadro real.
- La toma 14 tiene imágenes con texto: mover el subtítulo si lo tapa.

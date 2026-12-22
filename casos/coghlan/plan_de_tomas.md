# Caso Diego Fernández Lima (Coghlan): plan de tomas

Dura 63 segundos, a 30 cuadros por segundo. Los tiempos salen de la narración grabada (58,2 s) más el cierre.

| # | Tiempo | Voz | Imagen | Escenario |
|---|---|---|---|---|
| 1 | 0 a 5,0 s | En 1984 desapareció un chico de 16 años. | Diego, de espaldas, espera el colectivo. Funde a la parada vacía | `parada_colectivo` |
| 2 | 5,0 a 9,3 s | Estaba enterrado en el jardín de un compañero de colegio. | Cámara a ras del pasto hacia la medianera, de noche. Solo tierra y plantas | **nuevo:** `jardin_medianera` |
| 3 | 9,3 a 13,0 s | Se llamaba Diego Fernández Lima. | Diego en su banco del aula levanta la vista | `aula_dia` |
| 4 | 13,0 a 15,8 s | La policía lo tomó como una fuga de hogar. | Máquina de escribir y denuncia sobre el escritorio, sin nadie | `oficina_policial_noche` |
| 5 | 15,8 a 18,8 s | Su familia lo buscó más de 40 años. | El teléfono del living, que no suena. La luz pasa de día a noche | `living` |
| 6 | 18,8 a 24,4 s | En mayo de 2025, unos albañiles trabajaban en una casa de Coghlan | Un albañil de espaldas frente a la medianera a medio levantar | **nuevo:** `jardin_medianera`, lado de la obra |
| 7 | 24,4 a 27,2 s | donde había vivido Gustavo Cerati. | El frente de una casa del barrio, inventada | `calle_barrio_dia` |
| 8 | 27,2 a 31,4 s | Y aparecieron huesos. Venían del terreno de al lado. | Se desmorona tierra al pie de la medianera. No se ven huesos | `jardin_medianera`, lado de la obra |
| 9 | 31,4 a 36,1 s | Eran de Diego. Los peritos confirmaron que tuvo una muerte violenta. | Bolsas de evidencia: un reloj con calculadora y una corbata de colegio | `laboratorio` |
| 10 | 36,1 a 40,2 s | Ahí vivía la familia de Cristian Graf, su excompañero. | Dos bancos vacíos, uno junto al otro | `aula_noche` |
| 11 | 40,2 a 47,4 s | La Justicia lo investigó por encubrimiento y lo sobreseyó, pero la Cámara anuló esa decisión. | La sala de audiencias vacía. Corte en «pero» (44,4 s) a otro ángulo | `juzgado_dia` |
| 12 | 47,4 a 50,4 s | Él dice que no sabía que el cuerpo estaba ahí. | La medianera vista desde arriba: los dos terrenos, separados | `jardin_medianera` |
| 13 | 50,4 a 54,2 s | La causa sigue abierta y no hay ningún condenado. | La pared de la investigación, con lugares sin completar | `pizarra_investigacion` |
| 14 | 54,2 a 56,2 s | Diego volvió con su familia. | Flores frescas en el cementerio, al atardecer | `cementerio_atardecer` |
| 15 | 56,2 a 63,0 s | Falta saber quién lo enterró ahí. | El jardín del comienzo, ya de día. La luz se va y queda el cierre | `jardin_medianera` |

## Qué hay que crear

- **Escenario `jardin_medianera`:** jardín de un lado, obra del otro y la pared en el medio. Reutilizable, de día y de noche.
- **Personaje Diego:** adolescente de los 80 con uniforme, cara inventada, sin copiar fotos.
- **Personaje albañil:** a partir del hombre base, siempre de espaldas.
- **Objetos:** reloj con calculadora, corbata, flores y cascotes que caen.

## Voz, música y textos

- **Voz:** Reynaldo, de ElevenLabs, con el mismo modelo que el caso Madaf.
- **Música:** nueva. Oscura hasta la toma 13, con un silencio corto antes de «Y aparecieron huesos» (27,4 s). Piano desde la 14.
- **Fechas en pantalla:** 1984 (toma 1) y 2025 (toma 6).
- **Aviso:** «Reconstrucción» arriba. Al cierre: personajes ficticios, causa abierta y sin condenas.

## Control según `aprendizaje`

- Ninguna toma tiene comida, puertas que se abren ni manos que usan objetos: ahí estuvieron los errores del Short anterior.
- La tierra que cae necesita una causa visible: primero cede el borde y después caen los cascotes. Revisar cuadro por cuadro.
- Las tomas 4, 5 y 9 son detalles: comprobar el foco sobre el objeto en un cuadro real.
- La toma 13 tiene imágenes con texto: mover el subtítulo si lo tapa.

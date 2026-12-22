# Errores y reglas

## Marcados al ver los videos

### El helado se ve mal cuando Nelson lo toma
- **Dónde:** caso Madaf, toma 3 (segundos 8,5 a 13). `imagenes/helado_no_llega_a_la_boca.jpg`
- **Qué se ve:** el helado sube hasta el costado del mentón y baja. Nunca toca la boca, la boca no se abre y el helado queda igual.
- **Por qué pasó:** `_probar_helado` llevaba la mano a un punto elegido a ojo, sin medir la distancia a la boca. No se animó la mandíbula, y la subida dura menos de un segundo.
- **Regla:** calcular la posición de la mano a partir de la boca, en el cuadro del contacto. Abrir la mandíbula antes de que llegue, sostener el contacto unos 10 cuadros, cerrar y recién ahí bajar. La cabeza también va hacia el helado. Después del primer bocado, el helado tiene que cambiar.
- **Alternativa simple:** que solo lo sostenga, y que lo pruebe fuera de cuadro.

### La puerta se ve mal cuando Claudia sale
- **Dónde:** caso Madaf, toma 9 (segundos 45,5 a 48,3). `imagenes/puerta_atraviesa.jpg`
- **Qué se ve:** la puerta se abre sola, con Claudia parada detrás y los brazos colgando.
- **Por qué pasó:** la hoja mide 86 cm y gira hacia adentro. Claudia estaba a 76 cm de la bisagra, dentro del recorrido, así que la hoja la atraviesa cerca de los 54 grados. Además, nadie toca el picaporte.
- **Regla:** dejar libre el recorrido de la hoja (su ancho más unos 30 cm) o hacer que abra para el otro lado. La mano sigue al picaporte desde que empieza a girar hasta que la suelta, y el cuerpo se corre con la puerta.
- **Alternativa simple:** empezar la toma con la puerta entreabierta y la mano ya apoyada en el borde.

### El saludo parecía robótico
- **Dónde:** prueba de cuerpo del personaje base.
- **Regla:** el gesto arranca en el hombro y la mano llega un poco después. Evitar repeticiones idénticas y sumar cabeza y torso.

### La boca y las orejas de Nelson se veían raras
- **Regla:** en caras nuevas, usar `boca_suave` y `detalle_orejas`, y revisar el retrato de cerca antes de animar.

## Encontrados en la revisión

| Error | Regla |
|---|---|
| La foto del expediente salió desenfocada | A menos de 50 cm, comprobar el foco sobre el objeto en un cuadro real |
| El sol quemaba el pelo de Nelson en la celda | Mirar un cuadro de cada plano con la luz final antes de mandar a renderizar |
| Los subtítulos tapaban los números del almanaque | Si la imagen tiene texto, mover el subtítulo con el cuarto valor de `textos.py` |
| Sombras incompletas o rayadas (`Shadow buffer full`) | No bajar `shadow_pool_size` de 256. A 1080×1920 en lugares con muchas luces, 512 |
| De noche, la luz cenital dejaba la cara negra | `armar()` suma una luz suave de cara. En tomas a mano, usar `t.luz_de_cara(rig)` |
| Gotas de lluvia enormes pegadas al lente | Los efectos se ubican a partir de la cámara: primero la cámara, después los efectos |
| El video final salió corrupto porque dos exportaciones escribían el mismo archivo | Antes de volver a exportar, comprobar que la anterior terminó |
| Las manos quedaban 1,6 cm arriba de la mesa | La altura de la mesa en la marca se mide desde el piso donde apoya el personaje, no desde cero. Medir la mano contra la tapa |
| Blender se cerraba al ocultar objetos en un recorrido | Recorrer una lista fija (`t.objetos_del_escenario`), no `col.all_objects`, cuando se cambian objetos |

## Por qué no se vieron a tiempo

El helado y la puerta se revisaron en miniaturas, con un cuadro de cada diez o menos. Ahí parecían correctos. Las tomas con contacto se revisan de cerca y cuadro por cuadro.

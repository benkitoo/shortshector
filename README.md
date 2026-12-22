# TRUE CRIME 3D STUDIO

Personajes y escenas 3D para YouTube Shorts de casos reales. Usa Blender 4.5 (Eevee) y Python.

Para seguir en otra computadora, empezá por `CONTINUAR.md`.

## Crear el personaje

Doble clic en `crear_personaje.bat`. Genera `biblioteca/personajes/hombre_base.blend` y tres imágenes en `salida/imagenes`.

Desde una terminal, en esta carpeta:

    "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" --background --factory-startup --python scripts/crear_personaje.py -- --render

Cada ejecución reemplaza el `.blend`. Si lo editaste a mano, guardalo antes con otro nombre.

## Carpetas

| Carpeta | Contenido |
|---|---|
| `config/personajes` | Ficha de cada personaje: rostro, colores, cabello y ropa |
| `estudio3d` | Código reutilizable: geometría, materiales, escena |
| `estudio3d/personaje` | Cabeza, cabello, manos, ropa y armado final |
| `config/ropa` | Conjuntos de ropa: color, tela y desgaste de cada prenda |
| `copias_de_seguridad` | Versiones anteriores completas |
| `scripts` | Programas que se ejecutan con Blender |
| `biblioteca/personajes` | Archivos `.blend` de personajes |
| `biblioteca/escenarios` | Escenarios reutilizables |
| `biblioteca/fondos` | Cada escenario ya renderizado, y el catálogo |
| `estudio3d/escenarios` | Código de los escenarios |
| `aprendizaje` | Errores anteriores, reglas y control previo al render. Leer antes de animar |
| `casos` | Guion, datos y fuentes de cada caso |
| `estudio3d/rig` | Esqueleto, pesos y controles faciales |
| `animaciones` | Escenas animadas |
| `assets` | Texturas y audio externos |
| `salida` | Imágenes y videos terminados |

## Expresiones

En Blender, seleccioná `HombreBase_Raiz` (el círculo a los pies) y abrí Propiedades del objeto > Propiedades personalizadas.
Hay un control de 0 a 1 para `miedo`, `sorpresa`, `tristeza`, `enojo` y `preocupacion`. Se pueden usar a media intensidad y animar con fotogramas clave (tecla I sobre el valor).
Para crear o ajustar una expresión, editá `EXPRESIONES` en `estudio3d/personaje/expresiones.py`.

Para guardar un retrato de cada una, agregá `--expresiones` al comando.

## Rig y animación

Abrí `biblioteca/personajes/hombre_base_rig.blend`, seleccioná `HombreBase_Rig` y entrá en Modo Pose (Ctrl+Tab).

- **Cuerpo (verde):** se rota cada articulación. `maestro` mueve al personaje entero y `pelvis` baja o inclina el cuerpo.
- **Piernas (rojo):** vienen en modo IK: mové `pie_ik` y la rodilla se dobla sola. `rodilla_polo` indica hacia dónde apunta.
- **Brazos:** vienen en modo rotación. Para mover la mano y que el codo se doble solo, poné `ik_brazo_L` o `ik_brazo_R` en 1, en las propiedades personalizadas de `HombreBase_Raiz`.
- **Cara (círculos sobre el rostro):** `ceja_int`, `ceja_ext`, `parpado_sup`, `parpado_inf` y `comisura`, por lado, más `mandibula` y `mirada`. Se mueven, no se rotan.
- **Expresiones:** siguen en `HombreBase_Raiz` y se suman a los controles de la cara. Neutral es todo en 0.

Para animar por código, `estudio3d/animacion.py` tiene `marcar_hueso`, `parpadear` y `transicion(raiz, "sorpresa", 66, 78)`.

| Archivo | Qué hace |
|---|---|
| `riggear_y_probar.bat` | Crea el rig de nuevo a partir de `hombre_base.blend` y lo comprueba |
| `renderizar_prueba.bat` | Renderiza la animación de prueba del rostro (5 segundos) |

La prueba de cuerpo entero está en `animaciones/prueba_cuerpo.blend`. Para renderizarla, agregá `--prueba cuerpo` al comando de `scripts/animacion_prueba.py`.

`riggear_y_probar.bat` reemplaza `hombre_base_rig.blend`, y `renderizar_prueba.bat` reemplaza `animaciones/prueba_sorpresa.blend`. Guardá tus animaciones con otro nombre.

## Escenarios y escenas

`scripts/crear_escenario.py` genera `biblioteca/escenarios/sala_interrogatorio.blend`. Para sumar otro escenario, agregá una función a `ESCENARIOS` en `estudio3d/escenarios/__init__.py`.

`scripts/escena_madaf_interrogatorio.py` junta el personaje y la sala, anima la actuación y las tres cámaras, y crea `animaciones/madaf_01_interrogatorio.blend`. Con `-- --render --escala 50` también genera el video. Para hacerlo con doble clic, usá `renderizar_madaf.bat`. Renderiza a 15 cuadros por segundo; con `--fps 30`, el doble de cuadros.

## Hacer un Short completo

Cada caso tiene su carpeta en `casos/NOMBRE`, con cuatro archivos: `guion.md`, `tomas.py` (qué pasa en cada toma y cuándo), `sonido.py` (música y efectos) y `textos.py` (subtítulos y fechas).

1. `renderizar_short.bat` genera las tomas en `salida/videos/madaf/`. Si se corta, volvé a abrirlo: saltea las terminadas. Para un borrador rápido, agregá `--saltar 5 --escala 30`. Para rehacer una sola, `--tomas 3 --rehacer`.
2. `python casos/madaf/sonido.py` mezcla la voz con la música y los efectos.
3. `python scripts/montar_short.py --caso madaf` une todo en `salida/videos/madaf_final.mp4`.

Los pasos 2 y 3 necesitan Python, numpy y ffmpeg, no Blender.

El caso Puccio usa los mismos pasos, con `renderizar_puccio.bat`, `casos/puccio/sonido.py` y `--caso puccio`.

Cada caso nuevo lleva también `publicacion.md`, con el título, la descripción, las etiquetas y el comentario fijado.

Para un caso nuevo, copiá la carpeta `casos/madaf`. `estudio3d/tomas.py` trae personajes y escenarios de la biblioteca (`t.personaje`, `t.escenario`) y mueve la cámara (`t.plano`). `estudio3d/poses.py` tiene poses listas: sentar, apoyar las manos, sostener un objeto y respirar.

## Armar una toma rápido

Los lugares ya tienen luces, cámaras y marcas donde se ubica el personaje. No hay que recrear nada.

**Sin código:** doble clic en `nueva_toma.bat`. Pregunta lugar, personaje, expresión, cámara, efectos, duración y calidad. El video queda en `salida/videos/tomas`.

**Con un comando:**

    blender --background --factory-startup --python scripts/crear_toma.py -- --escenario calle_barrio_noche --personaje joven --marca vereda --camara medio --efectos lluvia sirenas --expresion miedo --segundos 4 --calidad notebook

Con `--lista` muestra todo lo disponible. Con `--cuadro 40` guarda una sola imagen, para probar. Con `--guardar` deja también el `.blend` en `animaciones/`.

**Dentro de un caso** (`casos/NOMBRE/tomas.py`):

    from estudio3d.receta import armar

    def toma_02(t):
        armar(t, "calle_barrio_noche", "joven", "vereda", "medio", ("lluvia", "sirenas"), "miedo")

| Calidad | Tamaño | Cuadros por segundo | Para qué |
|---|---|---|---|
| `borrador` | 324×576 | 10 | Ver si la toma funciona |
| `notebook` | 724×1286 | 15 | Versión liviana en la notebook |
| `final` | 1080×1920 | 30 | Entrega, mejor en la PC con placa |

**Tomas sin personaje:** `biblioteca/fondos` tiene cada lugar ya renderizado a 1080×1920. Esto hace un video con un acercamiento lento, sin armar la escena 3D:

    blender --background --factory-startup --python scripts/crear_toma.py -- --fondo ruta_noche_general --segundos 4 --calidad final

### Lugares

Las imágenes de todos están en `biblioteca/fondos/CATALOGO.jpg`.

- **Con día y noche** (`bar_dia`, `bar_noche`): `parada_colectivo`, `callejon`, `estacion_servicio`, `dormitorio`, `living`, `oficina_policial`, `juzgado`, `pasillo_hospital`, `bar`, `aula`, `deposito`, `pasillo_edificio`, `laboratorio`, `interior_auto`.
- **Con día, atardecer y noche:** `calle_barrio`, `ruta`, `bosque`, `cementerio`.
- **Con una sola luz:** `sala_interrogatorio`, `heladeria`, `heladeria_noche`, `celda`, `casa_frente`, `cocina`, `almanaque`, `expediente`, `pizarra_investigacion`.

### Cámaras

`general` y `detalle` son del lugar. `entero`, `medio` y `corto` siguen al personaje, y se corren solas si un mueble tapa la cara.

### Efectos

| Efecto | Qué hace |
|---|---|
| `lluvia` | Lluvia, piso mojado y cielo cubierto. No cae bajo techo |
| `niebla` | Tapa de a poco lo que está lejos |
| `relampago` | Uno o dos relámpagos |
| `sirenas` | Reflejos rojos y azules sobre la escena |
| `patrullero` | Suma un patrullero con las balizas prendidas |
| `parpadeo` | La luz del lugar falla |
| `apagon` | Se corta la luz cerca del final |
| `linterna` | Haz que barre el lugar desde la cámara |
| `polvo` | Partículas en el aire |
| `cinta` | Cinta de «NO PASAR» delante del personaje |

`lluvia`, `niebla` y `relampago` son para exteriores.

### Sumar un lugar

1. Agregá una función en `estudio3d/escenarios/exteriores.py` o `interiores.py`. Las piezas comunes (habitación, ventana, mesa, auto, árbol, farol) están en `comunes.py`. Terminá con `ficha(...)`, que define marcas y cámaras.
2. `scripts/crear_escenario.py -- --escenario NOMBRE` guarda el archivo.
3. `scripts/probar_escenarios.py -- --escenarios NOMBRE` pone un personaje en cada marca y avisa si atraviesa algo, si no pisa el suelo o si la cámara está tapada.
4. `scripts/renderizar_fondos.py -- --escenarios NOMBRE` guarda las imágenes.

## Cambiar la ropa

- **En Blender:** cada prenda tiene su material (`Ropa Campera`, `Ropa Jean`, etc.). En el editor de sombreado, cambiá los nodos `COLOR` y `DESGASTE`.
- **Por parámetros:** copiá `config/ropa/original.json` con otro nombre y cambiá `color`, `tela` (lona, denim, algodon o cuero) y `desgaste`. Después agregá al comando `--ropa oscura --nombre hombre_oscuro`, por ejemplo.

Debajo de la ropa no hay cuerpo modelado: si ocultás la campera, el personaje queda sin brazos.

## Hacer otro personaje

1. Copiá `config/personajes/hombre_base.json` con otro nombre y cambiá los valores.
2. Ejecutá el comando de arriba agregando `--config config/personajes/otro.json`.

Para sumar un peinado, agregá una función a `ESTILOS` en `cabello.py`. Para sumar una prenda, agregala a `PRENDAS` en `ropa.py`.

## Estado

Listo: 13 personajes con rostro, expresiones, ropa y rig; 59 archivos de escenario, con efectos y armado automático de tomas; las 13 tomas del caso Madaf y las 19 del caso Puccio, cada uno con su sonido y su montaje.
Todavía no: ciclos de caminata y labios sincronizados con la voz.

Las tipografías de `recursos/fuentes` son Oswald, con licencia abierta (OFL).

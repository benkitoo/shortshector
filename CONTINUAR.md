# Seguir en otra computadora

Estado al 22 de diciembre de 2026.

## Preparar la compu

1. Instalá Blender 4.5 LTS en la carpeta que propone el instalador.
2. Descargá este repositorio: botón **Code > Download ZIP**, o `git clone`.
3. Para una toma nueva, doble clic en `nueva_toma.bat`. Para rehacer el corto de Madaf, `renderizar_short.bat`: genera las 13 tomas en `salida\videos\madaf`. Si se corta, volvé a abrirlo y sigue.

Si Blender quedó en otra carpeta, cambiá la línea `set "BLENDER=..."` de los `.bat`.

Para trabajar con Claude, abrí esta carpeta en Claude Code o agregá el repositorio al proyecto, y pedile que lea este archivo y `README.md`.

Antes de animar una toma nueva, leé `aprendizaje/README.md`.

## Qué está listo

- Personajes: hombre base (aspecto aprobado: no cambiarlo sin guardar una copia), Nelson joven, Nelson mayor, Claudia adolescente y Claudia adulta.
- 49 archivos de escenario en `biblioteca/escenarios`, con marcas, cámaras y efectos listos. Para armar una toma: `nueva_toma.bat`. Ver «Armar una toma rápido» en `README.md`.
- Caso Madaf: guion, fuentes, narración, 13 tomas animadas, música, efectos, subtítulos y montaje.

Los pasos para armar el video están en `README.md`, en «Hacer un Short completo». Las decisiones de cada toma, en `casos/madaf/plan_de_tomas.md`.

## Velocidad del render

Medido en el servidor de Claude, sin placa de video, en un cuadro del plano medio a 432×768 y 8 muestras:

| Prueba | Segundos por cuadro |
|---|---|
| Como estaba | 14,5 |
| Sin subdividir al personaje al renderizar | 8,6 |
| Lo anterior y sin las piernas que tapa la mesa | 7,8 |
| Sin subdividir, a 540×960 | 10,2 |
| Sin sombras (descartado: pierde el clima) | 9,4 |

- Quitar la subdivisión no cambió la imagen a simple vista. Ya está aplicado en `aligerar()`, en `estudio3d/escena.py`.
- Con 1 muestra por cuadro, un cuadro ya tardaba unos 8 segundos: casi la mitad del tiempo no depende de la calidad.
- Quitar el brillo de piel y telas y bajar la resolución de las sombras casi no ayudó.
- Con una GTX 1660 Super, 1080×1920 y 16 muestras: 1,8 segundos por cuadro. Con esa placa conviene renderizar todo a 30 cuadros por segundo.

## Caso Diego Fernández Lima (en curso)

Carpeta `casos/coghlan`: guion verificado, narración, 16 tomas, sonido y textos. Para renderizarlo: `renderizar_short.py -- --caso coghlan`. Leer `datos_y_fuentes.md` antes de publicar: la causa sigue abierta. Video final montado el 22/12/2026 (`salida/videos/coghlan_final.mp4` en los archivos del proyecto), a la espera de la revisión de Ben.

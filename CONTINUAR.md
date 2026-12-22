# Seguir en otra computadora

Estado al 22 de diciembre de 2026.

## Preparar la compu

1. Instalá Blender 4.5 LTS en la carpeta que propone el instalador.
2. Descargá este repositorio: botón **Code > Download ZIP**, o `git clone`.
3. Doble clic en `renderizar_madaf.bat`. Genera la toma del interrogatorio en `salida\videos\madaf_01_interrogatorio.mp4`. Reemplaza `animaciones\madaf_01_interrogatorio.blend`. Al final muestra cuánto tardó cada cuadro.

Si Blender quedó en otra carpeta, cambiá la línea `set "BLENDER=..."` de los `.bat`.

Para trabajar con Claude, abrí esta carpeta en Claude Code o agregá el repositorio al proyecto, y pedile que lea este archivo y `README.md`.

## Qué está listo

- Personaje masculino con ropa, seis expresiones y rig de cuerpo y cara. Aspecto aprobado: no cambiarlo sin guardar una copia.
- Nelson joven: `config/personajes/joven.json`. Es una versión aparte, con flequillo y campera de jean.
- Sala de interrogatorio reutilizable.
- Toma del interrogatorio: 6 segundos, tres cámaras, animada. Falta el render final.
- Guion y fuentes del caso, en `casos/madaf`.

## Qué falta para el Short

1. Renderizar la toma del interrogatorio y revisarla en movimiento.
2. Construir los escenarios y personajes que marca el plan de tomas. Aprobado: animar cerca de la mitad y resolver el resto con imágenes fijas, zoom lento, textos y fechas, a 15 cuadros por segundo.
3. Voz, música y efectos. El guion pide una pausa y un cambio de música antes de «Claudia Díaz estaba viva».
4. Edición final en 9:16 con subtítulos.

El plan completo, con cada toma y su duración, está en `casos/madaf/plan_de_tomas.md`.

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
- A 15 cuadros por segundo se renderiza la mitad de los cuadros. Para 30, agregá `--fps 30`.
- Con placa de video los tiempos van a ser otros: medilos de nuevo antes de estimar el Short completo.

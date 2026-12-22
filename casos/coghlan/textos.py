"""Textos en pantalla del caso Diego Fernández Lima. Los tiempos salen de la narración, en segundos.

En los subtítulos, `|` separa lo que se ve de una vez y `*palabra*` la destaca.
Un cuarto valor cambia la altura del texto (de 0, arriba, a 1920).
"""

SUBTITULOS = [
    (0.00, 1.85, "En *1984*"), (1.87, 3.02, "*desapareció* | un chico"), (3.05, 4.90, "de *16 años*."),
    (5.20, 7.30, "Estaba *enterrado* | en el jardín"), (7.60, 9.25, "de un compañero | de *colegio*."),
    (9.44, 12.50, "Se llamaba | *Diego* | *Fernández Lima*."),
    (13.12, 14.33, "La policía | lo tomó como"), (14.35, 15.70, "una *fuga* de hogar."),
    (16.00, 16.98, "Su familia | lo *buscó*"), (17.01, 18.70, "más de *40 años*."),
    (18.96, 21.20, "En mayo | de *2025*,"), (21.41, 22.82, "unos albañiles | trabajaban"), (22.85, 24.35, "en una casa | de *Coghlan*"),
    (24.55, 26.95, "donde había vivido | *Gustavo Cerati*."),
    (27.41, 29.10, "Y aparecieron | *huesos*."), (29.48, 31.35, "Venían del terreno | *de al lado*."),
    (31.53, 32.80, "Eran de *Diego*."), (32.98, 34.30, "Los peritos | confirmaron"), (34.32, 36.05, "que tuvo una | *muerte violenta*."),
    (36.34, 38.50, "Ahí vivía la familia | de Cristian Graf,"), (38.58, 40.00, "su *excompañero*."),
    (40.52, 42.95, "La Justicia lo investigó | por *encubrimiento*"), (43.01, 44.40, "y lo *sobreseyó*,"),
    (44.54, 47.20, "pero la Cámara | *anuló* esa decisión."),
    (47.87, 48.95, "Él dice que | *no sabía*"), (48.98, 50.35, "que el cuerpo | estaba ahí."),
    (50.55, 52.10, "La causa | sigue *abierta*"), (52.14, 54.00, "y no hay | *ningún condenado*."),
    (54.57, 56.25, "Diego *volvió* | con su familia."), (56.35, 58.60, "Falta saber | *quién* | lo enterró ahí."),
]

# (desde, hasta, renglón chico, renglón grande)
TITULOS = [(.60, 4.80, "BUENOS AIRES", "1984"), (19.30, 24.20, "COGHLAN", "2025")]

AVISO = "RECONSTRUCCIÓN"
CIERRE = (59.60, 62.80, "Caso Diego Fernández Lima", "Reconstrucción con personajes ficticios. La causa sigue abierta y no hay condenados")

# fundidos entre una toma y la siguiente
FUNDIDOS = {1: .8}

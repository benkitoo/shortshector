"""Textos en pantalla del caso Puccio. Los tiempos salen de la narración, en segundos.

En los subtítulos, `|` separa lo que se ve de una vez y `*palabra*` la destaca.
Un cuarto valor cambia la altura del texto (de 0, arriba, a 1920).
"""

SUBTITULOS = [
    (0.00, 2.48, "Imaginate descubrir | que la familia | de tu *amigo*"), (2.52, 4.27, "tiene a una persona | *secuestrada*"), (4.28, 5.95, "en el *sótano* | de su casa."),
    (6.14, 7.60, "Y lo más | *perturbador*:"), (7.80, 9.80, "*nadie* | sospechaba nada."),
    (13.50, 15.90, "Los Puccio parecían | una familia *normal*."),
    (16.06, 18.08, "Respetados, | conocidos,"), (18.12, 19.78, "y con un hijo, | *Alejandro*,"), (19.80, 21.60, "que había llegado | a jugar en *Los Pumas*."),
    (21.90, 23.62, "Pero detrás | de esa fachada,"), (23.66, 26.70, "el *padre* dirigía | una banda de | *secuestradores*."),
    (26.78, 28.10, "Y escondían | a las víctimas"), (28.20, 29.95, "ahí mismo, | en su *casa*."),
    (30.28, 31.78, "Mientras, | *arriba*,"), (31.82, 33.65, "la vida seguía | como si *nada*."),
    (33.84, 36.30, "Y hay un detalle | todavía más | *inquietante*."), (36.60, 39.12, "Dos de esas víctimas | jugaban al *rugby*,"), (39.14, 40.65, "y *conocían* | a Alejandro."),
    (40.86, 42.66, "Compartían | el mismo *ambiente*,"), (42.70, 44.00, "los mismos | *partidos*."),
    (44.28, 45.95, "¿Cómo podés | cruzarte con alguien"), (45.96, 47.04, "en una *cancha*..."), (47.07, 48.50, "y después tenerlo | *secuestrado*"), (48.54, 50.00, "en tu *propia* | casa?"),
    (53.62, 54.90, "la *policía* | entró."), (54.98, 57.34, "En el sótano | encontró a | una mujer,"), (57.36, 58.02, "*viva*,"), (58.06, 60.05, "después de | *32 días*."),
    (60.18, 61.44, "Otras *tres* | víctimas"), (61.46, 63.00, "no habían | *sobrevivido*."),
    (63.14, 64.70, "En el club, | sus compañeros"), (64.74, 65.76, "*no podían* | creer"), (65.78, 67.85, "que Alejandro | fuera parte de *eso*."),
    (68.02, 69.60, "Años después, | la Justicia"), (69.62, 71.50, "lo condenó a | *prisión perpetua*."),
    (71.62, 73.52, "Así cayó | el *clan Puccio*."), (73.62, 75.05, "La familia | *respetable*"), (75.08, 76.72, "que escondía una | de las historias"), (76.75, 79.45, "criminales más | *escalofriantes* | del país."),
]

# (desde, hasta, renglón chico, renglón grande)
TITULOS = [(10.35, 13.25, "SAN ISIDRO, ARGENTINA", "1982"), (51.20, 53.95, "AGOSTO DE", "1985")]

AVISO = "RECONSTRUCCIÓN"
CIERRE = (79.60, 81.40, "El clan Puccio", "Reconstrucción con personajes ficticios, basada en notas periodísticas")

# fundido entre una toma y la siguiente: el lugar del compañero queda vacío
FUNDIDOS = {12: .7}

# sin fundido desde negro: el primer cuadro ya muestra la mesa y el primer subtítulo
ENTRADA = 0

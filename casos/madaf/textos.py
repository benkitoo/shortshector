"""Textos en pantalla del caso Madaf. Los tiempos salen de la narración, en segundos.

En los subtítulos, `|` separa lo que se ve de una vez y `*palabra*` la destaca.
Un cuarto valor cambia la altura del texto (de 0, arriba, a 1920).
"""

SUBTITULOS = [
    (0.00, 2.35, "Lo acusaron | de *matar* | a una adolescente."),
    (2.49, 4.70, "Pero la chica | *nunca* había muerto."),
    (8.68, 9.95, "Nelson Madaf,"), (10.07, 11.80, "de *19 años*,"),
    (12.02, 13.10, "sale a tomar | un helado"), (13.15, 14.30, "con Claudia Díaz,"), (14.37, 15.40, "de *15*."),
    (16.16, 17.80, "Después de | ese encuentro,"), (17.95, 19.10, "Claudia *desaparece*"), (19.20, 20.50, "sin dejar *rastro*."),
    (20.94, 23.20, "Las sospechas | caen sobre *Nelson*."), (23.87, 25.10, "Lo detuvieron | recién"), (25.16, 27.35, "en *1993*."),
    (27.81, 29.10, "Según su | abogado,"), (29.19, 31.30, "confesó el crimen | bajo *tortura*."),
    (31.65, 33.05, "Estuvo *preso*"), (33.09, 35.60, "hasta *1995*,"), (36.03, 36.90, "cuando lo | liberaron"), (36.97, 38.40, "por falta | de *pruebas*."),
    (38.86, 39.95, "Tres años | después,", 1520), (40.01, 42.05, "en *1998*,", 1520), (42.43, 44.50, "se confirmó algo | que *nadie* esperaba.", 1520),
    (46.05, 48.20, "Claudia Díaz | estaba *viva*."),
    (48.73, 49.95, "Se había ido | de su casa"), (49.99, 51.60, "por *violencia* | *familiar*"), (51.77, 53.15, "y vivía en | *San Juan*,"),
    (53.23, 54.80, "con su *propia* | *familia*."),
    (55.21, 57.05, "Nelson *nunca* recibió | una reparación"), (57.10, 58.60, "a la altura de | lo que sufrió."), (58.86, 60.90, "Murió en *2025*."),
    (61.56, 63.45, "¿Cuántos años | puede *perder* | una persona"), (63.54, 65.30, "por un crimen | que *nunca* *existió*?"),
]

# (desde, hasta, renglón chico, renglón grande)
TITULOS = [(5.05, 8.35, "SAN LUIS, ARGENTINA", "1989"), (25.10, 27.40, "LA DETENCIÓN", "1993"),
           (51.80, 54.75, "CAUCETE", "SAN JUAN"), (58.95, 61.00, "", "2025")]

AVISO = "RECONSTRUCCIÓN"
CIERRE = (66.75, 68.40, "Caso Nelson Madaf", "Reconstrucción con personajes ficticios, basada en notas periodísticas")

# fundidos entre una toma y la siguiente: el banco queda vacío y la silla también
FUNDIDOS = {3: .8, 11: .7}

"""
Purpose: World entities and facts for the crime KB.
Example: PERSONS[0] -> "MlleRose"
"""

PERSONS = ["MlleRose", "ColonelMoutarde", "ProfPlum", "MmeLeblanc", "MmePervenche", "MonsieurOlive"]
WEAPONS = ["Couteau", "Revolver", "Corde", "Chandelier", "Matraque"]
ROOMS = ["Cuisine", "Salon", "Bibliotheque", "Bureau", "Cave"]

# Graphe de deplacement (touches a/s/d/w) entre les pieces : un anneau complet
# (d = sens horaire, a = sens anti-horaire) donc on peut naviguer en boucle,
# plus un raccourci Cuisine <-> Bibliotheque (s / w).
ROOM_GRAPH = {
    "Cuisine": {"d": "Salon", "a": "Cave", "s": "Bibliotheque"},
    "Salon": {"d": "Bibliotheque", "a": "Cuisine"},
    "Bibliotheque": {"d": "Bureau", "a": "Salon", "w": "Cuisine"},
    "Bureau": {"d": "Cave", "a": "Bibliotheque"},
    "Cave": {"d": "Cuisine", "a": "Bureau"},
}

BASE_FACTS = [
    # Les faits divers
    "Personne_Piece(MlleRose, Cuisine)",
    "Personne_Piece(ColonelMoutarde, Salon)",
    "Personne_Piece(ProfPlum, Bibliotheque)",
    "Personne_Piece(MmePervenche, Bureau)",
    "Personne_Piece(MonsieurOlive, Cave)",
    "Arme_Piece(Couteau, Bibliotheque)",
    "Arme_Piece(Revolver, Salon)",
    "Arme_Piece(Matraque, Bureau)",
    "Arme_Piece(Chandelier, Cave)",
    "Possede(MmeLeblanc, Corde)",

    # Les faits relier au crime
    "EstMort(MlleRose)",
    "MarqueCou(MlleRose)",
    "EstVivant(ColonelMoutarde)",
    "EstVivant(ProfPlum)",
    "EstVivant(MmeLeblanc)",
    "EstVivant(MmePervenche)",
    "EstVivant(MonsieurOlive)",

    # Chronologie
    "HeureCrime(9)",
    "Personne_Piece_Heure(ColonelMoutarde, Salon, 10)",
    "Personne_Piece_Heure(ProfPlum, Bibliotheque, 10)",
    "Personne_Piece_Heure(MmePervenche, Bureau, 10)",
    "Personne_Piece_Heure(MonsieurOlive, Cave, 10)",
]

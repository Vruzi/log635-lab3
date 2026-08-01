"""
Purpose: World entities and starting facts for the crime KB (FOL strings).
Example: PERSONS[0] -> "MlleRose"
"""

PERSONS = ["MlleRose", "ColonelMoutarde", "ProfPlum", "MmeLeblanc", "MmePervenche", "MonsieurOlive"]
WEAPONS = ["Couteau", "Revolver", "Corde", "Chandelier", "Matraque"]
ROOMS = ["Cuisine", "Salon", "Bibliotheque", "Bureau", "Cave"]

BASE_FACTS = [
    # Ce qui a ete constate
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

    # La victime
    "EstMort(MlleRose)",
    "MarqueCou(MlleRose)",
    "EstVivant(ColonelMoutarde)",
    "EstVivant(ProfPlum)",
    "EstVivant(MmeLeblanc)",
    "EstVivant(MmePervenche)",
    "EstVivant(MonsieurOlive)",

    # Chronologie (+1h calcule dans buildKB)
    "HeureCrime(9)",
    "Personne_Piece_Heure(ColonelMoutarde, Salon, 10)",
    "Personne_Piece_Heure(ProfPlum, Bibliotheque, 10)",
    "Personne_Piece_Heure(MmePervenche, Bureau, 10)",
    "Personne_Piece_Heure(MonsieurOlive, Cave, 10)",
]

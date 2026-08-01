"""
Purpose: FOL inference rules for the crime KB
"""

RULES = [
    # Piece du crime : ou la victime a ete trouvee
    "EstMort(x) & Personne_Piece(x, y) ==> PieceCrime(y)",

    # Arme du crime : trouvee dans la piece du crime ex: marque au cou = corde
    "PieceCrime(x) & Arme(y) & Arme_Piece(y, x) ==> ArmeCrime(y)",
    "EstMort(x) & MarqueCou(x) ==> ArmeCrime(Corde)",
    "EstMort(x) & MarqueTete(x) ==> ArmeCrime(Chandelier)",
    "EstMort(x) & MarqueTete(x) ==> ArmeCrime(Matraque)",

    "EstMort(x) ==> Victime(x)",
    "EstMort(x) ==> Innocent(x)",

    "EstVivant(p) & ArmeCrime(a) & Possede(p, a) ==> Suspect(p)",

    ("EstVivant(p) & UneHeureApresCrime(h1) & Personne_Piece_Heure(p,r2,h1)"
     " & PieceCrime(r1) & PieceDifferente(r1,r2)"
     " & ArmeCrime(a) & Arme_Piece(a,r2) ==> Suspect(p)"),

    ("EstVivant(p) & UneHeureApresCrime(h1) & Personne_Piece_Heure(p,r2,h1)"
     " & PieceCrime(r1) & PieceDifferente(r1,r2)"
     " & ArmeCrime(a1) & Arme_Piece(a2,r2) & ArmeDifferente(a1,a2) ==> Innocent(p)"),
]

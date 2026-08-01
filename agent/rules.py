"""
Purpose: FOL inference rules for the crime KB, as "A(x) & B(x,y) ==> C(y)" strings.
Example: RULES[0] -> "EstMort(x) & Personne_Piece(x, y) ==> PieceCrime(y)"
"""

RULES = [
    # Piece du crime : ou la victime a ete trouvee
    "EstMort(x) & Personne_Piece(x, y) ==> PieceCrime(y)",

    # Arme du crime : trouvee dans la piece du crime, marque au cou = corde,
    # marque a la tete = objet contondant (chandelier ou matraque)
    "PieceCrime(x) & Arme(y) & Arme_Piece(y, x) ==> ArmeCrime(y)",
    "EstMort(x) & MarqueCou(x) ==> ArmeCrime(Corde)",
    "EstMort(x) & MarqueTete(x) ==> ArmeCrime(Chandelier)",
    "EstMort(x) & MarqueTete(x) ==> ArmeCrime(Matraque)",

    # Victime : ni suspecte ni coupable
    "EstMort(x) ==> Victime(x)",
    "EstMort(x) ==> Innocent(x)",

    # Suspect : vivant + en possession de l'arme du crime
    "EstVivant(p) & ArmeCrime(a) & Possede(p, a) ==> Suspect(p)",

    # Suspect : vivant, vu 1h apres dans une autre piece contenant l'arme du crime
    ("EstVivant(p) & UneHeureApresCrime(h1) & Personne_Piece_Heure(p,r2,h1)"
     " & PieceCrime(r1) & PieceDifferente(r1,r2)"
     " & ArmeCrime(a) & Arme_Piece(a,r2) ==> Suspect(p)"),

    # Innocent : vivant, vu 1h apres dans une piece avec une arme differente
    ("EstVivant(p) & UneHeureApresCrime(h1) & Personne_Piece_Heure(p,r2,h1)"
     " & PieceCrime(r1) & PieceDifferente(r1,r2)"
     " & ArmeCrime(a1) & Arme_Piece(a2,r2) & ArmeDifferente(a1,a2) ==> Innocent(p)"),
]

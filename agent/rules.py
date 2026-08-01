# Fichier de règles modifiables pour le module Logik
# Chaque règle est un dictionnaire avec :
# - conditions : liste de faits requis
# - conclusion : fait déduit
# - name : nom optionnel de la règle

RULES = [
    {
        "name": "Suspect quand personne et arme sont dans la même pièce",
        "conditions": [
            ("est_dans", "MlleRose", "Cuisine"),
            ("arme_dans", "Couteau", "Cuisine"),
        ],
        "conclusion": ("suspect_possible", "MlleRose"),
    },
    {
        "name": "Suspect possible pour Colonel Moutarde",
        "conditions": [
            ("est_dans", "ColonelMoutarde", "Salon"),
            ("arme_dans", "Revolver", "Salon"),
        ],
        "conclusion": ("suspect_possible", "ColonelMoutarde"),
    },
    {
        "name": "Suspect principal si motif connu",
        "conditions": [
            ("a_motif", "ProfPlum"),
            ("est_dans", "ProfPlum", "Bibliotheque"),
        ],
        "conclusion": ("suspect_principal", "ProfPlum"),
    },
]

# Tu peux ajouter des règles ici. Par exemple :
# {
#     "name": "Regle exemple",
#     "conditions": [
#         ("est_dans", "X", "P"),
#         ("arme_dans", "A", "P"),
#     ],
#     "conclusion": ("suspect_possible", "X"),
# },

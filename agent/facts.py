"""
Purpose: World entities and facts for the crime KB.
Example: PERSONS[0] -> "Mustard"
"""

PERSONS = ["Mustard", "Peacock", "Scarlet", "Plum", "White"]
WEAPONS = ["Corde", "Fusil", "Couteau"]
ROOMS = ["Cuisine", "Salon", "Bureau", "Garage", "Bibliotheque", "Cave"]

# utilisé pour généré le monde (ça a pas tant rapport ici mais c'est plus facile d'y penser si on ajoute des armes)
WEAPON_MARKS = {
    "Corde": "MarqueCou",
    "Fusil": "MarqueTorse",
    "Couteau": "MarqueDos",
}
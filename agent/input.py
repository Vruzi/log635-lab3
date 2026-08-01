import os
import nltk
from nltk import load_parser
from logic import Manoir, Enqueteur
from Logik import buildKB


dossier_grammaires = os.path.abspath('../3-3_reasoning_system/grammars')
if dossier_grammaires not in nltk.data.path:
    nltk.data.path.append(dossier_grammaires)

fichiers_grammaire = [
    'arme_piece.fcfg',
    'personne_marque.fcfg',
    'personne_morte_heure.fcfg',
    'personne_morte.fcfg',
    'personne_piece_heure.fcfg',
    'personne_piece.fcfg',
    'personne_vivant.fcfg'
]

AIDE = """
Deplacement : nord, sud, est, ouest (ou z, s, q, d), ou les fleches du clavier.
"""

def analyser_input_utilisateur(enqueteur, manoir):
    entree = input(f"Vous êtes dans : {enqueteur.current_room}. Que faites-vous ? ")

    mapping_fleches = {
        'nord': ['\x1b[A', '\033[A', '^[[A'],
        'sud': ['\x1b[B', '\033[B', '^[[B'],
        'est': ['\x1b[C', '\033[C', '^[[C'],
        'ouest': ['\x1b[D', '\033[D', '^[[D']
    }

    for direction, sequences in mapping_fleches.items():
        if any(seq in entree for seq in sequences):
            entree = direction
            break


    if entree.lower() in ["nord", "sud", "est", "ouest", "s", "q", "d", "z"]:

        direction_finale = entree.lower()
        if direction_finale == 'z': direction_finale = 'nord'
        elif direction_finale == 's': direction_finale = 'sud'
        elif direction_finale == 'q': direction_finale = 'ouest'
        elif direction_finale == 'd': direction_finale = 'est'

        next_room = manoir.get_next_room(enqueteur.current_room, direction_finale)

        if next_room:
            enqueteur.current_room = next_room
            print(f"Vous entrez dans : {enqueteur.current_room}")
        else:
            print("Il n'y a pas de passage dans cette direction.")
        
        return None
    if entree.lower() == 'quitter':
        print("Fin de l'enquête. Au revoir !")
        exit()
    if entree.lower() in ["aide", "help", "?"]:
        print(AIDE)
        return None

    # Logique d'analyse des indices (si ce n'était pas un déplacement)
    tokens = entree.split()

    for fichier_grammaire in fichiers_grammaire:
        try:

            analyseur = load_parser(fichier_grammaire, trace=0)
            arbres = list(analyseur.parse(tokens))

            if len(arbres) > 0:
                for arbre in arbres:
                    fait_logique = arbre.label()['SEM']
                    print(f"Indice compris grâce à {fichier_grammaire} -> {fait_logique}")
                    return fait_logique 
                    
        except ValueError as e:
            if "Grammar does not cover" not in str(e):
                print(f"Erreur de syntaxe dans {fichier_grammaire} : {e}")
            continue

    print("Désolé, je n'ai pas compris cet indice avec mes règles actuelles.")
    return None

if __name__ == "__main__":
    manoir = Manoir()
    enqueteur = Enqueteur(start_room='Hall')
    kb = buildKB()

    print("Bienvenue dans l'enquête du Manoir Astier !")
    print("Utilisez les commandes nord, sud, est, ouest (ou z, s, q, d) pour vous déplacer.")
    print("Entrez des indices pour les analyser.")
    print("Entrez 'quitter' pour terminer le jeu, ou 'aide' pour la liste des commandes.")

    while True:
        fait = analyser_input_utilisateur(enqueteur, manoir)
        if fait:
            # À valider
            # ajoute a la base de connaissances) :
            kb.tell(str(fait))
            print(f"Nouveau fait ajouté à la base de connaissances : {fait}")
        

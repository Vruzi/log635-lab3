import os
import sys
import unicodedata
import nltk
from nltk import load_parser
from Logik import buildKB, Enqueteur

sys.stdin.reconfigure(encoding="utf-8")
sys.stdout.reconfigure(encoding="utf-8")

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
Deplacement : a, s, d, w, ou les fleches du clavier.
Questions fixes : suspect / meurtrier / coupable, innocent, victime, arme, piece, heure, bilan.
Questions dynamiques : "qui possede <arme>", "qui est dans <piece>", "ou est <personne>".
"""

def sans_accents(texte):
    normalise = unicodedata.normalize("NFKD", texte)
    return "".join(c for c in normalise if not unicodedata.combining(c))

def trouve_entite(texte_normalise, noms):
    # Cherche si un des noms connus (personne/arme/piece) apparait comme mot
    # dans le texte deja normalise (sans accents, en minuscules).
    mots = texte_normalise.split()
    for nom in noms:
        if sans_accents(nom).lower() in mots:
            return nom
    return None

def investigation(texte, kb):
    texte_norm = sans_accents(texte).lower()

    qui = "qui" in texte_norm
    ou_est = texte_norm.startswith("ou ") or "ou est" in texte_norm or "ou se trouve" in texte_norm
    quand = "quand" in texte_norm

    personne = trouve_entite(texte_norm, kb.persons)
    arme_nommee = trouve_entite(texte_norm, kb.weapons)
    piece_nommee = trouve_entite(texte_norm, kb.rooms)

    parle_arme = "arme" in texte_norm or "possede" in texte_norm
    parle_piece = "piece" in texte_norm or "lieu" in texte_norm
    parle_victime = "victime" in texte_norm
    parle_suspect = any(mot in texte_norm for mot in ["suspect", "meurtrier", "coupable"])
    parle_innocent = "innocent" in texte_norm
    parle_heure = "heure" in texte_norm
    parle_bilan = any(mot in texte_norm for mot in ["bilan", "resume"])

    # "Qui possede <arme nommee>" (ou l'arme du crime, par defaut, si aucune n'est nommee)
    if qui and (arme_nommee or parle_arme):
        cible = arme_nommee or kb.getCrimeWeapon()
        if cible is None:
            return "L'arme du crime n'est pas encore connue."
        detenteurs = kb.askAll(f"Possede(x, {cible})")
        return f"Possede {cible} : {detenteurs}" if detenteurs else f"Personne n'est connu pour posseder {cible}."

    # "Qui est dans <piece nommee>"
    if qui and piece_nommee:
        occupants = kb.askAll(f"Personne_Piece(x, {piece_nommee})")
        return f"Dans {piece_nommee} : {occupants}" if occupants else f"Personne connu dans {piece_nommee}."

    # "Ou est/se trouve <personne nommee>"
    if (ou_est or qui) and personne:
        lieux = kb.askAll(f"Personne_Piece({personne}, x)")
        return f"{personne} est dans : {lieux}" if lieux else f"Position de {personne} inconnue."

    # Questions fixes sur le crime (repondent toujours a propos DU crime, pas d'une entite nommee)
    if parle_suspect:
        return f"Suspect(s) : {kb.getSuspects()}"
    if parle_innocent:
        return f"Innocent(s) : {kb.getInnocents()}"
    if parle_victime:
        return f"Victime : {kb.getVictim()}"
    if parle_arme:
        return f"Arme du crime : {kb.getCrimeWeapon()}"
    if parle_piece:
        return f"Piece du crime : {kb.getCrimeRoom()}"
    if quand or parle_heure:
        return f"Heure du crime : {kb.getCrimeHour()}"
    if parle_bilan:
        return (f"Victime : {kb.getVictim()} | Piece : {kb.getCrimeRoom()} | "
                f"Heure : {kb.getCrimeHour()} | Arme : {kb.getCrimeWeapon()} | "
                f"Suspects : {kb.getSuspects()} | Innocents : {kb.getInnocents()}")

    return None

def analyser_input_utilisateur(enqueteur, kb):
    entree = input(f"Vous êtes dans : {enqueteur.current_room}. Que faites-vous ? ")

    mapping_fleches = {
        'w': ['\x1b[A', '\033[A', '^[[A'],
        's': ['\x1b[B', '\033[B', '^[[B'],
        'd': ['\x1b[C', '\033[C', '^[[C'],
        'a': ['\x1b[D', '\033[D', '^[[D']
    }

    for direction, sequences in mapping_fleches.items():
        if any(seq in entree for seq in sequences):
            entree = direction
            break


    if entree.lower() in ["a", "s", "d", "w"]:
        next_room = enqueteur.move(entree.lower())

        if next_room:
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

    reponse = investigation(entree, kb)
    if reponse is not None:
        print(reponse)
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
    enqueteur = Enqueteur()
    kb = buildKB()

    print("Bienvenue dans l'enquête du Manoir Astier !")
    print("Utilisez les commandes a, s, d, w (ou les touches fléchées) pour vous déplacer.")
    print("Entrez des indices pour les analyser.")
    print("Entrez 'quitter' pour terminer le jeu, ou 'aide' pour la liste des commandes.")

    while True:
        fait = analyser_input_utilisateur(enqueteur, kb)
        if fait:
            # À valider
            # ajoute a la base de connaissances) :
            kb.tell(str(fait))
            print(f"Nouveau fait ajouté à la base de connaissances : {fait}")
        

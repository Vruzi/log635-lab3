import argparse
import os
import sys
import unicodedata
import nltk
from nltk import load_parser
from Logik import buildKB, Enqueteur
from ascii_map import render_map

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
Actions d'enquete : "examiner <personne>" (corps), "interroger <personne>" (alibi).
Accusation : "<personne> est le meurtrier/coupable" -- termine le jeu si c'est correct.
Carte : "carte" ou "map" -- affiche ce que vous avez decouvert jusqu'ici.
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


def poser_question_oui_non(question):
    try:
        from tts import parler, ecouter
        parler(question)
        reponse = ecouter()
        if reponse:
            reponse_norm = sans_accents(reponse).lower()
            if "oui" in reponse_norm:
                return True
            if "non" in reponse_norm:
                return False
    except Exception:
        pass

    reponse = input(f"{question} (oui/non) ")
    return sans_accents(reponse).strip().lower().startswith("o")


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


def accusation(texte, kb):
    # "<personne> est le meurtrier/coupable" : une accusation, pas juste une
    # question sur les suspects. Correcte si <personne> fait partie des
    # suspects actuels de la KB -- dans ce cas, le jeu se termine.
    texte_norm = sans_accents(texte).lower()
    if not any(mot in texte_norm for mot in ["meurtrier", "coupable"]):
        return None

    personne = trouve_entite(texte_norm, kb.persons)
    if not personne:
        return None

    suspects = {str(s) for s in kb.getSuspects()}
    if personne in suspects:
        return f"Felicitations, l'enquete est resolue : {personne} est bien le coupable !", True
    return f"Ce n'est pas {personne}. L'enquete continue.", False


def action_enquete(texte, world, discovery, current_room=None):
    # Actions qui font progresser la decouverte : examiner un corps,
    # interroger un suspect. Retourne un message ou None si `texte` ne
    # correspond à aucune de ces actions.
    texte_norm = sans_accents(texte).lower()
    personne = trouve_entite(texte_norm, world.persons)

    parle_examiner = texte_norm.startswith("examin")  # examine/examiner/examinez

    if parle_examiner:
        # Pas de nom donne ("examine corps") : par defaut, le corps de la
        # victime si elle a deja ete decouverte dans la piece courante.
        if not personne:
            if current_room == world.person_room.get(world.victim):
                personne = world.victim
        if personne:
            resultat = discovery.examine_body(personne, poser_question_oui_non)
            return resultat or f"Rien a examiner chez {personne}."
        return "Examiner qui ou quoi, exactement ?"

    if texte_norm.startswith("interrog"):  # interroge/interroger/interrogez
        if personne:
            resultat = discovery.interrogate_alibi(personne, poser_question_oui_non)
            return resultat or f"{personne} n'a rien de plus a dire."
        return "Interroger qui, exactement ?"

    return None


def analyser_input_utilisateur(enqueteur, kb, world, discovery):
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
            for message in discovery.on_enter_room(enqueteur.current_room):
                print(" ", message)
        else:
            print("Il n'y a pas de passage dans cette direction.")

        return None
    if entree.lower() == 'quitter':
        print("Fin de l'enquête. Au revoir !")
        exit()
    if entree.lower() in ["aide", "help", "?"]:
        print(AIDE)
        return None
    if entree.lower() in ["carte", "map"]:
        print(render_map(kb, discovery, enqueteur.current_room, world.room_graph))
        return None

    action = action_enquete(entree, world, discovery, current_room=enqueteur.current_room)
    if action is not None:
        print(action)
        return None

    verdict = accusation(entree, kb)
    if verdict is not None:
        message, correct = verdict
        print(message)
        if correct:
            exit()
        return None

    reponse = investigation(entree, kb)
    if reponse is not None:
        print(reponse)
        return None

    # Logique d'analyse des indices (si ce n'etait pas un deplacement/une
    # action/une question) : un indice ecrit/vocal est parsé par la
    # grammaire, puis valide contre le world avant d'être
    # transmis a la KB. Un indice faux ou hors-sujet est ignore.
    tokens = entree.split()

    for fichier_grammaire in fichiers_grammaire:
        try:
            analyseur = load_parser(fichier_grammaire, trace=0)
            arbres = list(analyseur.parse(tokens))

            if len(arbres) > 0:
                for arbre in arbres:
                    fait_logique = arbre.label()['SEM']
                    message = discovery.tell_clue(str(fait_logique))
                    print(f"Indice compris grâce à {fichier_grammaire} -> {fait_logique}")
                    print(message)
                    return None

        except ValueError as e:
            if "Grammar does not cover" not in str(e):
                print(f"Erreur de syntaxe dans {fichier_grammaire} : {e}")
            continue

    print("Désolé, je n'ai pas compris cet indice avec mes règles actuelles.")
    return None


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Enquete du Manoir Astier")
    parser.add_argument(
        "seed", nargs="?", type=int, default=None,
        help="Seed pour rejouer une enquete precise (omis = enquete aleatoire)")
    args = parser.parse_args()

    kb, world, discovery = buildKB(args.seed)
    enqueteur = Enqueteur(world.room_graph)

    print("Bienvenue dans l'enquête du Manoir Astier !")
    print(f"Seed de cette enquête : {world.seed}  "
          f"(relancer avec 'python input.py {world.seed}' pour la rejouer)")
    print("Utilisez les commandes a, s, d, w (ou les touches fléchées) pour vous déplacer.")
    print("Entrez des indices pour les analyser, 'examiner <personne>' ou 'interroger <personne>'.")
    print("Entrez 'quitter' pour terminer le jeu, ou 'aide' pour la liste des commandes.")

    # Reveler ce qui se trouve dans la piece de depart, comme si le joueur
    # venait d'y entrer.
    for message in discovery.on_enter_room(enqueteur.current_room):
        print(" ", message)

    while True:
        analyser_input_utilisateur(enqueteur, kb, world, discovery)
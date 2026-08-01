"""
Interface en ligne de commande pour tester la base de connaissance (agent/Logik.py).
Lance "python main.py" et tape "aide" pour voir les commandes.
"""

import os
import re
import sys
import unicodedata

# Windows decode parfois stdin/stdout en cp1252 par defaut, ce qui corrompt
# les accents tapes au clavier. On force l'UTF-8 pour eviter ca.
sys.stdin.reconfigure(encoding="utf-8")
sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "agent"))

import Logik  # noqa: E402


AIDE = """
Commandes :
  suspects                 liste les suspects actuels
  innocents                liste les personnes innocentees
  victime                  affiche la victime
  piece                    affiche la piece du crime
  arme                     affiche l'arme du crime
  heure                    affiche l'heure du crime
  bilan                    affiche tout ce qui precede
  faits                    liste les faits de depart charges
  dis <phrase ou fait>     ajoute un fait, ex: dis MlleRose est morte
                           ou directement: dis EstMort(MlleRose)
  demande <phrase/requete> pose une question, ex: demande ColonelMoutarde est mort
                           ou directement: demande Suspect(x)
  aide                     affiche ce message
  quitter                  quitte le programme

Phrases reconnues pour dis/demande (X = personne, A = arme, P = piece, H = heure) :
  X est mort / X est morte / X est vivant / X est vivante
  X a des marques au cou / X a des marques a la tete
  X est dans la P / X se trouve dans la P / X etait dans la P a Hh
  A est dans la P
  X possede A / X a A

Questions reconnues directement au prompt (avec ou sans accents) :
  Quelle est l'arme du crime ?
  Donne moi l'heure du crime
  Ou a eu lieu le crime ?
  Qui est la victime ?
  Qui est suspect / coupable ?
  Qui est innocent ?
  Fait moi un bilan / un bilan d'enquete

Predicats FOL connus : Personne_Piece, Arme_Piece, Personne_Piece_Heure,
Possede, EstMort, EstVivant, MarqueCou, MarqueTete, Victime, PieceCrime,
ArmeCrime, HeureCrime, UneHeureApresCrime, Suspect, Innocent.
""".strip()

REPORT_COMMANDS = ("suspects", "innocents", "victime", "piece", "arme", "heure", "bilan")
ENTITIES = Logik.facts.PERSONS + Logik.facts.WEAPONS + Logik.facts.ROOMS
ARTICLE = r"(?:la|le|l'|l)"


def stripAccents(text):
    """Enleve les accents pour que "etait"/"était" ou "piece"/"pièce" soient reconnus pareil."""
    normalized = unicodedata.normalize("NFKD", text)
    return "".join(c for c in normalized if not unicodedata.combining(c))


def resolveEntity(word):
    """Retrouve le nom exact (bonne casse) d'une personne/arme/piece connue, peu importe l'accent/la casse tapee."""
    target = stripAccents(word).lower()
    for name in ENTITIES:
        if stripAccents(name).lower() == target:
            return name
    return None


def locationFact(who, where):
    # selon ce que "who" est vraiment, on genere Personne_Piece ou Arme_Piece
    subject, place = resolveEntity(who), resolveEntity(where)
    if subject in Logik.facts.PERSONS and place in Logik.facts.ROOMS:
        return f"Personne_Piece({subject}, {place})"
    if subject in Logik.facts.WEAPONS and place in Logik.facts.ROOMS:
        return f"Arme_Piece({subject}, {place})"
    return None


def phraseToFol(phrase):
    """Essaie de reconnaitre une petite phrase francaise et de la traduire en fait FOL."""
    cleaned = stripAccents(phrase.strip().rstrip(".!?")).lower()

    m = re.match(r"^(\w+) a des marques? au cou$", cleaned)
    if m and resolveEntity(m.group(1)):
        return f"MarqueCou({resolveEntity(m.group(1))})"

    m = re.match(r"^(\w+) a des marques? a la tete$", cleaned)
    if m and resolveEntity(m.group(1)):
        return f"MarqueTete({resolveEntity(m.group(1))})"

    m = re.match(r"^(\w+) est morte?$", cleaned)
    if m and resolveEntity(m.group(1)):
        return f"EstMort({resolveEntity(m.group(1))})"

    m = re.match(r"^(\w+) est vivante?$", cleaned)
    if m and resolveEntity(m.group(1)):
        return f"EstVivant({resolveEntity(m.group(1))})"

    m = re.match(r"^il est (\d+)\s*h$", cleaned)
    if m:
        return f"HeureCrime({m.group(1)})"

    m = re.match(rf"^(\w+)\s+(?:etait|est|se trouve)\s+dans\s+{ARTICLE}\s*(\w+)\s+a\s+(\d+)\s*h$", cleaned)
    if m:
        who, where, heure = resolveEntity(m.group(1)), resolveEntity(m.group(2)), m.group(3)
        if who in Logik.facts.PERSONS and where in Logik.facts.ROOMS:
            return f"Personne_Piece_Heure({who}, {where}, {heure})"

    m = re.match(rf"^(\w+)\s+(?:etait|est|se trouve)\s+dans\s+{ARTICLE}\s*(\w+)$", cleaned)
    if m:
        return locationFact(m.group(1), m.group(2))

    m = re.match(r"^(\w+)\s+(?:possede|a)\s+(?:un|une|le|la|l'|l)?\s*(\w+)$", cleaned)
    if m:
        who, what = resolveEntity(m.group(1)), resolveEntity(m.group(2))
        if who in Logik.facts.PERSONS and what in Logik.facts.WEAPONS:
            return f"Possede({who}, {what})"

    return None


def questionToCommand(text):
    """Reconnait une question libre (ex: "Quelle est l'arme du crime ?") et renvoie la commande associee."""
    cleaned = stripAccents(text.strip().rstrip(".!?")).lower()

    if "victime" in cleaned:
        return "victime"
    if "arme" in cleaned:
        return "arme"
    if "heure" in cleaned or "quand" in cleaned:
        return "heure"
    if cleaned == "ou" or cleaned.startswith("ou ") or "piece" in cleaned:
        return "piece"
    if "suspect" in cleaned or "coupable" in cleaned:
        return "suspects"
    if "innocent" in cleaned:
        return "innocents"
    if "bilan" in cleaned or "resume" in cleaned or "enquete" in cleaned:
        return "bilan"
    return None


def afficherBilan(KB):
    print("Victime :", KB.getVictim())
    print("Piece du crime :", KB.getCrimeRoom())
    print("Heure du crime :", KB.getCrimeHour())
    print("Arme du crime :", KB.getCrimeWeapon())
    print("Suspects :", KB.getSuspects())
    print("Innocents :", KB.getInnocents())


def main():
    KB = Logik.buildKB()

    print("Agent pret :", len(KB.persons), "personnes,", len(KB.weapons),
          "armes,", len(KB.rooms), "pieces.")
    print("Personnes :", ", ".join(KB.persons))
    print("Armes :", ", ".join(KB.weapons))
    print("Pieces :", ", ".join(KB.rooms))
    print("\nTape 'aide' pour la liste des commandes, 'quitter' pour sortir.\n")

    while True:
        try:
            entree = input("> ").strip()
        except EOFError:
            break

        if not entree:
            continue

        commande, _, reste = entree.partition(" ")
        commande = commande.lower()
        reste = reste.strip()

        if commande in ("quitter", "exit", "quit", "q"):
            break

        if commande in ("aide", "help", "?"):
            print(AIDE)
            continue

        if commande == "faits":
            for fait in Logik.facts.BASE_FACTS:
                print(" -", fait)
            continue

        if commande == "dis":
            if not reste:
                print("Usage: dis <phrase ou fait>, ex: dis MlleRose est morte")
                continue
            fol = phraseToFol(reste)
            if fol:
                print("Compris ->", fol)
            elif "(" not in reste:
                print("Phrase non reconnue. Tape 'aide' pour les tournures connues, ou le fait FOL direct.")
                continue
            try:
                KB.tell(fol if fol else reste)
                print("OK")
            except Exception as err:
                print("Erreur:", err)
            continue

        if commande == "demande":
            if not reste:
                print("Usage: demande <phrase ou requete>, ex: demande Suspect(x)")
                continue
            fol = phraseToFol(reste)
            if fol:
                print("Compris ->", fol)
            elif "(" not in reste:
                print("Phrase non reconnue. Tape 'aide' pour les tournures connues, ou la requete FOL directe.")
                continue
            try:
                resultats = KB.askAll(fol if fol else reste)
                if fol:
                    print("Oui" if resultats else "Non")
                else:
                    print(resultats if resultats else "Aucune reponse")
            except Exception as err:
                print("Erreur:", err)
            continue

        # pas une commande exacte : peut-etre une question posee en langage naturel
        if commande not in REPORT_COMMANDS:
            commande = questionToCommand(entree)

        if commande == "suspects":
            print(KB.getSuspects())
        elif commande == "innocents":
            print(KB.getInnocents())
        elif commande == "victime":
            print(KB.getVictim())
        elif commande == "piece":
            print(KB.getCrimeRoom())
        elif commande == "arme":
            print(KB.getCrimeWeapon())
        elif commande == "heure":
            print(KB.getCrimeHour())
        elif commande == "bilan":
            afficherBilan(KB)
        else:
            print("Commande inconnue. Tape 'aide' pour la liste des commandes.")

    print("Au revoir.")


if __name__ == "__main__":
    main()

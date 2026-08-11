"""
The bridge between the true World (ground truth) and
the live FolKB (Logik.CrimeKB). Nothing in the KB is true until Discovery
tells it.
"""

import re

from aima.logic import expr


class Discovery:
    def __init__(self, world, kb):
        self.world = world
        self.kb = kb
        self.revealed = set()   # normalized fact strings already told
        self.rooms_visited = set()
        self.persons_examined = set()
        self.persons_interrogated = set()
        self._truth_exprs = {expr(f) for f in self.world.truth_facts()}

    def _tell_once(self, fact_str):
        # tell the kb a fact only once
        normalized = str(expr(fact_str))
        if normalized not in self.revealed:
            self.kb.tell(fact_str)
            self.revealed.add(normalized)
            return True
        return False

    # Room entry: reveals who/what is physically present

    def on_enter_room(self, room):
        # called whenever a room is entered
        messages = []
        first_visit = room not in self.rooms_visited
        self.rooms_visited.add(room)

        for person, truth_room in self.world.person_room.items():
            if truth_room == room:
                messages += self._reveal_person_here(person)

        for weapon, truth_room in self.world.weapon_room.items():
            if truth_room == room:
                if self._tell_once(f"Arme_Piece({weapon}, {room})"):
                    messages.append(f"Vous trouvez {weapon} dans {room}.")

        if not messages and first_visit:
            messages.append(f"Vous entrez dans {room}. Rien de notable pour l'instant.")

        return messages

    def _reveal_person_here(self, person):
        messages = []
        if self._tell_once(f"Personne_Piece({person}, {self.world.person_room[person]})"):
            if person == self.world.victim:
                self._tell_once(f"EstMort({person})")
                self._tell_once(f"HeureCrime({self.world.crime_hour})")
                messages.append(f"Vous découvrez le corps de {person}.")
                messages.append(f"L'heure du décès est estimée à {self.world.crime_hour} heures.")
            else:
                self._tell_once(f"EstVivant({person})")
                messages.append(f"{person} se trouve ici.")
        return messages

    # Examining a body: yes/no question about evidence on the corpse

    def examine_body(self, person, ask_yes_no):
        # examine un corps et demande oui/non, le pdf dit que répondre "non" devrait briser le solveur.
        # j'ai peut-être mal compris l'énoncé mais c'est comme ça que je l'ai compris.
        if person != self.world.victim or person in self.persons_examined:
            return None
        self.persons_examined.add(person)

        question = f"Y a-t-il une marque suspecte sur le corps de {person} ?"
        if ask_yes_no(question):
            self._tell_once(f"{self.world.mark}({person})")
            return f"Vous notez : {self.world.mark} sur {person}."
        return "Aucune marque évidente."

    # Interrogating a living suspect: alibi

    def interrogate_alibi(self, person, ask_yes_no):
        # même chose qu'examiner le corps mais pour les alibis
        if person not in self.world.alibis or person in self.persons_interrogated:
            return None
        self.persons_interrogated.add(person)

        room = self.world.alibis[person]
        hour = self.world.alibi_hour
        question = f"{person}, étiez-vous dans {room} à {hour} heures ?"
        if ask_yes_no(question):
            self._tell_once(f"Personne_Piece_Heure({person}, {room}, {hour})")
            self._tell_once(f"UneHeureApresCrime({hour})")
            return f"{person} confirme être resté(e) dans {room} à {hour}h."
        return f"{person} refuse de préciser sa position à {hour}h."

    def tell_clue(self, fact_str):
        # transmission d'un fait dans la kb
        try:
            parsed = expr(fact_str)
        except Exception:
            return "Cet indice n'a pas pu être interprété."

        if parsed in self._truth_exprs:
            told = self._tell_once(fact_str)
            for person in self._mentioned_persons(fact_str):
                if self.world.is_alive(person):
                    self._tell_once(f"EstVivant({person})")

            if told:
                return f"Indice retenu : {fact_str}"
            return "Vous connaissiez déjà cet indice."
        return "Cet indice ne correspond à rien de vérifiable."

    def _mentioned_persons(self, fact_str):
        return [p for p in self.world.persons if re.search(rf"\b{re.escape(p)}\b", fact_str)]

    def tell_crime_hour_clue(self):
        return self.tell_clue(f"HeureCrime({self.world.crime_hour})")
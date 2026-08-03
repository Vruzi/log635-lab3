"""
ground truth about the murder mystery.
"""

import random
import secrets

import facts
import layout

class World:
    def is_alive(self, person):
        return person != self.victim

    def truth_facts(self):
        out = []
        for p, r in self.person_room.items():
            out.append(f"Personne_Piece({p}, {r})")
        for w, r in self.weapon_room.items():
            out.append(f"Arme_Piece({w}, {r})")
        for p, w in self.possessions.items():
            out.append(f"Possede({p}, {w})")
        out.append(f"EstMort({self.victim})")
        out.append(f"{self.mark}({self.victim})")
        for p in self.persons:
            if self.is_alive(p):
                out.append(f"EstVivant({p})")
        out.append(f"HeureCrime({self.crime_hour})")
        for p, r in self.alibis.items():
            out.append(f"Personne_Piece_Heure({p}, {r}, {self.alibi_hour})")
        return out

    @classmethod
    def random(cls, seed=None):
        """
        generate a solvable World from a seed, using the fixed entity
        set in facts.py (PERSONS/WEAPONS/ROOMS) and the possession-free
        solving mechanism described in the module docstring.
        """
        if seed is None:
            seed = secrets.randbits(32)

        rng = random.Random(seed)
        world = cls._build_random(rng)
        world.seed = seed
        world._verify_navigable()
        world._verify_solvable()
        return world

    @classmethod
    def _build_random(cls, rng):
        self = cls.__new__(cls)
        self.persons = list(facts.PERSONS)
        self.weapons = list(facts.WEAPONS)
        self.rooms = list(facts.ROOMS)

        assert len(self.rooms) >= 3, "besoin d'au moins 3 pieces pour un scenario valide"
        assert len(self.weapons) >= 2, "besoin d'au moins 2 armes pour un scenario valide"

        self.room_graph = layout.generate_room_graph(rng, self.rooms)

        self.victim = rng.choice(self.persons)
        living = [p for p in self.persons if p != self.victim]
        self.killer = rng.choice(living)
        innocents = [p for p in living if p != self.killer]

        self.crime_room = rng.choice(self.rooms)
        self.crime_hour = rng.randint(1, 23)          # minimum 1h (pas de 0h dans personne_morte_heure.fcfg) et max 23 pour laisser une heure de délais
        self.alibi_hour = self.crime_hour + 1

        # Seul le meurtre a la corde est deductible via une marque, vu la
        # grammaire disponible (personne_marque.fcfg ne produit que
        # MarqueCou). Voir la docstring de random() et WEAPON_MARKS.
        self.weapon = "Corde" # retirer le hard code si plus de grammaire ajouté
        # self.weapon = rng.choice([w for w in self.weapons if w in facts.WEAPON_MARKS])  # utiliser cette ligne quand les autres logiques seront implémentées
        self.mark = facts.WEAPON_MARKS[self.weapon]

        other_rooms = [r for r in self.rooms if r != self.crime_room]
        killer_room = rng.choice(other_rooms)
        safe_rooms = [r for r in other_rooms if r != killer_room]

        remaining_weapons = [w for w in self.weapons if w != self.weapon]
        rng.shuffle(remaining_weapons)

        weapon_bearing_rooms = safe_rooms[: len(remaining_weapons)]

        self.weapon_room = {self.weapon: killer_room}
        for room, weapon in zip(weapon_bearing_rooms, remaining_weapons):
            self.weapon_room[weapon] = room

        self.alibis = {self.killer: killer_room}
        for person in innocents:
            self.alibis[person] = rng.choice(weapon_bearing_rooms)

        self.person_room = {self.victim: self.crime_room}
        for person in living:
            self.person_room[person] = rng.choice(self.rooms)

        self.possessions = {}
        return self

    def _verify_navigable(self):
        # valide que toutes les pièces sont connecté
        if not layout.is_connected(self.room_graph, self.rooms):
            raise ValueError(f"Plan du manoir non-connexe pour ce seed : {self.room_graph}")
        if not layout.has_reciprocal_edges(self.room_graph):
            raise ValueError(f"Sorties non-reciproques dans le plan genere : {self.room_graph}")

    def _verify_solvable(self):
        # valide que le meutre peut être resolved
        import Logik            # local import: avoids a circular import
        import discovery as discovery_module

        kb = Logik.CrimeKB(self.persons, self.weapons, self.rooms)
        disc = discovery_module.Discovery(self, kb)

        for room in self.rooms:
            disc.on_enter_room(room)
        disc.examine_body(self.victim, ask_yes_no=lambda q: True)
        for person in self.alibis:
            disc.interrogate_alibi(person, ask_yes_no=lambda q: True)

        suspects = {str(s) for s in kb.getSuspects()}
        innocents = {str(s) for s in kb.getInnocents()}

        if suspects != {self.killer}:
            raise ValueError(
                f"Scenario genere non-resoluble : Suspects={suspects}, "
                f"attendu={{'{self.killer}'}}"
            )
        if self.killer in innocents:
            raise ValueError(
                f"Le coupable ({self.killer}) a ete disculpe par erreur : "
                f"Innocents={innocents}"
            )
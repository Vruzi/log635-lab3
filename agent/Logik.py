import os
import sys

AIMA_ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "3-3_reasoning_system"))
if AIMA_ROOT not in sys.path:
    sys.path.insert(0, AIMA_ROOT)

from aima.logic import FolKB, fol_bc_ask, expr, x, variables

import facts
import rules
from world import World
from discovery import Discovery


class CrimeKB:
    """Base de connaissance du monde / facts.py + rules.py + les requetes."""

    def __init__(self, persons, weapons, rooms):
        self.persons = persons
        self.weapons = weapons
        self.rooms = rooms
        self.KB = FolKB()
        self._declareEntities()
        for rule in rules.RULES:
            self.tell(rule)

    def _declareEntities(self):
        for person in self.persons:
            self.tell(f"Personne({person})")
        for weapon in self.weapons:
            self.tell(f"Arme({weapon})")
        for room in self.rooms:
            self.tell(f"Piece({room})")

        for r1 in self.rooms:
            for r2 in self.rooms:
                if r1 != r2:
                    self.tell(f"PieceDifferente({r1},{r2})")
        for w1 in self.weapons:
            for w2 in self.weapons:
                if w1 != w2:
                    self.tell(f"ArmeDifferente({w1},{w2})")

    def tell(self, sentence):
        self.KB.tell(expr(sentence) if isinstance(sentence, str) else sentence)

    def ask(self, query):
        return self.KB.ask(expr(query) if isinstance(query, str) else query)

    def askAll(self, query):
        q = expr(query) if isinstance(query, str) else query
        qVars = list(variables(q))
        results = []
        for sub in fol_bc_ask(self.KB, q):
            value = sub.get(qVars[0]) if len(qVars) == 1 else sub
            if value is not None and value not in results:
                results.append(value)
        return results

    def getVictim(self):
        result = self.ask("Victime(x)")
        return result[x] if result is not False else None

    def getCrimeRoom(self):
        result = self.ask("PieceCrime(x)")
        return result[x] if result is not False else None

    def getCrimeWeapon(self):
        result = self.ask("ArmeCrime(x)")
        return result[x] if result is not False else None

    def getCrimeHour(self):
        result = self.ask("HeureCrime(x)")
        return result[x] if result is not False else None

    def getSuspects(self):
        return self.askAll("Suspect(x)")

    def getInnocents(self):
        return self.askAll("Innocent(x)")


class Enqueteur:
    """Position du joueur dans le manoir ; se deplace via un room_graph
    (a/s/d/w) fourni par le World courant dynamique."""

    def __init__(self, room_graph, start_room=None):
        self.room_graph = room_graph
        self.current_room = start_room or next(iter(room_graph))

    def move(self, direction):
        next_room = self.room_graph.get(self.current_room, {}).get(direction)
        if next_room:
            self.current_room = next_room
        return next_room


def buildKB(seed=None):
    """Construit la KB (entites + regles seulement -- AUCUN fait
    d'intrigue) ainsi que le monde cache (World) et le pont (Discovery)
    qui les relie. Les faits de scénario doivent être découvert
    en jouant, via discovery.on_enter_room / examine_body /
    interrogate_alibi / tell_clue.

    seed=None (par defaut) : génère une nouvelle enquête aleatoire à
    chaque call. seed=<int> : regénère exactement la même enquete pour
    cette valeur -> pratique pour rejouer/debug.
    """
    KB = CrimeKB(facts.PERSONS, facts.WEAPONS, facts.ROOMS)
    world = World.random(seed)
    discovery = Discovery(world, KB)
    return KB, world, discovery


DEMO_SEED = 12345  # arbitraire, juste pour un affichage reproductible ci-dessous

if __name__ == "__main__":
    # Demo/documentation only 
    print(f"=== Enquete de demon (seed={DEMO_SEED}) ===")
    KB, world, discovery = buildKB(DEMO_SEED)

    print("Verite terrain (debug -- normalement cache du joueur) :")
    for fact in world.truth_facts():
        print(" -", fact)

    print("\n-- Simulation d'une exploration complete pour valider la deduction --")
    for room in world.rooms:
        for msg in discovery.on_enter_room(room):
            print(" ", msg)

    print(discovery.examine_body(world.victim, ask_yes_no=lambda q: True))
    for suspect in world.alibis:
        print(discovery.interrogate_alibi(suspect, ask_yes_no=lambda q: True))

    print("\nVictime :", KB.getVictim())
    print("Piece du crime :", KB.getCrimeRoom())
    print("Heure du crime :", KB.getCrimeHour())
    print("Arme du crime :", KB.getCrimeWeapon())
    print("Suspects :", KB.getSuspects())
    print("Innocents :", KB.getInnocents())
class KB:
    def __init__(self):
        self.facts = []
        self.rules = []

    def add_fact(self, fact):
        self.facts.append(fact)

    def add_rule(self, rule):
        self.rules.append(rule)

class Inference:
    def __init__(self, kb):
        self.kb = kb

    def forward_chain(self):
        inferred_facts = set(self.kb.facts)
        new_inferred = True

        while new_inferred:
            new_inferred = False
            for rule in self.kb.rules:
                if all(fact in inferred_facts for fact in rule['conditions']):
                    if rule['conclusion'] not in inferred_facts:
                        inferred_facts.add(rule['conclusion'])
                        new_inferred = True

        return inferred_facts

class Manoir:
    def __init__(self):
        self.rooms = {
            'Salon': {'est': 'Salle à manger', 'nord': 'Hall'},
            'Salle à manger': {'ouest': 'Salon', 'nord': 'Cuisine'},
            'Cuisine': {'sud': 'Salle à manger'},
            'Hall': {'sud': 'Salon', 'est': 'Bureau', 'ouest': 'Bibliothèque'},
            'Bureau': {'ouest': 'Hall'},
            'Bibliothèque': {'est': 'Hall'}
        }

    def get_next_room(self, current_room, direction):
        if current_room in self.rooms and direction in self.rooms[current_room]:
            return self.rooms[current_room][direction]
        return None

class Enqueteur:
    def __init__(self, start_room='Hall'):
        self.current_room = start_room

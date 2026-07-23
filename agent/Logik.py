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


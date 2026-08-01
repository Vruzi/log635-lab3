class KB:
    """Base de connaissance simple avec faits et règles d'inférence."""

    def __init__(self):
        self.facts = set()
        self.rules = []

    def add_fact(self, fact):
        """Ajoute un fait si ce n'est pas déjà présent."""
        self.facts.add(fact)

    def add_rule(self, conditions, conclusion, name=None):
        """Ajoute une règle d'inférence.

        conditions: liste de faits requis
        conclusion: fait déduit lorsque toutes les conditions sont vraies
        name: étiquette optionnelle pour la règle
        """
        rule = {
            'name': name,
            'conditions': tuple(conditions),
            'conclusion': conclusion,
        }
        self.rules.append(rule)

    def query(self, fact):
        """Vérifie si un fait est déjà connu."""
        return fact in self.facts

    def get_facts(self):
        return set(self.facts)

    def __repr__(self):
        return f"KB(facts={len(self.facts)}, rules={len(self.rules)})"


class InferenceEngine:
    """Moteur d'inférence par chaînage avant (forward chaining)."""

    def __init__(self, kb: KB):
        self.kb = kb

    def forward_chain(self, max_iterations=100):
        """Déduit de nouveaux faits jusqu'à stabilisation."""
        inferred_facts = set(self.kb.get_facts())
        iteration = 0

        while iteration < max_iterations:
            iteration += 1
            new_facts = set()

            for rule in self.kb.rules:
                if all(condition in inferred_facts for condition in rule['conditions']):
                    conclusion = rule['conclusion']
                    if conclusion not in inferred_facts:
                        new_facts.add(conclusion)
                        print(f"Règle appliquée: {rule.get('name') or 'unnamed'} -> {conclusion}")

            if not new_facts:
                break

            inferred_facts.update(new_facts)

        return inferred_facts


import facts
import rules


def build_kb_from_files():
    kb = KB()

    for fact in facts.FACTS:
        kb.add_fact(fact)

    for rule in rules.RULES:
        kb.add_rule(
            conditions=rule['conditions'],
            conclusion=rule['conclusion'],
            name=rule.get('name'),
        )

    return kb


if __name__ == "__main__":
    kb = build_kb_from_files()
    engine = InferenceEngine(kb)

    print("Faits initiaux:")
    for fact in sorted(kb.get_facts()):
        print(" -", fact)

    inferred = engine.forward_chain()

    print("\nFaits après inférence:")
    for fact in sorted(inferred):
        print(" -", fact)

    print("\nFait suspect_possible MlleRose ?", ("suspect_possible", "MlleRose") in inferred)


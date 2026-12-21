from __future__ import annotations

class MarkovChain:
    """
    Simple trigram Markov chain trained on seed words.
    Generates phonetically plausible password candidates.
    """
    def __init__(self, order: int = 2):
        self.order = order
        self.model: dict[str, list[str]] = {}

    def train(self, words: list[str]) -> None:
        for word in words:
            w = word.lower()
            for i in range(len(w) - self.order):
                key = w[i:i + self.order]
                nxt = w[i + self.order]
                self.model.setdefault(key, []).append(nxt)

    def generate(self, length: int, starts: list[str]) -> set[str]:
        results: set[str] = set()
        for start in starts[:20]:
            word = start[:self.order].lower()
            if word not in self.model and len(word) < self.order:
                continue
            attempts = 0
            while len(word) < length and attempts < length * 3:
                key = word[-self.order:]
                if key not in self.model:
                    break
                import random
                nxt = random.choice(self.model[key])
                word += nxt
                attempts += 1
            if len(word) >= 4:
                results.add(word)
                results.add(word.capitalize())
        return results

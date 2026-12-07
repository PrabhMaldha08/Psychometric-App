
import json
import random
from collections import Counter
from functools import lru_cache

import config
from engine import generators


@lru_cache(maxsize=1)
def load_bank():
    with open(config.QUESTION_BANK, encoding="utf-8") as f:
        return json.load(f)


def _shuffle_options(q, rng):
    """Shuffle A-D and remap the answer / option scores so they stay correct."""
    if q.get("generated"):
        return q  # already shuffled when generated
    letters = list(q["options"].keys())
    texts = [q["options"][k] for k in letters]
    keep_order = q["type"] == "reasoning" and (
        "part with the error" in q["question"] or "Statement" in q["question"]
    )
    order = list(range(len(letters))) if keep_order else rng.sample(range(len(letters)), len(letters))
    new_q = dict(q)
    new_q["options"] = {letters[i]: texts[j] for i, j in enumerate(order)}
    if q["type"] == "reasoning":
        new_q["answer"] = letters[order.index(letters.index(q["answer"]))]
    else:
        new_q["scores"] = {letters[i]: q["scores"][letters[j]] for i, j in enumerate(order)}
    return new_q


def _pick(pool, n, rng, exposure, recent):
    """Pick n items, avoiding the most recently used ones and favouring the least-used.

    recent is a list of sets of question ids, most recent paper first. We exclude questions
    from as many recent papers as possible while still leaving at least n to choose from.
    """
    pool = list(pool)
    for k in range(len(recent), 0, -1):
        blocked = set().union(*recent[:k])
        fresh = [q for q in pool if q["id"] not in blocked]
        if len(fresh) >= n:
            pool = fresh
            break
    chosen = []
    for _ in range(min(n, len(pool))):
        weights = [1.0 / (1 + exposure.get(q["id"], 0)) ** 2 for q in pool]
        q = rng.choices(pool, weights=weights, k=1)[0]
        chosen.append(q)
        pool.remove(q)
    return chosen


def build_paper(group, seed=None, exposure=None, recent=None):
    """Return {'round1': [...], 'round2': [...]} for one candidate.

    exposure: Counter of how often each bank question has been used (from storage).
    recent:   list of sets of bank question ids, one per recent paper, most recent first.
    """
    rng = random.Random(seed)
    exposure = exposure or Counter()
    recent = list(recent or [])
    bank = [q for q in load_bank() if q["group"] == group]

    round1, used_text = [], set()
    for category, mix in config.ROUND1_BLUEPRINT.items():
        for level, n in mix.items():
            n_gen = sum(rng.random() < config.GENERATED_SHARE for _ in range(n))
            pool = [q for q in bank if q["type"] == "reasoning" and q["category"] == category and q["difficulty"] == level]
            picks = _pick(pool, n - n_gen, rng, exposure, recent)
            for _ in range(n - len(picks)):
                g = generators.generate(rng, group, category, level, avoid_text=used_text)
                used_text.add(g["question"])
                picks.append(g)
            round1 += picks
    rng.shuffle(round1)
    round1 = [_shuffle_options(q, rng) for q in round1]

    situations = _pick([q for q in bank if q["type"] == "situation"], config.ROUND2_SITUATIONS, rng, exposure, recent)
    situations = [_shuffle_options(q, rng) for q in situations]
    personality = []
    for trait in config.TRAITS:
        pool = [q for q in bank if q["type"] == "personality" and q["category"] == trait]
        personality += _pick(pool, config.ROUND2_PERSONALITY_PER_TRAIT, rng, exposure, recent)
    round2 = situations + personality
    rng.shuffle(round2)
    return {"round1": round1, "round2": round2}

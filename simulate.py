
import argparse
import math
import random

import config
from engine import paper as paper_mod, scoring, storage


def sigmoid(x):
    return 1 / (1 + math.exp(-x))


def simulate_one(group, rng):
    paper = paper_mod.build_paper(group, seed=rng.random())
    ability, judgement = rng.gauss(0, 1), rng.gauss(0, 1)
    traits = {t: rng.gauss(0, 1) for t in config.TRAITS}
    careless = rng.random() < 0.05
    answers = {}
    for q in paper["round1"]:
        letters = list(q["options"])
        diff = {"Easy": -1.0, "Medium": 0.0, "Hard": 1.0}[q["difficulty"]]
        p = 0.25 if careless else 0.25 + 0.75 * sigmoid(1.3 * ability - diff)
        choice = q["answer"] if rng.random() < p else rng.choice([l for l in letters if l != q["answer"]])
        secs = rng.uniform(1, 4) if careless else max(4.0, rng.gauss(45, 15))
        answers[q["id"]] = {"choice": choice, "seconds": round(secs, 1)}
    for q in paper["round2"]:
        if q["type"] == "situation":
            ranked = sorted(q["scores"], key=lambda k: -q["scores"][k])
            p_best = 0.25 if careless else sigmoid(1.5 * judgement + 1.0)
            choice = ranked[0] if rng.random() < p_best else rng.choice(ranked[1:])
            secs = rng.uniform(1, 3) if careless else max(3.0, rng.gauss(18, 6))
        else:
            if careless:
                val = 4
            else:
                z = traits[q["category"]] * (-1 if q["reverse"] else 1)
                val = min(5, max(1, round(3 + 1.1 * z + rng.gauss(0, 0.6))))
            choice = val
            secs = rng.uniform(0.5, 1.2) if careless else max(1.5, rng.gauss(6, 2))
        answers[q["id"]] = {"choice": choice, "seconds": round(secs, 1)}
    return paper, answers


def main(n, seed=7):
    rng = random.Random(seed)
    roles = list(config.ROLE_PROFILES)
    for i in range(n):
        group = rng.choice(list(config.GROUPS))
        paper, answers = simulate_one(group, rng)
        scores = scoring.score_attempt(paper, answers)
        role = rng.choice(roles) if group == "hiring" else ""
        storage.save_attempt(f"Simulated {i + 1}", group, role, scores, answers, simulated=True, paper=paper)
    print(f"Added {n} simulated attempts.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=300)
    main(ap.parse_args().n)

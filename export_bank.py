
import random

import pandas as pd

import config
from engine import generators
from engine.paper import load_bank


def rows_for(items):
    out = []
    for q in items:
        opts = q.get("options", {})
        out.append({
            "ID": q["id"], "Type": q["type"].capitalize(), "Category / Trait": q["category"],
            "Level": q.get("difficulty", ""), "Question": q["question"],
            **{f"Option {k}": opts.get(k, "") for k in "ABCD"},
            "Answer": q.get("answer", ""),
            "Option points": ", ".join(f"{k}={v}" for k, v in q.get("scores", {}).items()),
            "Reverse scored": ("Yes" if q.get("reverse") else "No") if q["type"] == "personality" else "",
        })
    return out


def main(path="question_bank.xlsx", samples_per_cell=5):
    bank = load_bank()
    rng = random.Random(1)
    with pd.ExcelWriter(path) as xw:
        for g, label in config.GROUPS.items():
            pd.DataFrame(rows_for([q for q in bank if q["group"] == g])).to_excel(xw, sheet_name=label, index=False)
        gen = [generators.generate(rng, g, cat, lvl)
               for g in config.GROUPS for cat in generators.GENERATORS for lvl in ("Medium", "Hard")
               for _ in range(samples_per_cell)]
        df = pd.DataFrame(rows_for(gen))
        df.insert(1, "Group", [q["group"] for q in gen])
        df.to_excel(xw, sheet_name="Generated samples", index=False)
    print(f"Wrote {path}")


if __name__ == "__main__":
    main()

"""SQLite storage for completed attempts (standard library only)."""
import json
import sqlite3
from datetime import datetime

import pandas as pd

import config

TRAIT_COLS = {t: "trait_" + t.lower().replace(" ", "_") for t in config.TRAITS}

SCHEMA = f"""
CREATE TABLE IF NOT EXISTS attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT, name TEXT, grp TEXT, role TEXT, simulated INTEGER DEFAULT 0,
    reasoning_pct REAL, logical_pct REAL, numerical_pct REAL, verbal_pct REAL, situation_pct REAL,
    {", ".join(c + " REAL" for c in TRAIT_COLS.values())},
    features TEXT, flags TEXT, result TEXT, answers TEXT, reflection TEXT, paper TEXT
)"""


def connect():
    config.DATA_DIR.mkdir(exist_ok=True)
    con = sqlite3.connect(config.DB_PATH)
    con.execute(SCHEMA)
    cols = {r[1] for r in con.execute("PRAGMA table_info(attempts)")}
    if "paper" not in cols:  # upgrade databases made by the earlier version
        con.execute("ALTER TABLE attempts ADD COLUMN paper TEXT")
    return con


def save_attempt(name, group, role, scores, answers, reflection="", report=None, simulated=False, paper=None):
    sec = scores["reasoning"]["sections"]
    row = {
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "name": name, "grp": group, "role": role or "", "simulated": int(simulated),
        "reasoning_pct": scores["reasoning"]["pct"],
        "logical_pct": sec.get("Logical", {}).get("pct"),
        "numerical_pct": sec.get("Numerical", {}).get("pct"),
        "verbal_pct": sec.get("Verbal", {}).get("pct"),
        "situation_pct": scores["situation"]["pct"],
        **{col: scores["personality"][t]["mean"] for t, col in TRAIT_COLS.items()},
        "features": json.dumps(scores["quality"]["features"]),
        "flags": json.dumps(scores["quality"]["flags"]),
        "result": json.dumps(report or {}, default=str),
        "answers": json.dumps(answers),
        "reflection": reflection,
        "paper": json.dumps(paper or {}, ensure_ascii=False),
    }
    with connect() as con:
        cols = ", ".join(row)
        con.execute(f"INSERT INTO attempts ({cols}) VALUES ({', '.join('?' * len(row))})", list(row.values()))


def load_attempts(include_simulated=False, group=None):
    with connect() as con:
        df = pd.read_sql_query("SELECT * FROM attempts", con)
    if not include_simulated:
        df = df[df["simulated"] == 0]
    if group:
        df = df[df["grp"] == group]
    return df.reset_index(drop=True)


def delete_simulated():
    with connect() as con:
        con.execute("DELETE FROM attempts WHERE simulated = 1")


def question_usage(group, recent_n):
    """Return (Counter of how often each bank question was used, list of id-sets for the last recent_n papers)."""
    from collections import Counter
    with connect() as con:
        rows = con.execute("SELECT paper FROM attempts WHERE grp = ? AND paper IS NOT NULL ORDER BY id DESC", (group,)).fetchall()
    usage, recent = Counter(), []
    for i, (paper_json,) in enumerate(rows):
        try:
            paper = json.loads(paper_json)
        except (TypeError, ValueError):
            continue
        ids = [q["id"] for r in ("round1", "round2") for q in paper.get(r, []) if not q.get("generated")]
        usage.update(ids)
        if i < recent_n:
            recent.append(set(ids))
    return usage, recent

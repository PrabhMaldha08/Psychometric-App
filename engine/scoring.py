from collections import Counter, defaultdict
import math
import statistics

import config


def score_reasoning(questions, answers):
    sections = defaultdict(lambda: {"correct": 0, "total": 0, "weighted": 0.0, "max": 0.0})
    for q in questions:
        w = config.DIFFICULTY_WEIGHT[q["difficulty"]]
        s = sections[q["category"]]
        s["total"] += 1
        s["max"] += w
        if answers.get(q["id"], {}).get("choice") == q["answer"]:
            s["correct"] += 1
            s["weighted"] += w
    for s in sections.values():
        s["pct"] = round(100 * s["weighted"] / s["max"], 1) if s["max"] else 0.0
    weighted = sum(s["weighted"] for s in sections.values())
    max_w = sum(s["max"] for s in sections.values())
    return {
        "correct": sum(s["correct"] for s in sections.values()),
        "total": len(questions),
        "weighted": weighted,
        "max_weighted": max_w,
        "pct": round(100 * weighted / max_w, 1) if max_w else 0.0,
        "sections": dict(sections),
    }


def score_situation(questions, answers):
    points = 0
    by_competency = {}
    target_pts = defaultdict(float)
    target_max = defaultdict(float)

    for q in questions:
        choice = answers.get(q["id"], {}).get("choice")
        pts = q["scores"].get(choice, 0)
        points += pts
        by_competency[q["category"]] = pts
        for target in q.get("targets", []):
            target_pts[target] += pts
            target_max[target] += 3.0

    max_points = 3 * len(questions)
    affinity = {
        target: round(target_pts[target] / target_max[target], 3)
        for target in target_max
        if target_max[target] > 0
    }
    return {
        "points": points,
        "max": max_points,
        "pct": round(100 * points / max_points, 1) if max_points else 0.0,
        "competencies": by_competency,
        "affinity": affinity,
    }


def trait_level(mean):
    low, high = config.TRAIT_LEVEL_CUTS
    return "Low" if mean < low else ("High" if mean > high else "Average")


def score_personality(questions, answers):
    raw = defaultdict(list)
    for q in questions:
        val = answers.get(q["id"], {}).get("choice")
        if val is None:
            continue
        val = int(val)
        raw[q["category"]].append(6 - val if q["reverse"] else val)
    out = {}
    for trait in config.TRAITS:
        vals = raw.get(trait, [])
        mean = round(sum(vals) / len(vals), 2) if vals else 3.0
        out[trait] = {"mean": mean, "level": trait_level(mean), "items": len(vals)}
    return out


def _entropy(values):
    counts = Counter(values)
    n = sum(counts.values())
    return -sum((c / n) * math.log2(c / n) for c in counts.values()) if n else 0.0


def quality_features(paper, answers):
    """Numbers describing how the test was taken. Used by the rules below and by the ML anomaly model."""
    all_q = paper["round1"] + paper["round2"]
    times = [answers.get(q["id"], {}).get("seconds", 0.0) for q in all_q]
    r1_letters = [answers.get(q["id"], {}).get("choice") for q in paper["round1"]]
    likert = [int(answers[q["id"]]["choice"]) for q in paper["round2"]
              if q["type"] == "personality" and q["id"] in answers]
    fast = sum(1 for q in all_q
               if answers.get(q["id"], {}).get("seconds", 0.0) < config.FAST_SECONDS[q["type"]])
    return {
        "total_seconds": round(sum(times), 1),
        "median_seconds": round(statistics.median(times), 2) if times else 0.0,
        "sd_seconds": round(statistics.pstdev(times), 2) if len(times) > 1 else 0.0,
        "fast_share": round(fast / len(all_q), 3) if all_q else 0.0,
        "r1_letter_entropy": round(_entropy([x for x in r1_letters if x]), 3),
        "r1_top_letter_share": round(Counter(r1_letters).most_common(1)[0][1] / len(r1_letters), 3) if r1_letters else 0.0,
        "likert_sd": round(statistics.pstdev(likert), 3) if len(likert) > 1 else 0.0,
        "likert_extreme_share": round(sum(1 for v in likert if v in (1, 5)) / len(likert), 3) if likert else 0.0,
    }


def quality_flags(features, situation, personality):
    flags = []
    if features["fast_share"] > config.FAST_SHARE_FLAG:
        flags.append("Many answers were given very quickly, so some may be guesses.")
    if features["r1_top_letter_share"] >= config.SAME_LETTER_SHARE_FLAG:
        flags.append("Most reasoning answers used the same option letter.")
    if features["likert_sd"] == 0 and features["likert_extreme_share"] in (0.0, 1.0):
        flags.append("All personality statements got the same answer.")
    ideal_traits = all(p["level"] == "High" for p in personality.values())
    if ideal_traits and situation["pct"] == 100:
        flags.append("Every answer matched the 'ideal' response, which can mean the candidate answered to impress.")
    return flags


def score_attempt(paper, answers):
    r1 = paper["round1"]
    sit = [q for q in paper["round2"] if q["type"] == "situation"]
    per = [q for q in paper["round2"] if q["type"] == "personality"]
    reasoning = score_reasoning(r1, answers)
    situation = score_situation(sit, answers)
    personality = score_personality(per, answers)
    features = quality_features(paper, answers)
    return {
        "reasoning": reasoning,
        "situation": situation,
        "personality": personality,
        "quality": {"features": features, "flags": quality_flags(features, situation, personality)},
    }

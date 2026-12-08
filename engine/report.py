from datetime import date
import html

import config
from engine import ml, nlp, roles as roles_mod
from engine import text_library as T
from engine.norms import Norms

LEVEL_ORDER = {"Low": 0, "Average": 1, "High": 2}
BAND_ORDER = {b: i for i, b in enumerate(config.BANDS)}
SECTIONS = ["Logical", "Numerical", "Verbal"]


def _join(items):
    items = list(items)
    if not items:
        return ""
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def fit_level(pct):
    return next(label for cut, label in config.FIT_LEVELS if pct >= cut)


def fit_profile(spec, ratings, personality, affinity_score=None):
    """Score a role or stream. Fully met = 1, one step short = 0.5, otherwise 0.
    If affinity_score (0.0 to 1.0) is available from tagged situation scenarios, blend it in.
    """
    checks = []

    def add(label, key, have_rank, need_rank, have_label, probe_key):
        gap = need_rank - have_rank
        score = 1.0 if gap <= 0 else (0.5 if gap == 1 else 0.0)
        checks.append({"requirement": label, "candidate": have_label,
                       "status": "Met" if score == 1 else ("Nearly met" if score == 0.5 else "Not met"),
                       "score": score, "probe": config.PROBES[probe_key] if score < 1 else None})

    for trait, need in spec.get("traits", {}).items():
        have = personality[trait]["level"]
        add(f"{trait}: {need} or above", trait, LEVEL_ORDER[have], LEVEL_ORDER[need], have, trait)
    for sec, need in spec.get("reasoning", {}).items():
        have = ratings[sec]["band"]
        add(f"{sec} reasoning: {need} or above", sec, BAND_ORDER[have], BAND_ORDER[need], have, sec)
    if spec.get("situation"):
        need, have = spec["situation"], ratings["Situation"]["band"]
        add(f"Situation judgement: {need} or above", "Situation", BAND_ORDER[have], BAND_ORDER[need], have, "Situation")

    base_ratio = sum(c["score"] for c in checks) / len(checks)
    if affinity_score is not None:
        w = getattr(roles_mod, "SITUATION_AFFINITY_WEIGHT", 0.25)
        blended = (1.0 - w) * base_ratio + w * affinity_score
        aff_label = "High" if affinity_score >= 0.75 else ("Average" if affinity_score >= 0.45 else "Low")
        checks.append({
            "requirement": "Scenario alignment (situations)",
            "candidate": f"{aff_label} ({round(affinity_score * 100)}%)",
            "status": "Met" if affinity_score >= 0.75 else ("Nearly met" if affinity_score >= 0.45 else "Not met"),
            "score": round(affinity_score, 2),
            "probe": None,
        })
        pct = round(100 * blended)
    else:
        pct = round(100 * base_ratio)

    return {"pct": pct, "level": fit_level(pct), "checks": checks,
            "met": sum(c["score"] == 1 for c in checks), "total": len(checks)}


def rank_profiles(profiles, ratings, personality, affinity_map=None, top=3):
    affinity_map = affinity_map or {}
    ranked = []
    for name, spec in profiles.items():
        aff = affinity_map.get(name)
        f = fit_profile(spec, ratings, personality, affinity_score=aff)
        ranked.append({"name": name, "about": spec.get("about", ""), **f})
    ranked.sort(key=lambda x: (-x["pct"], -x["total"]))
    return ranked[:top]


def overall_index(group, reasoning_pct, situation_pct, fit_pct):
    w = config.OVERALL_WEIGHTS[group]
    idx = w["reasoning"] * reasoning_pct + w["situation"] * situation_pct + w["fit"] * (fit_pct or 0)
    idx = round(idx / (w["reasoning"] + w["situation"] + (w["fit"] if fit_pct is not None else 0)))
    grade, label = next((g, l) for cut, g, l in config.GRADES if idx >= cut)
    return {"index": idx, "grade": grade, "label": label,
            "parts": {"Reasoning": reasoning_pct, "Situation judgement": situation_pct,
                      **({"Role fit": fit_pct} if fit_pct is not None and w["fit"] else {})},
            "weights": w}


def recommendation(overall, fit, flags):
    if flags:
        key = "review"
    else:
        r_idx, r_fit = config.RECOMMEND["recommend"]
        c_idx, c_fit = config.RECOMMEND["consider"]
        if overall["index"] >= r_idx and fit["pct"] >= r_fit:
            key = "recommend"
        elif overall["index"] >= c_idx and fit["pct"] >= c_fit:
            key = "consider"
        else:
            key = "not"
    title, why = T.RECOMMENDATION[key]
    return {"key": key, "title": title, "why": why}


def build_report(name, group, role, scores, reflection=""):
    norms = Norms(group)
    r = scores["reasoning"]
    ratings = {"Overall": norms.rate("reasoning_pct", r["pct"])}
    ratings["Overall"].update(correct=r["correct"], total=r["total"])
    for sec in SECTIONS:
        ratings[sec] = norms.rate(sec.lower() + "_pct", r["sections"][sec]["pct"])
        ratings[sec].update(correct=r["sections"][sec]["correct"], total=r["sections"][sec]["total"])
    sit = scores["situation"]
    ratings["Situation"] = norms.rate("situation_pct", sit["pct"])
    ratings["Situation"].update(points=sit["points"], max=sit["max"])
    personality = scores["personality"]
    affinity_map = sit.get("affinity", {})

    reasoning_text = {k: T.REASONING[k][T.band_group(ratings[k]["band"])].format(name=name) for k in ["Overall"] + SECTIONS}
    situation_text = T.SITUATION[T.band_group(ratings["Situation"]["band"])]
    trait_text = {t: T.TRAITS[t][personality[t]["level"]][group] for t in config.TRAITS}
    competencies = [{"skill": c, "result": T.COMPETENCY_RESULT[p], "points": p} for c, p in sit["competencies"].items()]

    # strengths / development areas
    items = [(sec, BAND_ORDER[ratings[sec]["band"]]) for sec in SECTIONS + ["Situation"]]
    items += [(t, {"High": 4, "Average": 2, "Low": 0}[personality[t]["level"]]) for t in config.TRAITS]
    strength_keys = [k for k, v in sorted(items, key=lambda x: -x[1]) if v >= 3][:3]
    develop_keys = [k for k, v in sorted(items, key=lambda x: x[1]) if v <= 1][:3]
    tips = [T.REASONING_TIPS[group][k] for k in develop_keys if k in T.REASONING_TIPS[group]]

    # ML
    style = ml.work_style(scores)
    quality_ml = ml.quality_check(scores)
    flags = list(scores["quality"]["flags"])
    if quality_ml and quality_ml["unusual"]:
        flags.append("The response-quality model rates this attempt as unusual compared with others.")

    # roles / streams
    applied_fit, matches, streams, rec, probes = None, None, None, None, []
    if group == "hiring" and role in config.ROLE_PROFILES:
        applied_fit = {"role": role, "about": config.ROLE_PROFILES[role].get("about", ""),
                       **fit_profile(config.ROLE_PROFILES[role], ratings, personality,
                                      affinity_score=affinity_map.get(role))}
        probes = [c["probe"] for c in applied_fit["checks"] if c["probe"]]
        probes = list(dict.fromkeys(probes))[:4]
    if group in ("hiring", "college"):
        matches = rank_profiles(config.ROLE_PROFILES, ratings, personality, affinity_map=affinity_map, top=3)
    if group == "school":
        streams = rank_profiles(config.STREAMS, ratings, personality, affinity_map=affinity_map, top=2)

    fit_for_index = applied_fit["pct"] if applied_fit else (matches[0]["pct"] if matches else None)
    overall = overall_index(group, r["pct"], sit["pct"], fit_for_index)
    if applied_fit:
        rec = recommendation(overall, applied_fit, flags)

    # summary paragraph
    best_sec = max(SECTIONS, key=lambda s: r["sections"][s]["pct"])
    parts = [f"{name} achieved an overall index of {overall['index']}/100 (grade {overall['grade']}, {overall['label'].lower()}).",
             f"Reasoning is {ratings['Overall']['band'].lower()} ({r['correct']}/{r['total']} correct), strongest in {best_sec.lower()} reasoning.",
             f"In everyday situations, {name} {T.SITUATION_SUMMARY[T.band_group(ratings['Situation']['band'])]}."]
    if style:
        parts.append(f"Closest work-style profile: {style['name']}.")
    if applied_fit:
        parts.append(f"{applied_fit['level']} for {role} ({applied_fit['pct']}%). Recommendation: {rec['title'].lower()}.")
    elif matches:
        parts.append(f"Best-matching roles: {_join([m['name'] for m in matches])}.")
    elif streams:
        parts.append(f"Streams to explore: {_join([s['name'] for s in streams])}.")

    return {
        "name": name, "group": group, "group_label": config.GROUPS[group], "role": role,
        "date": date.today().isoformat(),
        "audience_line": T.AUDIENCE_LINE[group].format(name=name),
        "summary": " ".join(parts),
        "overall": overall,
        "recommendation": rec,
        "ratings": ratings,
        "reasoning_text": reasoning_text,
        "situation_text": situation_text,
        "competencies": competencies,
        "personality": personality,
        "trait_text": trait_text,
        "strengths": [T.LABELS.get(k, k) for k in strength_keys],
        "develop": [T.LABELS.get(k, k) for k in develop_keys],
        "tips": tips,
        "work_style": style,
        "applied_fit": applied_fit,
        "role_matches": matches,
        "streams": streams,
        "probes": probes,
        "outcome": ml.outcome_probability(scores) if group == "hiring" else None,
        "reflection": nlp.analyse(reflection),
        "flags": flags,
        "next_steps": T.NEXT_STEPS[group],
        "models": ml.model_sources(),
        "provisional": T.PROVISIONAL.format(n=config.MIN_NORM_SAMPLE) if not norms.ready else None,
        "personality_items_per_trait": config.ROUND2_PERSONALITY_PER_TRAIT,
    }


def _rating_cell(rt):
    extra = f" · {rt['percentile']}th percentile" if rt.get("percentile") is not None else ""
    return f"{rt['band']}{extra}"


def to_html(rep, include_quality=True):
    e = html.escape
    lst = lambda xs: "<ul>" + "".join(f"<li>{e(str(x))}</li>" for x in xs) + "</ul>" if xs else "<p>None identified.</p>"
    table = lambda head, rows: ("<table><tr>" + "".join(f"<th>{h}</th>" for h in head) + "</tr>" +
                                "".join("<tr>" + "".join(f"<td>{e(str(c))}</td>" for c in row) + "</tr>" for row in rows) + "</table>")
    ov, R = rep["overall"], rep["ratings"]
    out = [f"<h1>Psychometric Report</h1><p class='meta'><b>{e(rep['name'])}</b> · {rep['group_label']}"
           f"{' · Role: ' + e(rep['role']) if rep['role'] else ''} · {rep['date']}</p>",
           "<div class='cards'>"
           f"<div class='card'><div class='big'>{ov['index']}</div>Overall index /100</div>"
           f"<div class='card'><div class='big'>{ov['grade']}</div>{ov['label']}</div>"
           f"<div class='card'><div class='big'>{R['Overall']['correct']}/{R['Overall']['total']}</div>Reasoning · {R['Overall']['band']}</div>"
           f"<div class='card'><div class='big'>{R['Situation']['points']}/{R['Situation']['max']}</div>Situations · {R['Situation']['band']}</div>"
           "</div>"]
    if rep["recommendation"]:
        rc = rep["recommendation"]
        out.append(f"<div class='rec {rc['key']}'><b>{e(rc['title'])}</b>: {e(rc['why'])}</div>")
    out.append(f"<h2>Summary</h2><p>{e(rep['summary'])}</p><p class='note'>{e(rep['audience_line'])}</p>")
    out.append(f"<h2>Round 1: Reasoning</h2><p>{e(rep['reasoning_text']['Overall'])}</p>")
    out.append(table(["Section", "Correct", "Weighted score", "Band", "What it means"],
                     [[s, f"{R[s]['correct']}/{R[s]['total']}", f"{R[s]['pct']}%", _rating_cell(R[s]), rep["reasoning_text"][s]] for s in SECTIONS]))
    out.append(f"<h2>Round 2: Situation judgement</h2><p>{e(rep['situation_text'])}</p>")
    out.append(table(["Skill tested", "Response", "Points (0-3)"], [[c["skill"], c["result"], c["points"]] for c in rep["competencies"]]))
    out.append("<h2>Round 2: Personality profile</h2>")
    out.append(table(["Trait", "Score (1-5)", "Level", "Description"],
                     [[t, rep["personality"][t]["mean"], rep["personality"][t]["level"], rep["trait_text"][t]] for t in config.TRAITS]))
    if rep["personality_items_per_trait"] < 3:
        out.append("<p class='note'>Each trait is based on very few statements, so treat the profile as indicative.</p>")
    if rep["work_style"]:
        ws = rep["work_style"]
        out.append(f"<p><b>Work style (ML profile): {e(ws['name'])}</b>, a group typically strongest in "
                   f"{e(_join([s.lower() for s in ws['strengths']]))}.</p>")
    out.append(f"<h2>Strengths and areas to develop</h2><div class='two'><div><h3>Strengths</h3>{lst(rep['strengths'])}</div>"
               f"<div><h3>Areas to develop</h3>{lst(rep['develop'])}</div></div>")
    if rep["tips"]:
        out.append(f"<h3>Practice suggestions</h3>{lst(rep['tips'])}")
    if rep["applied_fit"]:
        f = rep["applied_fit"]
        out.append(f"<h2>Fit for {e(f['role'])}: {f['level']} ({f['pct']}%)</h2><p class='note'>{e(f['about'])}</p>")
        out.append(table(["Requirement", "Candidate", "Status"], [[c["requirement"], c["candidate"], c["status"]] for c in f["checks"]]))
        if rep["probes"]:
            out.append(f"<h3>Interview questions to probe the gaps</h3>{lst(rep['probes'])}")
    if rep["role_matches"]:
        out.append("<h2>Best-matching roles</h2>")
        out.append(table(["Role", "Fit", "Level", "About the role"], [[m["name"], f"{m['pct']}%", m["level"], m["about"]] for m in rep["role_matches"]]))
    if rep["streams"]:
        out.append("<h2>Streams to explore</h2>")
        out.append(table(["Stream", "Fit", "Level"], [[s["name"], f"{s['pct']}%", s["level"]] for s in rep["streams"]]))
    if rep["outcome"]:
        out.append(f"<p>Outcome model: {int(rep['outcome']['probability'] * 100)}% predicted chance of success (AUC {rep['outcome']['cv_auc']}).</p>")
    if rep["reflection"]:
        out.append(f"<h2>Written answer insights</h2>{lst(rep['reflection']['insights'])}"
                   f"<p class='note'>Keywords: {e(', '.join(rep['reflection']['keywords']))}. Not included in any score.</p>")
    if include_quality:
        out.append(f"<h2>Response quality</h2>{lst(rep['flags']) if rep['flags'] else '<p>No concerns found.</p>'}")
    out.append(f"<h2>Next steps</h2>{lst(rep['next_steps'])}")
    notes = [rep["provisional"]] if rep["provisional"] and include_quality else []
    if include_quality and any(src == "simulated" for src in rep.get("models", {}).values()):
        notes.append("ML models are currently trained on simulated data; retrain them once real results are collected.")
    notes.append("This is a screening tool, not a diagnosis or a validated test. Use it alongside interviews and other evidence.")
    out.append("".join(f"<p class='note'>{e(n)}</p>" for n in notes))
    css = ("body{font-family:Arial,sans-serif;max-width:860px;margin:32px auto;color:#1a1a1a;line-height:1.5;padding:0 16px}"
           "h1{color:#1F3864;margin-bottom:4px}h2{color:#1F3864;border-bottom:1px solid #ddd;padding-bottom:4px;margin-top:28px}"
           "table{border-collapse:collapse;width:100%;font-size:14px;margin:8px 0}td,th{border:1px solid #ddd;padding:6px;text-align:left;vertical-align:top}"
           "th{background:#EAF1FB}.meta{color:#555}.note{color:#666;font-size:13px}"
           ".cards{display:flex;gap:12px;margin:16px 0}.card{flex:1;border:1px solid #dde;border-radius:8px;padding:12px;text-align:center;font-size:13px;color:#444}"
           ".big{font-size:26px;font-weight:bold;color:#1F3864}.rec{padding:12px;border-radius:8px;margin:12px 0}"
           ".recommend{background:#E8F5E9}.consider{background:#FFF8E1}.not{background:#FDECEA}.review{background:#EEE}"
           ".two{display:flex;gap:24px}.two>div{flex:1}")
    return (f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>Report - {e(rep['name'])}</title><style>{css}</style>"
            f"</head><body>{''.join(out)}</body></html>")

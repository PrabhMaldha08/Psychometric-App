
import json
import time
import uuid

import altair as alt
import pandas as pd
import streamlit as st

import config
from engine import ml, paper as paper_mod, report as report_mod, scoring, storage
import simulate
import train

st.set_page_config(page_title="Psychometric Test", layout="centered")
ss = st.session_state


def reset():
    for k in list(ss.keys()):
        del ss[k]


def new_paper(group):
    usage, recent = storage.question_usage(group, config.RECENT_PAPERS)
    return paper_mod.build_paper(group, seed=uuid.uuid4().int, exposure=usage, recent=recent)

def start_screen():
    st.title("Psychometric Test")
    st.write("Two rounds, 10 questions each: **Round 1, Reasoning** and **Round 2, Situations and personality**. "
             "Answer each question before moving on; you can't go back.")
    with st.form("start"):
        name = st.text_input("Full name")
        group = st.selectbox("Who is taking the test?", list(config.GROUPS), format_func=config.GROUPS.get)
        role = st.selectbox("Role applied for (hiring candidates only)", [""] + list(config.ROLE_PROFILES))
        ok = st.form_submit_button("Start test", type="primary")
    if ok:
        if not name.strip():
            st.error("Please enter a name.")
            return
        if group == "hiring" and not role:
            st.error("Please choose the role applied for.")
            return
        ss.update(stage="test", name=name.strip(), group=group,
                  role=role if group == "hiring" else "",
                  paper=new_paper(group),
                  idx=0, answers={}, shown_at={})
        st.rerun()


def all_questions():
    return [("Round 1: Reasoning", q) for q in ss.paper["round1"]] + \
           [("Round 2: Situations and personality", q) for q in ss.paper["round2"]]


def question_screen():
    qs = all_questions()
    if ss.idx >= len(qs):
        ss.stage = "reflection" if config.REFLECTION_ENABLED else "done"
        st.rerun()
    round_label, q = qs[ss.idx]
    ss.shown_at.setdefault(q["id"], time.time())
    st.caption(f"{round_label} · Question {ss.idx % 10 + 1} of 10")
    st.progress(ss.idx / len(qs))

    if q["type"] == "personality":
        st.markdown(f"**How well does this describe you?**\n\n### {q['question']}")
        choice = st.radio("Your answer", config.LIKERT, index=None, key=f"r_{q['id']}", horizontal=True)
        value = config.LIKERT.index(choice) + 1 if choice else None
    else:
        st.markdown(f"### {q['question']}")
        labels = [f"{k}) {v}" for k, v in q["options"].items()]
        choice = st.radio("Choose one", labels, index=None, key=f"r_{q['id']}")
        value = choice.split(")")[0] if choice else None

    last = ss.idx == len(qs) - 1
    if st.button("Finish" if last else "Next", type="primary", disabled=value is None):
        ss.answers[q["id"]] = {"choice": value, "seconds": round(time.time() - ss.shown_at[q["id"]], 1)}
        ss.idx += 1
        st.rerun()


def reflection_screen():
    st.subheader("One last question (optional)")
    text = st.text_area(config.REFLECTION_PROMPT, height=140)
    if st.button("Submit and see result", type="primary"):
        ss.reflection = text
        ss.stage = "done"
        st.rerun()


def finish():
    if "report" not in ss:
        scores = scoring.score_attempt(ss.paper, ss.answers)
        rep = report_mod.build_report(ss.name, ss.group, ss.role, scores, ss.get("reflection", ""))
        storage.save_attempt(ss.name, ss.group, ss.role, scores, ss.answers, ss.get("reflection", ""), rep, paper=ss.paper)
        ss.report = rep
    show_report(ss.report)
    if st.button("Start a new test"):
        reset()
        st.rerun()


def bar(df, x, y, title, domain=None, color="#2E5C9A"):
    enc_x = alt.X(x, scale=alt.Scale(domain=domain) if domain else alt.Undefined, title=None)
    return (alt.Chart(df, title=title).mark_bar(color=color, cornerRadiusEnd=3)
            .encode(x=enc_x, y=alt.Y(y, sort=None, title=None), tooltip=list(df.columns))
            .properties(height=max(120, 42 * len(df))))


REC_STYLE = {"recommend": st.success, "consider": st.warning, "not": st.error, "review": st.info}


def show_report(rep, admin=False):
    ov, R = rep["overall"], rep["ratings"]
    st.title(f"Result: {rep['name']}")
    st.caption(f"{rep['group_label']}{' · Role: ' + rep['role'] if rep['role'] else ''} · {rep['date']}")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Overall index", f"{ov['index']}/100")
    c2.metric("Grade", ov["grade"], ov["label"], delta_color="off")
    c3.metric("Reasoning", f"{R['Overall']['correct']}/{R['Overall']['total']}", R["Overall"]["band"], delta_color="off")
    c4.metric("Situations", f"{R['Situation']['points']}/{R['Situation']['max']}", R["Situation"]["band"], delta_color="off")
    if rep["recommendation"]:
        rc = rep["recommendation"]
        REC_STYLE[rc["key"]](f"**{rc['title']}**: {rc['why']}")
    st.write(rep["summary"])

    tab_names = ["Reasoning", "Situations", "Personality", "Roles" if rep["group"] != "school" else "Streams",
                 "Strengths & next steps"] + (["Quality (admin only)"] if admin else [])
    tabs = st.tabs(tab_names)

    with tabs[0]:
        sec = pd.DataFrame([{"Section": s, "Score %": R[s]["pct"], "Correct": f"{R[s]['correct']}/{R[s]['total']}",
                             "Band": R[s]["band"], "Percentile": R[s]["percentile"]} for s in ["Logical", "Numerical", "Verbal"]])
        st.altair_chart(bar(sec, "Score %:Q", "Section:N", "Weighted score by section", [0, 100]), width="stretch")
        st.write(rep["reasoning_text"]["Overall"])
        for s in ["Logical", "Numerical", "Verbal"]:
            st.markdown(f"- **{s}** · {R[s]['correct']}/{R[s]['total']} · {R[s]['band']}: {rep['reasoning_text'][s]}")

    with tabs[1]:
        st.write(rep["situation_text"])
        st.dataframe(pd.DataFrame(rep["competencies"]).rename(columns={"skill": "Skill tested", "result": "Response", "points": "Points (0-3)"}),
                     hide_index=True, width="stretch")

    with tabs[2]:
        tr = pd.DataFrame([{"Trait": t, "Score (1-5)": rep["personality"][t]["mean"], "Level": rep["personality"][t]["level"]}
                           for t in config.TRAITS])
        st.altair_chart(bar(tr, "Score (1-5):Q", "Trait:N", "Trait scores", [1, 5], "#3D8B6E"), width="stretch")
        for t in config.TRAITS:
            st.markdown(f"- **{t}** ({rep['personality'][t]['level']}): {rep['trait_text'][t]}")
        if rep["work_style"]:
            ws = rep["work_style"]
            st.info(f"**Work style (ML profile): {ws['name']}**, a group typically strongest in "
                    f"{' and '.join(s.lower() for s in ws['strengths'])}.")
        if rep["personality_items_per_trait"] < 3:
            st.caption("Each trait is based on very few statements, so treat the profile as indicative.")

    with tabs[3]:
        if rep["applied_fit"]:
            f = rep["applied_fit"]
            st.subheader(f"Fit for {f['role']}: {f['level']} ({f['pct']}%)")
            st.caption(f["about"])
            st.dataframe(pd.DataFrame(f["checks"])[["requirement", "candidate", "status"]]
                         .rename(columns=str.capitalize), hide_index=True, width="stretch")
            if rep["probes"]:
                st.markdown("**Interview questions to probe the gaps**")
                for p in rep["probes"]:
                    st.markdown(f"- {p}")
        if rep["role_matches"]:
            st.subheader("Best-matching roles")
            rm = pd.DataFrame([{"Role": m["name"], "Fit %": m["pct"], "Level": m["level"], "About": m["about"]} for m in rep["role_matches"]])
            st.altair_chart(bar(rm[["Role", "Fit %"]], "Fit %:Q", "Role:N", "Fit by role", [0, 100], "#7A5195"), width="stretch")
            st.dataframe(rm, hide_index=True, width="stretch")
        if rep["streams"]:
            st.subheader("Streams to explore")
            stdf = pd.DataFrame([{"Stream": s["name"], "Fit %": s["pct"], "Level": s["level"]} for s in rep["streams"]])
            st.dataframe(stdf, hide_index=True, width="stretch")
            st.caption("Indicative only. Discuss with a school counsellor before choosing a stream.")
        if rep["outcome"]:
            st.metric("Predicted success (outcome model)", f"{int(rep['outcome']['probability'] * 100)}%",
                      f"model AUC {rep['outcome']['cv_auc']}", delta_color="off")

    with tabs[4]:
        a, b = st.columns(2)
        a.markdown("**Strengths**\n" + ("\n".join(f"- {x}" for x in rep["strengths"]) or "\n- None identified"))
        b.markdown("**Areas to develop**\n" + ("\n".join(f"- {x}" for x in rep["develop"]) or "\n- None identified"))
        if rep["tips"]:
            st.markdown("**Practice suggestions**\n" + "\n".join(f"- {t}" for t in rep["tips"]))
        st.markdown("**Next steps**\n" + "\n".join(f"- {n}" for n in rep["next_steps"]))
        if rep["reflection"]:
            st.markdown("**Written answer insights (NLP)**\n" + "\n".join(f"- {i}" for i in rep["reflection"]["insights"]))
            st.caption("Keywords: " + ", ".join(rep["reflection"]["keywords"]) + ". Not included in any score.")

    if admin:
      with tabs[5]:
          if rep["flags"]:
              st.warning("\n".join(f"- {f}" for f in rep["flags"]))
          else:
              st.success("No response-quality concerns found.")
          if rep["provisional"]:
              st.caption(rep["provisional"])
          if any(v == "simulated" for v in rep.get("models", {}).values()):
              st.caption("ML models are currently trained on simulated data; retrain them on the Admin page once real results are collected.")

    st.download_button("Download full report (HTML)", report_mod.to_html(rep, include_quality=admin),
                       file_name=f"report_{rep['name'].replace(' ', '_')}.html", mime="text/html")


def admin():
    st.title("Admin")
    if not ss.get("admin_ok"):
        pw = st.text_input("Admin password", type="password")
        if st.button("Log in"):
            ss.admin_ok = pw == config.ADMIN_PASSWORD
            if not ss.admin_ok:
                st.error("Wrong password.")
            st.rerun()
        return

    real = storage.load_attempts(include_simulated=False)
    allr = storage.load_attempts(include_simulated=True)
    st.subheader("Data")
    counts = pd.DataFrame([{"Group": config.GROUPS[g],
                            "Real results": int((real["grp"] == g).sum()),
                            "Simulated": int(((allr["grp"] == g) & (allr["simulated"] == 1)).sum()),
                            "Percentiles active": (real["grp"] == g).sum() >= config.MIN_NORM_SAMPLE}
                           for g in config.GROUPS])
    st.dataframe(counts, hide_index=True, width="stretch")

    st.subheader("Machine learning models")
    for k, v in ml.model_status().items():
        st.write(f"- {k}: {v}")
    c1, c2, c3 = st.columns(3)
    if c1.button("Add 300 simulated attempts"):
        simulate.main(300, seed=int(time.time()))
        st.rerun()
    if c2.button("Train models", type="primary"):
        st.success(train.train_all())
    if c3.button("Delete simulated data"):
        storage.delete_simulated()
        st.rerun()
    up = st.file_uploader("Outcome data for the outcome model (CSV: attempt_id, outcome)", type="csv")
    if up is not None and st.button("Train outcome model"):
        path = config.DATA_DIR / "outcomes_upload.csv"
        path.write_bytes(up.getvalue())
        st.success(train.train_all(outcomes_csv=path))

    st.subheader("Question bank")
    from collections import Counter
    from engine import generators
    bank = paper_mod.load_bank()
    cnt = Counter((q["group"], q["type"]) for q in bank)
    st.dataframe(pd.DataFrame([{"Group": config.GROUPS[g], "Reasoning (bank)": cnt[(g, "reasoning")],
                                "Situation": cnt[(g, "situation")], "Personality": cnt[(g, "personality")]}
                               for g in config.GROUPS]), hide_index=True, width="stretch")
    st.caption(f"Plus generated reasoning questions: {int(config.GENERATED_SHARE * 100)}% of each Round 1 is created fresh.")
    pg = st.selectbox("Preview generated questions for", list(config.GROUPS), format_func=config.GROUPS.get)
    if st.button("Generate 6 sample questions"):
        import random as _r
        rr = _r.Random()
        for cat in ["Logical", "Numerical", "Verbal"]:
            for lvl in ["Medium", "Hard"]:
                q = generators.generate(rr, pg, cat, lvl)
                st.markdown(f"**{cat} · {lvl}:** {q['question']}  \n" +
                            " · ".join(f"{k}) {v}" for k, v in q["options"].items()) + f"  \n*Answer: {q['answer']}*")

    st.subheader("Results")
    show_sim = st.checkbox("Include simulated attempts")
    df = allr if show_sim else real
    cols = ["id", "created_at", "name", "grp", "role", "reasoning_pct", "logical_pct", "numerical_pct",
            "verbal_pct", "situation_pct", *storage.TRAIT_COLS.values(), "flags"]
    st.dataframe(df[cols], hide_index=True, width="stretch")
    st.download_button("Download results (CSV)", df[cols].to_csv(index=False), "results.csv", "text/csv")

    if len(df):
        pick = st.selectbox("Open a report", df["id"], format_func=lambda i: f"#{i} {df.loc[df['id'] == i, 'name'].iloc[0]}")
        rep = json.loads(df.loc[df["id"] == pick, "result"].iloc[0])
        if rep:
            show_report(rep, admin=True)
        else:
            st.caption("Simulated attempts have no stored report.")


page = st.sidebar.radio("Page", ["Take test", "Admin"])
if page == "Admin":
    admin()
else:
    stage = ss.get("stage", "start")
    {"start": start_screen, "test": question_screen, "reflection": reflection_screen, "done": finish}[stage]()

import json

import joblib
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.ensemble import IsolationForest
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

import config
from engine.storage import TRAIT_COLS

QUALITY_FEATURES = ["total_seconds", "median_seconds", "sd_seconds", "fast_share",
                    "r1_letter_entropy", "r1_top_letter_share", "likert_sd", "likert_extreme_share"]
PROFILE_FEATURES = list(TRAIT_COLS.values())

TRAIT_ADJ = {"Openness": "Curious", "Conscientiousness": "Dependable", "Extraversion": "Outgoing",
             "Agreeableness": "Collaborative", "Emotional stability": "Calm"}
TRAIT_NOUN = {"Openness": "Explorer", "Conscientiousness": "Organiser", "Extraversion": "Connector",
              "Agreeableness": "Supporter", "Emotional stability": "Anchor"}

QUALITY_PATH = config.MODEL_DIR / "quality_model.joblib"
PROFILE_PATH = config.MODEL_DIR / "profile_model.joblib"
OUTCOME_PATH = config.MODEL_DIR / "outcome_model.joblib"


def _quality_matrix(df):
    feats = pd.DataFrame([json.loads(f) for f in df["features"]])
    X = feats[QUALITY_FEATURES].copy()
    X["reasoning_pct"] = df["reasoning_pct"].values
    X["situation_pct"] = df["situation_pct"].values
    return X


def train_quality(df, source="real"):
    X = _quality_matrix(df)
    model = make_pipeline(StandardScaler(), IsolationForest(n_estimators=200, contamination=0.05, random_state=42))
    model.fit(X)
    joblib.dump({"model": model, "columns": list(X.columns), "n": len(X), "source": source}, QUALITY_PATH)
    return len(X)


def _name_clusters(centres):
    """Name each cluster after its two strongest traits relative to the average centre."""
    centres = pd.DataFrame(centres, columns=config.TRAITS)
    rel = centres - centres.mean()
    names, used = [], set()
    for _, row in rel.iterrows():
        top = row.sort_values(ascending=False).index[:2]
        name = f"{TRAIT_ADJ[top[0]]} {TRAIT_NOUN[top[1]]}"
        if name in used:
            name = f"{TRAIT_ADJ[top[1]]} {TRAIT_NOUN[top[0]]}"
        used.add(name)
        names.append({"name": name, "strengths": list(top),
                      "lower": list(row.sort_values().index[:1])})
    return names


def train_profiles(df, source="real"):
    X = df[PROFILE_FEATURES].to_numpy(dtype=float)
    scaler = StandardScaler().fit(X)
    km = KMeans(n_clusters=config.N_PROFILE_CLUSTERS, n_init=20, random_state=42).fit(scaler.transform(X))
    centres = scaler.inverse_transform(km.cluster_centers_)
    joblib.dump({"scaler": scaler, "kmeans": km, "names": _name_clusters(centres),
                 "centres": centres.tolist(), "n": len(X), "source": source}, PROFILE_PATH)
    return len(X)


def train_outcome(df, outcome_col):
    """df must contain the score columns plus a 0/1 outcome column you collected yourself."""
    cols = ["reasoning_pct", "logical_pct", "numerical_pct", "verbal_pct", "situation_pct"] + PROFILE_FEATURES
    data = df.dropna(subset=cols + [outcome_col])
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    auc = cross_val_score(model, data[cols], data[outcome_col], cv=5, scoring="roc_auc").mean()
    model.fit(data[cols], data[outcome_col])
    joblib.dump({"model": model, "columns": cols, "cv_auc": float(auc), "n": len(data), "source": "real"}, OUTCOME_PATH)
    return float(auc)


def _load(path):
    return joblib.load(path) if path.exists() else None


def quality_check(scores):
    bundle = _load(QUALITY_PATH)
    if bundle is None:
        return None
    row = dict(scores["quality"]["features"])
    row["reasoning_pct"] = scores["reasoning"]["pct"]
    row["situation_pct"] = scores["situation"]["pct"]
    X = pd.DataFrame([row])[bundle["columns"]]
    score = float(bundle["model"].decision_function(X)[0])
    return {"unusual": bool(bundle["model"].predict(X)[0] == -1), "score": round(score, 3)}


def work_style(scores):
    bundle = _load(PROFILE_PATH)
    if bundle is None:
        return None
    x = np.array([[scores["personality"][t]["mean"] for t in config.TRAITS]])
    z = bundle["scaler"].transform(x)
    cluster = int(bundle["kmeans"].predict(z)[0])
    dists = np.linalg.norm(bundle["kmeans"].cluster_centers_ - z, axis=1)
    closeness = float(np.exp(-dists[cluster]) / np.exp(-dists).sum())
    return {**bundle["names"][cluster], "cluster": cluster, "match": round(closeness, 2)}


def outcome_probability(scores):
    bundle = _load(OUTCOME_PATH)
    if bundle is None:
        return None
    sec = scores["reasoning"]["sections"]
    row = {"reasoning_pct": scores["reasoning"]["pct"],
           "logical_pct": sec["Logical"]["pct"], "numerical_pct": sec["Numerical"]["pct"],
           "verbal_pct": sec["Verbal"]["pct"], "situation_pct": scores["situation"]["pct"],
           **{col: scores["personality"][t]["mean"] for t, col in TRAIT_COLS.items()}}
    p = bundle["model"].predict_proba(pd.DataFrame([row])[bundle["columns"]])[0, 1]
    return {"probability": round(float(p), 2), "cv_auc": round(bundle["cv_auc"], 2)}


def model_status():
    out = {}
    for label, path in [("Response-quality model", QUALITY_PATH), ("Work-style profiles", PROFILE_PATH),
                        ("Outcome model", OUTCOME_PATH)]:
        b = _load(path)
        out[label] = f"trained on {b['n']} {b.get('source', 'real')} attempts" if b else "not trained"
    return out


def model_sources():
    """Which data each trained model came from: 'real', 'simulated' or 'real + simulated'."""
    out = {}
    for label, path in [("quality", QUALITY_PATH), ("profiles", PROFILE_PATH), ("outcome", OUTCOME_PATH)]:
        b = _load(path)
        if b:
            out[label] = b.get("source", "real")
    return out

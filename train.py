
import argparse

import pandas as pd

import config
from engine import ml, storage


def train_all(outcomes_csv=None, allow_simulated=True):
    real = storage.load_attempts(include_simulated=False)
    data, source = real, "real"
    if len(real) < config.MIN_TRAIN_SAMPLE:
        if not allow_simulated:
            return f"Need at least {config.MIN_TRAIN_SAMPLE} real attempts (have {len(real)})."
        data = storage.load_attempts(include_simulated=True)
        source = "simulated" if len(real) == 0 else "real + simulated"
    if len(data) < config.MIN_TRAIN_SAMPLE:
        return f"Need at least {config.MIN_TRAIN_SAMPLE} attempts (have {len(data)}). Run simulate.py or collect results first."
    config.MODEL_DIR.mkdir(exist_ok=True)
    n1 = ml.train_quality(data, source)
    n2 = ml.train_profiles(data, source)
    msg = [f"Response-quality model trained on {n1} attempts ({source}).",
           f"Work-style profile model trained on {n2} attempts ({source})."]
    if outcomes_csv:
        out = pd.read_csv(outcomes_csv)
        merged = real.merge(out, left_on="id", right_on="attempt_id")
        if len(merged) < config.MIN_TRAIN_SAMPLE:
            msg.append(f"Outcome model skipped: only {len(merged)} real attempts have outcomes.")
        else:
            auc = ml.train_outcome(merged, "outcome")
            msg.append(f"Outcome model trained on {len(merged)} real attempts (cross-validated AUC {auc:.2f}).")
    return "\n".join(msg)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--outcomes")
    print(train_all(ap.parse_args().outcomes))

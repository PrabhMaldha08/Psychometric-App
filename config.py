import os 
"""All settings in one place. Change values here, not in the engine code."""
from pathlib import Path

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
MODEL_DIR = BASE_DIR / "models"
QUESTION_BANK = DATA_DIR / "question_bank.json"
DB_PATH = DATA_DIR / "results.db"

ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "VIQ")

GROUPS = {"school": "School Students", "college": "College Students", "hiring": "Hiring Candidates"}
TRAITS = ["Openness", "Conscientiousness", "Extraversion", "Agreeableness", "Emotional stability"]


ROUND1_BLUEPRINT = {
    "Logical":   {"Medium": 2, "Hard": 2},
    "Numerical": {"Medium": 1, "Hard": 2},
    "Verbal":    {"Medium": 1, "Hard": 2},
}
DIFFICULTY_WEIGHT = {"Easy": 0.75, "Medium": 1.0, "Hard": 1.5}

GENERATED_SHARE = 0.5
RECENT_PAPERS = 3

# Round 2: situation questions mixed with personality statements.
ROUND2_SITUATIONS = 5
ROUND2_PERSONALITY_PER_TRAIT = 1   # 1 = your spec (5 statements). 3-4 gives a more reliable profile.

REFLECTION_ENABLED = True
REFLECTION_PROMPT = "In 2-4 sentences, describe a recent challenge you faced and what you did about it."

LIKERT = ["Strongly disagree", "Disagree", "Neutral", "Agree", "Strongly agree"]

BANDS = ["Low", "Below average", "Average", "Above average", "High"]
CRITERION_CUTS = [40, 55, 70, 85]          # % score -> band
PERCENTILE_CUTS = [10, 30, 70, 90]
MIN_NORM_SAMPLE = 100                       # real results needed per group before percentiles are shown

TRAIT_LEVEL_CUTS = (2.5, 3.5)               # mean item score 1-5 -> Low / Average / High

FAST_SECONDS = {"reasoning": 5, "situation": 3, "personality": 1.5}
FAST_SHARE_FLAG = 0.5        # flag if more than half the answers were faster than the limits above
SAME_LETTER_SHARE_FLAG = 0.8 # flag if 80%+ of reasoning answers used the same option letter

# Role and stream definitions live in engine/roles.py.
from engine.roles import ROLES as ROLE_PROFILES, STREAMS, PROBES  # noqa: E402


OVERALL_WEIGHTS = {
    "school":  {"reasoning": 0.6, "situation": 0.4, "fit": 0.0},
    "college": {"reasoning": 0.5, "situation": 0.3, "fit": 0.2},
    "hiring":  {"reasoning": 0.45, "situation": 0.3, "fit": 0.25},
}
GRADES = [(85, "A+", "Outstanding"), (75, "A", "Strong"), (65, "B", "Good"), (50, "C", "Developing"), (0, "D", "Needs support")]
FIT_LEVELS = [(80, "Strong fit"), (65, "Good fit"), (50, "Partial fit"), (0, "Weak fit")]
# Hiring recommendation thresholds (overall index, role fit %)
RECOMMEND = {"recommend": (70, 65), "consider": (55, 50)}

N_PROFILE_CLUSTERS = 4
MIN_TRAIN_SAMPLE = 50

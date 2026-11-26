import numpy as np
import pandas as pd

from bkt_model import BKTParams, BKTTracker

# NOTE: scikit-learn/SciPy are blocked by a Windows Application Control policy,
# so AUC and accuracy are implemented here with NumPy/pandas only.

SEED = 42
NUM_TRAIN = 14


def roc_auc_score(y_true, y_prob):
    """Rank-based AUC (Mann-Whitney U), handles ties with average ranks."""
    y_true = np.asarray(y_true)
    ranks = pd.Series(y_prob).rank(method="average").to_numpy()
    n_pos = int((y_true == 1).sum())
    n_neg = int((y_true == 0).sum())
    if n_pos == 0 or n_neg == 0:
        return float("nan")
    return (ranks[y_true == 1].sum() - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg)


def accuracy_score(y_true, y_pred):
    return float(np.mean(np.asarray(y_true) == np.asarray(y_pred)))


# ---------- 1. Load and split BY STUDENT ----------
df = pd.read_csv("data/processed/bkt_sample.csv")
students = np.array(sorted(df["ITEST_id"].unique()))
rng = np.random.default_rng(SEED)
shuffled = rng.permutation(students)
train_students = set(shuffled[:NUM_TRAIN])
test_students = set(shuffled[NUM_TRAIN:])

train_df = df[df["ITEST_id"].isin(train_students)]
test_df = df[df["ITEST_id"].isin(test_students)]
print(f"Train: {len(train_students)} students, {len(train_df):,} interactions")
print(f"Test : {len(test_students)} students, {len(test_df):,} interactions")
print(f"Test correct rate: {test_df['correct'].mean():.3f}")


# ---------- 2. BKT next-answer prediction ----------
def bkt_predictions(data, params):
    """Predict P(correct) for each row BEFORE seeing the answer."""
    tracker = BKTTracker(params)
    preds = []
    for row in data.itertuples():
        mastery = tracker.get_mastery(row.ITEST_id, row.skill)
        p_correct = mastery * (1 - params.p_slip) + (1 - mastery) * params.p_guess
        preds.append(p_correct)
        tracker.update(row.ITEST_id, row.skill, row.correct)
    return np.array(preds)


def report(name, y_true, y_prob):
    auc = roc_auc_score(y_true, y_prob)
    acc = accuracy_score(y_true, (y_prob >= 0.5).astype(int))
    print(f"{name:<28} AUC = {auc:.3f}   Accuracy = {acc:.3f}")


y_test = test_df["correct"].to_numpy()

# ---------- 3. Baselines (learned from TRAIN students only) ----------
global_rate = train_df["correct"].mean()
skill_rate = train_df.groupby("skill")["correct"].mean()
baseline_global = np.full(len(test_df), global_rate)
baseline_skill = test_df["skill"].map(skill_rate).fillna(global_rate).to_numpy()

# ---------- 4. Results ----------
print("\n===== NEXT-ANSWER PREDICTION ON TEST STUDENTS =====")
report("Baseline: global rate", y_test, baseline_global)
report("Baseline: per-skill rate", y_test, baseline_skill)

bkt_test = bkt_predictions(test_df, BKTParams())
report("BKT (illustrative params)", y_test, bkt_test)

print("\nNote: BKT parameters above are NOT fitted to data yet.")
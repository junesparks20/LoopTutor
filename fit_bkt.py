import math

import numpy as np
import pandas as pd

from bkt_model import BKTParams

SEED = 42
NUM_TRAIN = 14
N_RANDOM = 1500   # random candidates
N_REFINE = 1500   # local refinement steps

# Search bounds: (low, high). Guess/slip capped at 0.30 to avoid degenerate fits.
BOUNDS = {
    "p_init": (0.01, 0.99),
    "p_learn": (0.001, 0.50),
    "p_guess": (0.01, 0.30),
    "p_slip": (0.01, 0.30),
}


# ---------- Metrics (NumPy/pandas only) ----------
def roc_auc_score(y_true, y_prob):
    y_true = np.asarray(y_true)
    ranks = pd.Series(y_prob).rank(method="average").to_numpy()
    n_pos = int((y_true == 1).sum())
    n_neg = int((y_true == 0).sum())
    return (ranks[y_true == 1].sum() - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg)


def accuracy_score(y_true, y_pred):
    return float(np.mean(np.asarray(y_true) == np.asarray(y_pred)))


# ---------- Same student-level split as evaluate_bkt.py ----------
df = pd.read_csv("data/processed/bkt_sample.csv")
students = np.array(sorted(df["ITEST_id"].unique()))
rng = np.random.default_rng(SEED)
shuffled = rng.permutation(students)
train_students = set(shuffled[:NUM_TRAIN])
test_students = set(shuffled[NUM_TRAIN:])
train_df = df[df["ITEST_id"].isin(train_students)]
test_df = df[df["ITEST_id"].isin(test_students)]

# One list of answers (in time order) per (student, skill) sequence
train_seqs = [
    g["correct"].tolist() for _, g in train_df.groupby(["ITEST_id", "skill"])
]
n_train_rows = sum(len(s) for s in train_seqs)


# ---------- Log-likelihood of the training data ----------
def log_likelihood(seqs, p_init, p_learn, p_guess, p_slip):
    total = 0.0
    for seq in seqs:
        L = p_init
        for c in seq:
            p_correct = L * (1 - p_slip) + (1 - L) * p_guess
            p_correct = min(max(p_correct, 1e-9), 1 - 1e-9)
            total += math.log(p_correct if c == 1 else 1 - p_correct)
            if c == 1:
                num = L * (1 - p_slip)
                den = num + (1 - L) * p_guess
            else:
                num = L * p_slip
                den = num + (1 - L) * (1 - p_guess)
            L = num / den
            L = L + (1 - L) * p_learn
    return total


def ll_of(params_dict):
    return log_likelihood(train_seqs, **params_dict)


# ---------- Search ----------
search_rng = np.random.default_rng(SEED)
names = list(BOUNDS)

best = None
best_ll = -float("inf")

print("Stage 1: random search...")
for _ in range(N_RANDOM):
    cand = {n: float(search_rng.uniform(*BOUNDS[n])) for n in names}
    ll = ll_of(cand)
    if ll > best_ll:
        best, best_ll = cand, ll
print(f"  best log-likelihood after random search: {best_ll:.1f}")

print("Stage 2: local refinement...")
step = 0.05
for i in range(N_REFINE):
    cand = {}
    for n in names:
        lo, hi = BOUNDS[n]
        cand[n] = float(np.clip(best[n] + search_rng.normal(0, step), lo, hi))
    ll = ll_of(cand)
    if ll > best_ll:
        best, best_ll = cand, ll
    if (i + 1) % 500 == 0:
        step *= 0.5  # take smaller steps as we get closer
print(f"  best log-likelihood after refinement: {best_ll:.1f}")

# ---------- Compare training fit: illustrative vs fitted ----------
illus = BKTParams()
illus_dict = {
    "p_init": illus.p_init, "p_learn": illus.p_learn,
    "p_guess": illus.p_guess, "p_slip": illus.p_slip,
}
print("\n===== PARAMETERS =====")
print(f"{'':<14}{'illustrative':>14}{'fitted':>10}")
for n in names:
    print(f"{n:<14}{illus_dict[n]:>14.3f}{best[n]:>10.3f}")
print(f"\nTrain log-likelihood per interaction "
      f"(higher = better, so closer to 0):")
print(f"  illustrative: {ll_of(illus_dict) / n_train_rows:.4f}")
print(f"  fitted      : {best_ll / n_train_rows:.4f}")


# ---------- Evaluate on TEST students ----------
def bkt_predictions(data, p):
    mastery = {}
    preds = []
    for row in data.itertuples():
        key = (row.ITEST_id, row.skill)
        L = mastery.get(key, p["p_init"])
        preds.append(L * (1 - p["p_slip"]) + (1 - L) * p["p_guess"])
        if row.correct == 1:
            num = L * (1 - p["p_slip"])
            den = num + (1 - L) * p["p_guess"]
        else:
            num = L * p["p_slip"]
            den = num + (1 - L) * (1 - p["p_guess"])
        L = num / den
        mastery[key] = L + (1 - L) * p["p_learn"]
    return np.array(preds)


y_test = test_df["correct"].to_numpy()
skill_rate = train_df.groupby("skill")["correct"].mean()
base_skill = (
    test_df["skill"].map(skill_rate).fillna(train_df["correct"].mean()).to_numpy()
)


def report(name, y_prob):
    auc = roc_auc_score(y_test, y_prob)
    acc = accuracy_score(y_test, (y_prob >= 0.5).astype(int))
    print(f"{name:<30} AUC = {auc:.3f}   Accuracy = {acc:.3f}")


print("\n===== NEXT-ANSWER PREDICTION ON TEST STUDENTS =====")
print(f"(test correct rate {y_test.mean():.3f}; always-incorrect accuracy "
      f"{1 - y_test.mean():.3f})")
report("Baseline: per-skill rate", base_skill)
report("BKT illustrative params", bkt_predictions(test_df, illus_dict))
report("BKT fitted on train students", bkt_predictions(test_df, best))

print("\nFitted parameters are estimated from 14 training students only.")
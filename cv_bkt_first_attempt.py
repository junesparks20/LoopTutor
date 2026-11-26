import math

import numpy as np
import pandas as pd

SEED = 42
N_FOLDS = 5
N_RANDOM = 1000
N_REFINE = 1000

BOUNDS = {
    "p_init": (0.01, 0.99),
    "p_learn": (0.001, 0.50),
    "p_guess": (0.01, 0.30),
    "p_slip": (0.01, 0.30),
}
NAMES = list(BOUNDS)
ILLUSTRATIVE = {"p_init": 0.30, "p_learn": 0.15, "p_guess": 0.20, "p_slip": 0.10}


def roc_auc_score(y_true, y_prob):
    y_true = np.asarray(y_true)
    ranks = pd.Series(y_prob).rank(method="average").to_numpy()
    n_pos = int((y_true == 1).sum())
    n_neg = int((y_true == 0).sum())
    return (ranks[y_true == 1].sum() - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg)


def accuracy_score(y_true, y_pred):
    return float(np.mean(np.asarray(y_true) == np.asarray(y_pred)))


def bkt_step(L, correct, p):
    if correct == 1:
        num = L * (1 - p["p_slip"])
        den = num + (1 - L) * p["p_guess"]
    else:
        num = L * p["p_slip"]
        den = num + (1 - L) * (1 - p["p_guess"])
    L = num / den
    return L + (1 - L) * p["p_learn"]


def log_likelihood(seqs, p):
    total = 0.0
    for seq in seqs:
        L = p["p_init"]
        for c in seq:
            pc = L * (1 - p["p_slip"]) + (1 - L) * p["p_guess"]
            pc = min(max(pc, 1e-9), 1 - 1e-9)
            total += math.log(pc if c == 1 else 1 - pc)
            L = bkt_step(L, c, p)
    return total


def fit(seqs, seed):
    rng = np.random.default_rng(seed)
    best, best_ll = None, -float("inf")
    for _ in range(N_RANDOM):
        cand = {n: float(rng.uniform(*BOUNDS[n])) for n in NAMES}
        ll = log_likelihood(seqs, cand)
        if ll > best_ll:
            best, best_ll = cand, ll
    step = 0.05
    for i in range(N_REFINE):
        cand = {
            n: float(np.clip(best[n] + rng.normal(0, step), *BOUNDS[n]))
            for n in NAMES
        }
        ll = log_likelihood(seqs, cand)
        if ll > best_ll:
            best, best_ll = cand, ll
        if (i + 1) % 350 == 0:
            step *= 0.5
    return best


def predict(data, p):
    mastery, preds = {}, []
    for row in data.itertuples():
        key = (row.ITEST_id, row.skill)
        L = mastery.get(key, p["p_init"])
        preds.append(L * (1 - p["p_slip"]) + (1 - L) * p["p_guess"])
        mastery[key] = bkt_step(L, row.correct, p)
    return np.array(preds)


# ---------- Student-level folds ----------
df = pd.read_csv("data/processed/bkt_first_attempt.csv")
students = np.array(sorted(df["ITEST_id"].unique()))
shuffled = np.random.default_rng(SEED).permutation(students)
folds = np.array_split(shuffled, N_FOLDS)

results = {"Per-skill rate": [], "BKT illustrative": [], "BKT fitted": []}
accs = {k: [] for k in results}
fitted_params = []

for k, test_ids in enumerate(folds, start=1):
    test_set = set(test_ids)
    train_df = df[~df["ITEST_id"].isin(test_set)]
    test_df = df[df["ITEST_id"].isin(test_set)]
    y = test_df["correct"].to_numpy()

    seqs = [g["correct"].tolist() for _, g in train_df.groupby(["ITEST_id", "skill"])]
    print(f"Fold {k}/{N_FOLDS}: fitting on {train_df['ITEST_id'].nunique()} "
          f"students, testing on {len(test_set)}...")
    p_fit = fit(seqs, SEED + k)
    fitted_params.append(p_fit)

    skill_rate = train_df.groupby("skill")["correct"].mean()
    base = test_df["skill"].map(skill_rate).fillna(train_df["correct"].mean()).to_numpy()

    preds = {
        "Per-skill rate": base,
        "BKT illustrative": predict(test_df, ILLUSTRATIVE),
        "BKT fitted": predict(test_df, p_fit),
    }
    for name, pr in preds.items():
        results[name].append(roc_auc_score(y, pr))
        accs[name].append(accuracy_score(y, (pr >= 0.5).astype(int)))

# ---------- Report ----------
print("\n===== AUC PER FOLD =====")
print(f"{'model':<20}" + "".join(f"{'fold'+str(i+1):>8}" for i in range(N_FOLDS))
      + f"{'mean':>8}{'std':>8}")
for name, vals in results.items():
    print(f"{name:<20}" + "".join(f"{v:>8.3f}" for v in vals)
          + f"{np.mean(vals):>8.3f}{np.std(vals):>8.3f}")

print("\n===== ACCURACY (mean over folds) =====")
for name, vals in accs.items():
    print(f"{name:<20}{np.mean(vals):.3f}")

print("\n===== FITTED PARAMETERS PER FOLD =====")
print(f"{'fold':<6}" + "".join(f"{n:>10}" for n in NAMES))
for i, p in enumerate(fitted_params, start=1):
    print(f"{i:<6}" + "".join(f"{p[n]:>10.3f}" for n in NAMES))
"""Analysis for the 5-minute blitz dataset (clean_blitz_5min.csv).

Produces results.json and figures in ./figures.
"""
import json
import os
import sys

import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

CSV = sys.argv[1] if len(sys.argv) > 1 else "data/clean_blitz_5min.csv"
FIG = "figures"
os.makedirs(FIG, exist_ok=True)
rng = np.random.default_rng(42)

df = pd.read_csv(CSV)
df["dt"] = pd.to_datetime(
    df["date"] + " " + df["end_time_utc"].str.slice(0, 8).str.strip().str.zfill(8),
    format="%Y-%m-%d %H:%M:%S", errors="coerce")
assert df["dt"].notna().all(), "timestamp parse failed"
df = df.sort_values("dt").reset_index(drop=True)
df["era"] = np.where(df["date"].str.startswith("2021"), "2021",
                     np.where(df["date"].str.startswith("2026"), "2026", "other"))
df = df[df.era.isin(["2021", "2026"])].reset_index(drop=True)  # 2023/2025 excluded (8 games)
df["diff"] = df["score"] - df["expected_score"]
res = {"games": int(len(df)), "era_counts": df["era"].value_counts().to_dict()}


def boot_ci(x, n=5000):
    x = np.asarray(x)
    means = rng.choice(x, size=(n, len(x)), replace=True).mean(axis=1)
    return [float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))]


# 1) Actual vs expected per era, with bootstrap CI
era_rows = {}
for era in ["2021", "2026"]:
    sub = df[df.era == era]
    era_rows[era] = {
        "n": int(len(sub)),
        "actual": round(sub.score.mean(), 4),
        "expected": round(sub.expected_score.mean(), 4),
        "diff": round(sub["diff"].mean(), 4),
        "diff_ci95": [round(v, 4) for v in boot_ci(sub["diff"])],
        "diff_std": round(sub["diff"].std(), 4),
    }
res["actual_vs_expected"] = era_rows

# 2) Overall difference and era comparison
a, b = df[df.era == "2021"]["diff"], df[df.era == "2026"]["diff"]
t = stats.ttest_ind(a, b, equal_var=False)
u = stats.mannwhitneyu(a, b, alternative="two-sided")
res["era_comparison"] = {
    "welch_t_p": float(round(t.pvalue, 4)),
    "mannwhitney_p": float(round(u.pvalue, 4)),
    "mean_diff_2021_minus_2026": round(a.mean() - b.mean(), 4),
}
res["overall_diff_vs_zero_p"] = float(round(stats.ttest_1samp(df["diff"], 0).pvalue, 6))

# 3) Rating-gap bands (how well the Elo expectation fits by opponent strength)
bins = [-1000, -150, -50, 50, 150, 1000]
labels = ["much_weaker_opp", "weaker_opp", "similar", "stronger_opp", "much_stronger_opp"]
df["gap_band"] = pd.cut(df["elo_diff"], bins=bins, labels=labels, right=False)
gb = df.groupby("gap_band", observed=True).agg(
    n=("score", "size"), actual=("score", "mean"),
    expected=("expected_score", "mean"), diff=("diff", "mean"))
res["rating_gap_bands"] = {k: {c: round(float(v), 4) for c, v in r.items()}
                           for k, r in gb.round(4).to_dict("index").items()}

# 4) Termination (normalised), by era
def term_cat(t):
    if "drawn" in t or "Game drawn" in t:
        return "draw"
    if "checkmate" in t:
        return "checkmate"
    if "resignation" in t:
        return "resignation"
    if "on time" in t:
        return "time"
    return "other"

df["termination"] = df["termination"].fillna("")
df["term_cat"] = df["termination"].map(term_cat)
df["won"] = df["score"].map({1.0: "win", 0.0: "loss", 0.5: "draw"})
term_tab = pd.crosstab([df["era"], df["term_cat"]], df["won"])
res["termination_by_era"] = {f"{e}|{c}": {k: int(v) for k, v in row.items()}
                             for (e, c), row in term_tab.iterrows()}

# 5) Game length (plies) by era and by result
res["plies_median"] = {e: float(v) for e, v in df.groupby("era").plies.median().items()}
res["plies_by_result_median"] = {r: float(v) for r, v in df.groupby("won").plies.median().items()}

# 6) Openings: first 4 plies, enough games only
op = df.groupby(["era", "opening_first4"]).agg(
    n=("score", "size"), actual=("score", "mean"), expected=("expected_score", "mean"))
op["diff"] = op["actual"] - op["expected"]
op = op[op.n >= 15].sort_values("n", ascending=False)
res["openings_min15"] = [
    {"era": e, "opening": o, "n": int(r.n), "actual": round(r.actual, 3),
     "expected": round(r.expected, 3), "diff": round(r["diff"], 3)}
    for (e, o), r in op.iterrows()]
top = (df.groupby("opening_first4").size().sort_values(ascending=False).head(10))
res["top_openings_overall"] = {k: int(v) for k, v in top.items()}

# 7) Streaks: does the previous game's result predict the next one? (within era)
streak_rows = {}
for era in ["2021", "2026"]:
    s = df[df.era == era].reset_index(drop=True)
    prev = s["score"].shift(1)
    nxt = s["score"]
    after_loss = nxt[prev == 0.0]
    after_win = nxt[prev == 1.0]
    streak_rows[era] = {
        "win_rate_after_loss": round(after_loss.mean(), 4),
        "n_after_loss": int(len(after_loss)),
        "win_rate_after_win": round(after_win.mean(), 4),
        "n_after_win": int(len(after_win)),
        "fisher_p": round(stats.fisher_exact(
            [[int((after_loss == 1).sum()), int((after_loss == 0).sum())],
             [int((after_win == 1).sum()), int((after_win == 0).sum())]])[1], 4),
    }
res["streaks"] = streak_rows

# 8) Figures
fig, ax = plt.subplots(figsize=(8, 4.5))
for era, color in [("2021", "#4C72B0"), ("2026", "#DD8452")]:
    sub = df[df.era == era]
    ax.hist(sub["diff"], bins=40, alpha=0.6, label=f"{era} (n={len(sub)})", color=color)
ax.axvline(0, color="black", lw=1)
ax.set_title("Actual score − expected score (per game)")
ax.set_xlabel("actual − expected")
ax.legend()
fig.tight_layout()
fig.savefig(f"{FIG}/score_minus_expected_hist.png", dpi=150)

fig, ax = plt.subplots(figsize=(8, 4.5))
ax.bar(["much weaker", "weaker", "similar", "stronger", "much stronger"], gb["diff"], color="#55A868")
ax.axhline(0, color="black", lw=1)
ax.set_title("Mean deviation by rating-gap band (actual − expected)")
ax.set_ylabel("mean actual − expected")
plt.xticks(rotation=20)
fig.tight_layout()
fig.savefig(f"{FIG}/diff_by_rating_gap.png", dpi=150)



with open("results/results.json", "w", encoding="utf-8") as fh:
    json.dump(res, fh, indent=2, ensure_ascii=False, default=str)
print(json.dumps(res, indent=2, ensure_ascii=False, default=str))

# 9) Explanatory figure: per-game deviation, rolling mean and per-era summary with CI
fig = plt.figure(figsize=(13, 8))
gs = fig.add_gridspec(2, 2, height_ratios=[1, 1.1])

ax0 = fig.add_subplot(gs[0, 0])
eras = ["2021", "2026"]
act = [df[df.era == e].score.mean() for e in eras]
exp_ = [df[df.era == e].expected_score.mean() for e in eras]
x = np.arange(len(eras))
ax0.bar(x - 0.18, act, 0.36, label="Actual score", color="#4C72B0")
ax0.bar(x + 0.18, exp_, 0.36, label="Expected score (Elo)", color="#BBBBBB")
for i, e in enumerate(eras):
    ax0.text(i - 0.18, act[i] + 0.01, f"{act[i]:.3f}", ha="center", fontsize=9)
    ax0.text(i + 0.18, exp_[i] + 0.01, f"{exp_[i]:.3f}", ha="center", fontsize=9)
ax0.set_xticks(x, eras)
ax0.set_ylim(0, 0.7)
ax0.set_title("Actual vs expected score by period")
ax0.legend(loc="upper right", fontsize=8)

ax1 = fig.add_subplot(gs[0, 1])
ci_vals = [res["actual_vs_expected"][e]["diff"] for e in eras]
ci_lo = [res["actual_vs_expected"][e]["diff_ci95"][0] for e in eras]
ci_hi = [res["actual_vs_expected"][e]["diff_ci95"][1] for e in eras]
err = [[v - lo for v, lo in zip(ci_vals, ci_lo)], [hi - v for v, hi in zip(ci_vals, ci_hi)]]
ax1.bar(x, ci_vals, 0.5, color="#55A868")
ax1.errorbar(x, ci_vals, yerr=err, fmt="none", ecolor="black", capsize=6)
ax1.axhline(0, color="black", lw=1)
for i, v in enumerate(ci_vals):
    ax1.text(i + 0.06, v, f"+{v:.3f}", ha="left", va="center", fontsize=9)
ax1.set_xticks(x, eras)
ax1.set_ylim(-0.02, 0.16)
ax1.set_title("Excess over expectation (95% confidence interval)")
ax1.set_ylabel("actual − expected")

for j, era in enumerate(eras):
    ax = fig.add_subplot(gs[1, j])
    sub = df[df.era == era].reset_index(drop=True)
    roll = sub["diff"].rolling(100, min_periods=30).mean()
    ax.plot(range(len(roll)), roll.values, color="#4C72B0", lw=2, label="100-game moving average")
    ax.axhline(0, color="black", lw=1, label="0 = exactly as expected")
    ax.fill_between(range(len(roll)), 0, roll.values, where=roll.values >= 0, color="#55A868", alpha=0.15)
    ax.fill_between(range(len(roll)), 0, roll.values, where=roll.values < 0, color="#C44E52", alpha=0.15)
    ax.set_ylim(-0.25, 0.35)
    ax.set_title(f"{era}: deviation by game order (n={len(sub)})")
    ax.set_xlabel("game order (chronological)")
    ax.set_ylabel("average deviation")
    ax.legend(loc="lower right", fontsize=8)

fig.suptitle("Green: above expectation, red: below. Each point is the average deviation over the last 100 games.", fontsize=10)
fig.tight_layout(rect=[0, 0, 1, 0.96])
fig.savefig(f"{FIG}/rolling_diff_explained.png", dpi=150)

# 10) Hypotheses: explicit verdicts stored in results.json
with open("results/results.json", encoding="utf-8") as fh:
    res = json.load(fh)
strong = df[df.gap_band == "stronger_opp"]["diff"]
strong_ci = boot_ci(strong) if len(strong) > 0 else [None, None]
avg = res["actual_vs_expected"]
h1_ok = all(avg[e]["diff_ci95"][0] > 0 for e in ["2021", "2026"])
h2_ok = res["era_comparison"]["welch_t_p"] < 0.05
h3_ok = strong_ci[1] is not None and strong_ci[1] < 0
res["hypotheses"] = {
    "H1_above_expectation_in_both_eras": {
        "verdict": "supported" if h1_ok else "not supported",
        "detail": "the lower bound of the 95% CI is above 0 in both periods"},
    "H2_era_difference": {
        "verdict": "supported" if h2_ok else "not supported",
        "detail": f"Welch p = {res['era_comparison']['welch_t_p']}"},
    "H3_underperformance_vs_stronger_opponents": {
        "verdict": "supported" if h3_ok else "not supported",
        "detail": f"stronger-opponent band, mean deviation {round(float(strong.mean()), 4)}, 95% CI {[round(v, 4) for v in strong_ci]}, n={len(strong)}"},
}
with open("results/results.json", "w", encoding="utf-8") as fh:
    json.dump(res, fh, indent=2, ensure_ascii=False, default=str)

# 11) Rating over time, per era
fig, axes = plt.subplots(1, 2, figsize=(12, 4.2))
for ax, era in zip(axes, ["2021", "2026"]):
    sub = df[df.era == era].reset_index(drop=True)
    ax.plot(range(len(sub)), sub["my_elo"], color="#4C72B0", lw=1.5)
    ax.set_title(f"{era}: my own rating by game order (n={len(sub)})")
    ax.set_xlabel("game order")
    ax.set_ylabel("rating")
    ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(f"{FIG}/rating_over_time.png", dpi=150)

# 12) Color and time-of-day effects
df["hour"] = df["dt"].dt.hour
df["time_of_day"] = pd.cut(df["hour"], bins=[-1, 5, 11, 17, 23],
                           labels=["night", "morning", "afternoon", "evening"])
color_tab = df.groupby("my_color").agg(
    n=("score", "size"), actual=("score", "mean"), expected=("expected_score", "mean"))
color_tab["diff"] = color_tab["actual"] - color_tab["expected"]
tod_tab = df.groupby("time_of_day", observed=True).agg(
    n=("score", "size"), actual=("score", "mean"), expected=("expected_score", "mean"))
tod_tab["diff"] = tod_tab["actual"] - tod_tab["expected"]
res["color_effect"] = {k: {c: round(float(v), 4) for c, v in r.items()}
                       for k, r in color_tab.round(4).to_dict("index").items()}
res["time_of_day_effect"] = {str(k): {c: round(float(v), 4) for c, v in r.items()}
                             for k, r in tod_tab.round(4).to_dict("index").items()}

# 13) Predictive model: can pre-game information predict a win?
# Target: win (score == 1). Draws count as "not win".
# Features are known BEFORE the game starts (ratings, colour, hour). Plies/termination are NOT used
# because they only exist after the game ends (that would be data leakage).
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, log_loss

model_df = df.copy()
model_df["win"] = (model_df["score"] == 1.0).astype(int)
model_df["is_white"] = (model_df["my_color"] == "white").astype(int)
features = ["elo_diff", "my_elo", "is_white", "hour"]

# Time-ordered split: first 70% of games for training, last 30% for testing.
cut = int(len(model_df) * 0.7)
train, test = model_df.iloc[:cut], model_df.iloc[cut:]
y_tr, y_te = train["win"].values, test["win"].values

results_model = {"train_n": int(len(train)), "test_n": int(len(test)),
                 "test_win_rate": round(float(y_te.mean()), 4),
                 "train_end_date": str(train["date"].iloc[-1]),
                 "test_start_date": str(test["date"].iloc[0]),
                 "test_era_counts": test["era"].value_counts().to_dict()}

# Baseline A: always predict the training win rate
p_const = np.full(len(test), y_tr.mean())
results_model["baseline_constant"] = {
    "accuracy": round(accuracy_score(y_te, (p_const >= 0.5).astype(int)), 4),
    "log_loss": round(log_loss(y_te, p_const), 4)}

# Baseline B: Elo expected score as the win probability (rating-only model)
p_elo = np.clip(test["expected_score"].values, 1e-6, 1 - 1e-6)
results_model["baseline_elo_expected"] = {
    "accuracy": round(accuracy_score(y_te, (p_elo >= 0.5).astype(int)), 4),
    "log_loss": round(log_loss(y_te, p_elo), 4)}

# Baseline C (fair comparison): logistic regression with rating difference only
lr_elo = LogisticRegression(max_iter=1000)
lr_elo.fit(train[["elo_diff"]], y_tr)
p_lr_elo = lr_elo.predict_proba(test[["elo_diff"]])[:, 1]
results_model["baseline_logreg_elo_only"] = {
    "accuracy": round(accuracy_score(y_te, (p_lr_elo >= 0.5).astype(int)), 4),
    "log_loss": round(log_loss(y_te, p_lr_elo), 4)}

# Model 1: logistic regression
lr = LogisticRegression(max_iter=1000)
lr.fit(train[features], y_tr)
p_lr = lr.predict_proba(test[features])[:, 1]
results_model["logistic_regression"] = {
    "accuracy": round(accuracy_score(y_te, (p_lr >= 0.5).astype(int)), 4),
    "log_loss": round(log_loss(y_te, p_lr), 4),
    "coefficients": {f: round(float(c), 4) for f, c in zip(features, lr.coef_[0])}}

# Model 2: random forest (shallow, to limit overfitting)
rf = RandomForestClassifier(n_estimators=300, max_depth=5, min_samples_leaf=20, random_state=42)
rf.fit(train[features], y_tr)
p_rf = rf.predict_proba(test[features])[:, 1]
results_model["random_forest"] = {
    "accuracy": round(accuracy_score(y_te, (p_rf >= 0.5).astype(int)), 4),
    "log_loss": round(log_loss(y_te, p_rf), 4),
    "feature_importance": {f: round(float(v), 4) for f, v in zip(features, rf.feature_importances_)}}

res["predictive_model"] = results_model

with open("results/results.json", "w", encoding="utf-8") as fh:
    json.dump(res, fh, indent=2, ensure_ascii=False, default=str)

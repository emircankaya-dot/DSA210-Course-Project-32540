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
df["dt"] = pd.to_datetime(df["date"] + " " + df["end_time_utc"].str.slice(0, 8),
                          errors="coerce")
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
ax.set_title("Gerçek skor − beklenen skor (maç başına)")
ax.set_xlabel("fark")
ax.legend()
fig.tight_layout()
fig.savefig(f"{FIG}/score_minus_expected_hist.png", dpi=150)

fig, ax = plt.subplots(figsize=(8, 4.5))
ax.bar(gb.index.astype(str), gb["diff"], color="#55A868")
ax.axhline(0, color="black", lw=1)
ax.set_title("Rating farkı bandına göre ortalama (gerçek − beklenen)")
ax.set_ylabel("fark")
plt.xticks(rotation=20)
fig.tight_layout()
fig.savefig(f"{FIG}/diff_by_rating_gap.png", dpi=150)

fig, ax = plt.subplots(figsize=(9, 4.5))
rolling = df.set_index("dt")["diff"].rolling(100, min_periods=30).mean()
ax.plot(rolling.index, rolling.values, color="#4C72B0")
ax.axhline(0, color="black", lw=1)
ax.set_title("Hareketli ortalama (100 maç): gerçek − beklenen")
fig.autofmt_xdate()
fig.tight_layout()
fig.savefig(f"{FIG}/rolling_diff.png", dpi=150)


with open("results/results.json", "w", encoding="utf-8") as fh:
    json.dump(res, fh, indent=2, ensure_ascii=False, default=str)
print(json.dumps(res, indent=2, ensure_ascii=False, default=str))

# Do I play above my rating in blitz? A 2021 vs 2026 comparison

For a while I've been wondering whether my chess rating actually reflects the level I play at. This project is my attempt to measure that using my own 5-minute blitz games.

## At a glance

- **Question:** Do I score above what my rating predicts, and did that change between 2021 and 2026?
- **Main finding:** Yes, in both periods I scored above expectation (2021: +0.074, 2026: +0.060). The difference between the two periods is not statistically significant (p ≈ 0.60).
- **The most interesting part:** Against stronger opponents I score well below expectation (−0.195).

![Period summary and deviation by game order](figures/rolling_diff_explained.png)

## Hypotheses and results

| No. | Hypothesis | Result |
|---|---|---|
| H1 | I score above expectation in both periods | Supported (the lower bound of the 95% CI is above 0 in both periods) |
| H2 | The excess over expectation changed between 2021 and 2026 | Not supported (Welch p = 0.60) |
| H3 | I score below expectation against stronger opponents | Supported (95% CI [−0.255; −0.129], n = 152) |
| H4 | Adding colour, time of day and my own rating to the rating difference improves prediction | Not supported (rating difference alone is the best model, see "Prediction model") |

The full output for each hypothesis is stored under `hypotheses` in `results/results.json`.

## Data

All the data comes from my own Chess.com game history. I exported the games as PGN, merged two files, and removed duplicates.

For the analysis I kept only 5-minute (300 second) Live Chess games. I removed aborted games, correspondence games, and bot games. Aborted games were removed because their rating changes don't reflect real strength.

In the end, 1,359 games remained: 932 from 2021 (June–December) and 427 from 2026 (March–December). There were only 8 games in 2023 and 2025, so I left them out of the analysis.

Some of this data also comes from games I played between classes, in those random gaps where there was nothing better to do. Chess is basically the official hobby of the break between lectures.

I didn't keep opponents' usernames in the repo. I replaced them with codes like `opp_001`. The expected score for each game was calculated from the two ratings at the time of the game using the Elo formula: `1 / (1 + 10^((opponent − me) / 400))`.

## Findings

### How far above expectation am I?

| Period | Games | Actual score | Expected score | Difference | 95% confidence interval |
|---|---|---|---|---|---|
| 2021 | 932 | 0.581 | 0.507 | +0.074 | [+0.045; +0.102] |
| 2026 | 427 | 0.566 | 0.506 | +0.060 | [+0.017; +0.101] |

In both periods the confidence interval stays above zero, so this difference is unlikely to be random noise.

### Did anything change between the two periods?

The gap shrank a little from 2021 to 2026 (0.074 down to 0.060). That's a small change, though. Welch's t-test gives p = 0.60 and the Mann-Whitney test gives p = 0.61. So from this data I can't say I improved or got worse.

### How did my rating change over time?

![My rating by game order](figures/rating_over_time.png)

In 2021 my rating starts at 634, drops very fast in the first games down to 242, then climbs gradually up to 732. It finishes around 635.

In 2026 it starts at 585, falls to 406 around game 30, then recovers and reaches about 675 around game 350. In the final games it drops again to about 534.

Early rating changes are very volatile in both periods. The single-game jump to 702 at the start of 2026 is an example. That's why I'm careful about interpreting the first few games in the expected-score analysis.

### How does it change with opponent strength?

![Deviation by rating-gap band](figures/diff_by_rating_gap.png)

| Rating gap (opponent − me) | Games | Actual | Expected | Difference |
|---|---|---|---|---|
| Much weaker opponent (< −150) | 22 | 1.000 | 0.777 | +0.223 |
| Weaker opponent (−150 … −50) | 187 | 0.866 | 0.616 | +0.250 |
| Similar (−50 … +50) | 986 | 0.574 | 0.501 | +0.073 |
| Stronger opponent (+50 … +150) | 152 | 0.194 | 0.389 | −0.195 |
| Much stronger opponent (> +150) | 12 | 0.250 | 0.222 | +0.028 |

This table is the part that makes me think the most. I beat weaker players by far more than expected, but against players 50–150 points above me, I score well below expectation. The reason could be that my rating doesn't fit this level well, or that my style changes in blitz against stronger players. I can't settle that with this data.

![Distribution of actual minus expected score](figures/score_minus_expected_hist.png)

### Colour and time of day

I score noticeably better with the white pieces:

| Colour | Games | Actual | Expected | Difference |
|---|---|---|---|---|
| White | 675 | 0.603 | 0.510 | +0.093 |
| Black | 684 | 0.549 | 0.502 | +0.047 |

By time of day, I'm above expectation in every slot. Morning (+0.093) and evening (+0.071) have the biggest gaps, and afternoon (+0.046) the smallest. The night slot has only 65 games, so I don't interpret it.

### Deviation by game order

The two bottom charts in the explanatory figure show the average deviation over the last 100 games at each point. A line above zero means that, over the last 100 games, I was above expectation. Below zero means below.

- **2021:** The line starts near zero and mostly stays above it. Around game 440 it dips to just below zero, then climbs to about 0.17 around game 780 and finishes near 0.10.
- **2026:** At the start the line is clearly below zero (lowest about −0.10, around games 30–70). It crosses zero around game 95, reaches about 0.16 around game 300, then falls back toward zero by the end.

So in 2026 there's a long stretch where I was above expectation, but the advantage nearly disappears in the last games. I can't call that a decline. The last stretch has fewer games and more variance.

### How games end

- Most of the games I win end by resignation (2021: 275) or checkmate (2021: 132).
- Most of the games I lose end by checkmate (2021: 252).
- Games I win on time: 106 in 2021, 36 in 2026. Games I lose on time dropped from 38 to 24.
- Draws: 56 in 2021, 24 in 2026.

### Openings

My most played openings (first four moves):
- `e4 d5 exd5 Qxd5` (Scandinavian): 105 games
- `d4 d5 Nf3 Nc6`: 87 games
- `e4 e5 Nf3 d6`: 61 games

I score above expectation in most of them. For example, `d4 d5 Nf3 Nc6` in 2021 gives an actual score of 0.690 against an expected 0.504. But the samples are small (15–96 games) and I compared many openings, so I don't treat these as firm conclusions. They're just a hint.

### Is there a streak effect?

After losing the previous game, my win rate in 2021 was 0.601, versus 0.567 after a win. In 2026 those numbers are 0.544 and 0.592. The difference is small and not significant (p = 0.31–0.34). So I have no evidence for "I bounce back after a loss" or "I get complacent after a win".

## Prediction model

Like my friend's project, I added a prediction model. The goal was to see whether I can predict a win using only what's known before the game starts.

- **Target:** Win (a draw counts as "not a win").
- **Features:** Rating difference, my own rating, colour, and hour. I deliberately left out things only known after the game ends (number of moves, how it ended), since those would be data leakage.
- **Split:** By time. The first 70% (951 games) is for training, the last 30% (408 games, all from 2026) is for testing. I didn't split randomly, because predicting the future from the past is a more realistic test.

| Model | Accuracy | Log loss |
|---|---|---|
| Constant guess (training win rate) | 0.547 | 0.689 |
| Elo expected score | 0.794 | 0.634 |
| Logistic regression, rating difference only | 0.802 | 0.553 |
| Logistic regression, all features | 0.770 | 0.554 |
| Random forest, all features | 0.784 | 0.551 |

Conclusion: rating difference alone carries almost all the useful information. Adding colour, time and my own rating doesn't meaningfully improve accuracy or log loss. In the random forest, rating difference is by far the most important feature (0.79), followed by my own rating (0.14), while colour and hour add very little.

A note: the Elo expected score counts a draw as half a point, so it isn't exactly a win probability. That makes its log loss a slightly unfair comparison. The fair one is logistic regression on rating difference alone.

## Limitations

- There are no games at all in 2022 and 2024, and only a few in 2023 and 2025. So this isn't a continuous 5-year measurement, it's a comparison of two separate periods.
- The PGN files don't include per-move clock times, so I couldn't analyse time management.
- I don't fully know how stable my rating is at this level. The very volatile rating values early in each period may also affect the expected scores.
- Games aren't completely independent of each other, so the confidence intervals may be a bit too narrow.
- The opening results rest on small samples and many comparisons, so they're exploratory only.
- The prediction model is trained mostly on 2021 data and tested on 2026 data. That makes the test a cross-period generalisation check, which makes the task harder.

## Data dictionary

Each row of `data/clean_blitz_5min.csv` is one game, seen from my point of view:

| Column | Meaning |
|---|---|
| `date` | Date the game was played (YYYY-MM-DD) |
| `end_time_utc` | Time the game ended (UTC) |
| `my_color` | `white` or `black` |
| `opponent_id` | Anonymous opponent code (`opp_001` …) |
| `my_elo` | My rating at the start of the game |
| `opp_elo` | Opponent's rating at the start of the game |
| `elo_diff` | `opp_elo − my_elo` |
| `expected_score` | Elo expected score: `1 / (1 + 10^((opp_elo − my_elo) / 400))` |
| `score` | Actual result for me: 1 = win, 0.5 = draw, 0 = loss |
| `termination` | How the game ended (checkmate, resignation, time, draw type) |
| `plies` | Number of half-moves in the game |
| `opening_first4` | First four half-moves in SAN, used to group openings |

## Privacy and ethics

The data is my own Chess.com game history, so it is personal data that I'm allowed to use. Before publishing I did three things:

- Replaced every opponent's username with an anonymous code.
- Removed usernames from the termination text as well.
- Kept the raw PGN files out of the repository.

The repository only contains anonymised data and the code that reproduces the analysis.

## Tests

The data-preparation helpers have small unit tests (Elo expected score, move counting, opening extraction, and time sorting):

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

## Files

```
data/clean_blitz_5min.csv     Anonymised, cleaned data (1,359 games used in the analysis)
build_dataset.py              Converts PGN files to CSV
analyze.py                    Statistics, hypothesis results, prediction model and figures
results/results.json          Numerical results and hypothesis outputs
figures/                      Charts
tests/test_basic.py           Unit tests
requirements.txt              Dependencies (includes scikit-learn)
README.md                     This file
```

## How to run

```bash
pip install -r requirements.txt
python3 build_dataset.py data/clean_blitz_5min.csv <pgn_file_1> <pgn_file_2> --user <your_chess_com_username>
python3 analyze.py data/clean_blitz_5min.csv
```

The raw PGN files aren't in the repo, because they contain opponents' usernames. You can reproduce the same results from your own Chess.com export.

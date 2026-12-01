# Steam launch analysis

Which of the choices a small studio makes before launch (price, genre, early access, platforms, languages) go with a game being well reviewed on Steam, and how well can they predict it?

Some of them do, but they only predict part of it. Store-page choices explain about a sixth of the variation in a game's share of positive reviews (R² 0.175), and the best model ranks games released in 2024 with a ROC-AUC of 0.707. A warning list made of the quarter of 2024 games with the lowest scores holds a game that wasn't well reviewed 54.5% of the time, against 32.6% for all 2024 games. Early access and in-app purchases go with about 10 to 16 points less chance of being well reviewed, and Steam Cloud, controller support and a Mac version with 7 to 10 points more. The [executive summary](reports/executive_summary.md) has the one-page version.

The project follows PACE (Plan, Analyze, Construct, Execute). Decisions and findings are written up as they happened in [notes.md](notes.md).

## Plan

The stakeholder is a small studio with one or two games behind it, deciding what to make next and how to release it on Steam. The question is which of the things it sets before launch go with a good reception, and whether a model built on them can tell a studio when a plan looks like the games that ended up badly received.

A game counts as well reviewed when at least 80% of its Steam reviews are positive and it has 50 or more of them, which is where Steam starts calling a game "Very Positive". Games with fewer reviews get no label.

### Data

The data is the [Steam Games Dataset](https://huggingface.co/datasets/FronkonGames/steam-games-dataset) by Fronkon Games (MIT licence), built from the Steam store API and Steam Spy. The file used is `games.csv` at revision `e60ecd8`, updated on 28 Nov 2026 and downloaded on 29 Nov 2026. It has 125,855 games, and the newest releases are from early March 2026.

The CSV header has "DiscountDLC count" as one name, so every row has one more field than the header. `build_parquet()` in `src/data.py` splits it before the rows are read. The review counts in the file aren't all from the same day: games released from June 2025 on mostly have very few reviews, so their counts were most likely taken soon after release.

After cleaning there are 115,850 games, and 30,201 of them have 50 or more reviews. 55.2% of those are well reviewed.

### Leakage

Only things a studio sets before launch go into the models. Owners, peak players, playtime, recommendations and the Metacritic and user scores describe how the game did, so they're out. Steam Trading Cards are out too, since Valve only allows them once a game has sold enough (30.3% of labelled games have them against 2.2% of the rest), and so are the DLC count and the current discount. Tags are partly added by players after launch, so they're only used in the EDA.

The store pages, prices, platforms and early access status are as they were in 2026, not at launch. A game that sells has more reason to add a Mac version, languages or controller support later, so some of what goes with good reviews may be a result of doing well. Early access means "still in early access" in this data.

### Ethics

The data has no personal information, only public store pages. Developer names are used to keep each developer's games in one cross-validation fold and to count their earlier releases, and no developer is scored or named as a failure. A model like this favours games that look like past successes, so it would be a poor tool for judging an unusual game, and it shouldn't be used to decide which studios to fund.

## Analyze

| Notebook | What it covers |
| --- | --- |
| [01_initial_exploration](notebooks/01_initial_exploration.ipynb) | The header problem, release dates, review counts, prices, genres and columns from after launch |
| [02_cleaning](notebooks/02_cleaning.ipynb) | `load_games()`, the rows dropped and the leakage list |
| [03_eda](notebooks/03_eda.ipynb) | The well-reviewed rate by year, price, genre, features, languages, month and developer |
| [04_hypothesis_tests](notebooks/04_hypothesis_tests.ipynb) | A t-test and four chi-square tests, with confidence intervals and effect sizes |

`load_games()` drops the 4 games dated after 2 Mar 2026, the 8,423 with no genres, the 8,139 playtests and the 1,566 programs whose genres are all software ones (Blender and Soundpad among them). 83 games with no genres have 50 or more reviews, including Middle-earth: Shadow of Mordor, so the scrape missed some store data.

The well-reviewed rate rises with the release year, from 38.8% for 2014 games to 67.4% for 2024, while the share of games that reach 50 reviews falls from over 90% to 17.9%. MMOs are well reviewed 21.0% of the time and games with in-app purchases 28.2%. Steam Cloud, controller support, Mac and Linux are 9 to 16 points above the games without them, but those games also reach 50 reviews more often, so part of the gap may come from bigger games. Release month, description length and the number of screenshots barely matter.

The hypothesis tests use a significance level of 0.05, or 0.01 each with a Bonferroni correction for five tests. With this many games even a one-point difference is significant, so I set 5 points as the smallest difference a studio would act on.

| Test | Difference (with minus without) | 95% CI | p-value | Effect size |
| --- | --- | --- | --- | --- |
| Welch t-test, early access, positive share | -4.7 points | -5.5 to -4.0 | 5 x 10^-34 | Cohen's d -0.29 |
| Chi-square, free, well reviewed | -8.5 points | -10.2 to -6.8 | 2 x 10^-23 | Cramér's V 0.057 |
| Chi-square, Mac, well reviewed | +9.2 points | 7.9 to 10.4 | 1 x 10^-46 | V 0.083 |
| Chi-square, Linux, well reviewed | +9.2 points | 7.8 to 10.6 | 1 x 10^-35 | V 0.072 |
| Chi-square, in-app purchases, well reviewed | -28.1 points | -30.7 to -25.4 | 2 x 10^-78 | V 0.108 |

Every null hypothesis is rejected, but the effect sizes are small, so no feature on its own says much about a game. The release year changes every difference: the early access gap shrinks from 10.4 points for 2014 to 2018 games to 3.9 points for 2022 to 2024.

![Differences tested, with 95% confidence intervals](reports/figures/test_differences.png)

## Construct

| Notebook | What it covers |
| --- | --- |
| [05_split](notebooks/05_split.ipynb) | Train on games released up to 2023, test on 2024 |
| [06_linear_regression](notebooks/06_linear_regression.ipynb) | OLS on the positive share, with the assumption checks |
| [07_logistic_regression](notebooks/07_logistic_regression.ipynb) | Majority class and logistic regression, odds ratios, which metric matters |
| [08_tree_models](notebooks/08_tree_models.ipynb) | Decision tree, random forest and XGBoost with GridSearchCV, then the one test run |

| | Games | Released | Well reviewed |
| --- | ---: | --- | ---: |
| Train | 25,502 | up to 31 Dec 2023 | 52.8% |
| Test | 3,192 | 2024 | 67.4% |

Games from 2025 on are left out, since most of them had too little time to collect 50 reviews. The features come from `build_features()` in `src/features.py`: price bands, genre, platform and Steam category flags, the mature rating, whether it's the developer's first game, achievements, the log of languages, screenshots and description words, and the release year.

### Linear regression

OLS from statsmodels on the positive share in points, with one dummy per release year, explains 17.5% of the variation. Holding the year and the other features fixed, early access is 4.9 points lower, MMO 4.4 and in-app purchases 4.1, and Steam Cloud (+4.0), Workshop (+3.9), VR only (+4.1), Mac (+3.1) and full controller support (+2.9) are the biggest positives. Free games go from 1.9 points below the rest to 1.3 above games under 5 once the other features are in, so their lower share comes with the kinds of games that are free.

The checks: every VIF is under 3.4, and the year needs dummies because a straight line in the year leaves residuals of up to 6 points by year. Clustering the standard errors by developer changes no conclusion. The residuals aren't normal (skew -0.91, since a share can't go above 100) and their variance isn't equal (Breusch-Pagan p about 10^-199), so the model uses HC3 standard errors. With 25,502 games the intervals still hold, but a prediction for a single game wouldn't.

![Linear regression coefficients with 95% confidence intervals](reports/figures/ols_coefficients.png)

### Classification results

The target is well reviewed or not. Cross-validation (CV) is 5-fold on the training set, with each developer's games kept in the same fold, since two-thirds of the 2024 games are from developers with no game in train. The settings of the tree models were chosen with GridSearchCV on those folds, and XGBoost was picked as the champion on CV ROC-AUC. The test set was used once, after that. Precision, recall and F1 are for the well-reviewed class at a threshold of 0.5.

| Model | CV ROC-AUC | CV precision | CV recall | CV F1 | Test ROC-AUC | Test precision | Test recall | Test F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Majority class | 0.500 | 0.528 | 1.000 | 0.691 | 0.500 | 0.674 | 1.000 | 0.805 |
| Logistic regression | 0.691 | 0.649 | 0.720 | 0.682 | 0.676 | 0.708 | 0.948 | 0.810 |
| Decision tree | 0.665 | 0.633 | 0.680 | 0.656 | 0.656 | 0.712 | 0.867 | 0.782 |
| Random forest | 0.713 | 0.659 | 0.725 | 0.690 | 0.710 | 0.733 | 0.878 | 0.799 |
| XGBoost (champion) | 0.719 | 0.672 | 0.718 | 0.694 | 0.707 | 0.739 | 0.858 | 0.794 |

ROC-AUC is the measure for comparing models. F1 can't be used here, because the majority class wins on it by calling every game well reviewed. For a studio the costly mistake is being told a plan looks fine when it isn't, so precision on the well-reviewed class is the measure that matters at a threshold.

The test set is a single year, so the year can't help to rank inside it. Scored inside single years from 2019 to 2023, XGBoost's CV ROC-AUC is 0.694 to 0.710, in line with 0.707 on test. The random forest is 0.003 ahead on test, which is inside the spread between folds, so the champion stays as chosen. 67.4% of 2024 games are well reviewed against 52.8% in train, so the threshold measures on test aren't comparable with the CV ones.

## Execute

[09_decision](notebooks/09_decision.ipynb) turns the scores into something a studio can use.

The tree models can't follow the rise in the well-reviewed rate into 2024, so XGBoost's probabilities run 1.4 to 8.0 points under the actual rate in every tenth of the scores, while the order is right. The scores are used as a ranking instead: a warning list of the quarter of games with the lowest scores, the plans worth a second look.

On the 2024 games, 54.5% of the 798 games on the warning list weren't well reviewed, against 32.6% of all 2024 games, so a game on the list is 1.7 times as likely to have been badly received. The list holds 41.8% of all the 2024 games that weren't well reviewed. Its games are mostly near misses, with a median positive share of 78.7% against 86.4% for all 2024 games.

![Warning list on the 2024 games](reports/figures/warning_list.png)

What the features mean, in points of the well-reviewed rate. Every train game is given the feature and then not given it, with everything else kept the same, and the average predicted probabilities are compared:

| Feature | XGBoost | Logistic regression |
| --- | ---: | ---: |
| Early access | -12.3 | -11.5 |
| In-app purchases | -9.7 | -16.2 |
| Price 40 and up (against under 5) | -8.0 | -12.7 |
| Free (against under 5) | +2.3 | +4.0 |
| Price 5 to 9.99 (against under 5) | +6.3 | +7.2 |
| Price 10 to 19.99 (against under 5) | +4.2 | +6.0 |
| Linux version | +5.4 | +3.8 |
| Mac version | +7.4 | +7.7 |
| Full controller support | +7.5 | +6.9 |
| Steam Cloud | +10.4 | +10.3 |

These are bigger than the linear regression's coefficients because many games sit near 80% positive, and a small change in the share moves a lot of them across the line. For a studio, my reading is to treat the model as a check and not a forecast: if a plan lands on the warning list, look again at early access, in-app purchases, a price under 5 or over 40, and cloud saves and controller support.

The model is best for adventure (0.724) and action games (0.717) and weakest for RPGs and strategy (0.647 each). Of the 320 games in the top tenth of scores, 27 weren't well reviewed, and 18 of those still had 70% or more positive reviews. It also does better on games with more reviews (0.674 for 50 to 90 reviews, 0.738 for more than 666), since a share from few reviews is noisier.

### Power BI page

![Launch reviews page in Power BI](powerbi/launch_reviews.png)

[launch_reviews.pbip](powerbi/launch_reviews.pbip) is a one-page Power BI report on the 3,192 scored games from 2024. It shows the well-reviewed rate and the predicted rate in each tenth of the scores, the share of the badly received games caught as more of the lowest tenths are added, the well-reviewed rate by price, and the rate with and without each of nine features. The cards match the notebook: 798 games on the warning list, 54.5% of them not well reviewed against 32.6% of all 2024 games.

The price and feature charts are plain rates on the 2024 games, with nothing held fixed, so they don't match the effects table above. Games under 5 were well reviewed 69.6% of the time in 2024 and the 26 games at 40 and up 69.2%, against 55.2% for free games.

### What didn't work

A single decision tree was behind the logistic regression on every measure. Tuning mattered less than the kind of model: within each grid, the best settings were less than 0.004 ahead of the next ones, and the logistic regression's C changed nothing from 0.01 to 10. The year as a straight line didn't fit, because the well-reviewed rate dips in 2014 and then rises, so the logistic model has a flag for games from before 2014 (+0.010 ROC-AUC). The number of languages looked important in the EDA and in XGBoost's permutation importance, but once the other features are fixed it gives no pattern a studio could use.

### Limitations and monitoring

Only games still on the store when the data was collected are in it, and only games with 50 or more reviews have a label, 17.9% of 2024 releases. The model says nothing about whether a game gets noticed at all, which is the bigger problem for most small studios. Reviews stand in for reception and say nothing about sales. Everything here is an association: budget, team size, marketing and how good the game is aren't in the data.

The well-reviewed rate has risen every year since 2014, so the model needs refitting on the latest full year once its games have collected reviews, and the warning list should be checked against the actual reviews of each new year.

## How to run

1. Python 3.11. Install the packages with `pip install -r requirements.txt`.
2. Download `games.csv` from the [Hugging Face dataset page](https://huggingface.co/datasets/FronkonGames/steam-games-dataset) and put it in `data/`. A newer version of the file will give slightly different numbers.
3. Build the parquet file the code reads:

   ```python
   from src.data import build_parquet
   build_parquet()
   ```

4. Run the notebooks in `notebooks/` in order, from 01 to 09. Notebook 08 runs the grid searches and takes the longest. Notebook 09 saves the scored test games to `data/` for Power BI. Figures are saved to `reports/figures/`.
5. For the Power BI page, open `powerbi/launch_reviews.pbip` in Power BI Desktop after notebook 09 has saved `data/scored_test_games.csv` and `data/test_features_long.csv`. The queries read the files by their full path, so change the path in each Source step to your own folder and refresh.

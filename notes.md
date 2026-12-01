# Notes

## Plan, 29 Nov 2026

Stakeholder: a small studio with one or two games behind it, deciding what to make next and how to release it on Steam.

Question: which of the choices the studio makes before launch (price, genre, early access, platforms, languages, achievements, the store page) go with a game being well reviewed, and how well can they predict it?

Target: a game is well reviewed when at least 80% of its reviews are positive and it has 50 or more of them, which is where Steam starts calling a game "Very Positive". Games with fewer reviews get no label.

Data: the Steam Games Dataset by Fronkon Games (MIT licence), games.csv downloaded from Hugging Face on 29 Nov 2026. The file was updated on 28 Nov 2026, but its newest releases are from early March 2026, so the review counts are from about then.

What the data can't say: it only has games that were still on the store when it was collected, and reviews stand in for sales. The store pages are as they were then and not at launch, and nothing in it shows that a choice causes a better reception.

## Initial exploration, 29 Nov 2026

125,855 games and 40 columns once the header is fixed.

1. The header has "DiscountDLC count" as one name, so each row has one field more than the header and pandas shifts the columns by one. `build_parquet()` splits the name into Discount and DLC count. The Hugging Face page says 152,809 games, but the CSV has 125,855, and no AppID appears twice.
2. Releases grow almost every year, from 1,523 in 2014 to 24,973 in 2025. February 2026 is the last full month (1,706 games), with 42 in March, so the data was collected in early March 2026. Three games have dates later in 2026, which must be planned release dates.
3. Most games have very few reviews. 42,899 (34%) have none, the median is 6, and 30,624 (24%) have 50 or more. Those 30,624 are the games with a label.
4. 55.1% of the labelled games are well reviewed, so the two classes are close to even. The median positive share is 82.0% and the lowest is 7.1%.
5. The share of games that reach 50 reviews falls with each release year, from 89.8% of 2014 games to 16.0% in 2024 and 6.1% in 2025. The well-reviewed rate goes the other way, from 38.8% in 2014 to 67.3% in 2024. Part of that is time, since an old game has had years to collect reviews, and a 2025 game that already has 50 is probably selling well. So a time split will have a higher well-reviewed rate in test than in train, and 2025 and 2026 games shouldn't be in it.
6. 21.2% of games are free, the median price is 2.39 and 90% cost 9.99 or less. A few cost 999 (business software and a VR experience), so price needs a cap or bands.
7. 11,572 games have Early Access in their genres. Of the labelled ones, 44.0% are well reviewed against 56.0% of the rest. That's the first difference to test in step 4.
8. Every game runs on Windows, 17.3% on Mac and 12.8% on Linux. Indie is on 82,884 games, so on its own it says little, and Casual, Action and Adventure come after it.
9. Tags are missing for 44.6% of the games under 50 reviews and for one game with 50 or more. That fits players adding tags after launch, and it's a reason to keep them out of the models.
10. Several columns only exist after launch or are empty: the estimated owners in bands (24,579 at "0 - 0"), peak players, playtime, recommendations and Metacritic (4,258 games have a score). Movies is empty in every row and Score rank has 40 values.
11. 8,139 names contain "playtest" and none of them has a review. 8,282 games have neither genres nor a description, and almost no reviews (the most is 139). The 50-review rule drops both groups anyway.
12. The developers with the most games are EroticGamesClub (232) and the interactive fiction label Choice of Games (180), with Hosted Games (119) further down. A developer's earlier releases are planned as a feature, so these large catalogues need a look in the cleaning step.

## Cleaning, 29 Nov 2026

`load_games()` in src/data.py returns 115,850 games and 53 columns. 30,201 of them have 50 or more reviews and get a label, and 55.2% of those are well reviewed.

Rows dropped (the groups overlap, and 10,005 rows go in total):

1. 4 games dated after 2 Mar 2026, the last day with more than one release. These are planned dates, the latest being 1 Dec 2026.
2. 8,423 games with no genres. Most of them have no store page at all, but 83 have 50 or more reviews and some are big: Middle-earth: Shadow of Mordor has 83,849 positive reviews, and Oblivion is there too. The scrape missed their store data, and without genres there's nothing to describe them with, so the 83 are lost from the labelled games.
3. 8,139 playtests, none of them with a review.
4. 1,566 programs, where every genre is a software one (Utilities, Video Production, Animation & Modeling and so on) and none is a game genre. 340 of them have 50 or more reviews, Soundpad, Blender, Source Filmmaker and Godot among them. The question is about games.

Columns:

5. Flags for 12 genres (Indie and Early Access included) and for 11 categories: single-player, multi-player, co-op, PvP, Steam Cloud, full and partial controller support, leaderboards, Workshop, in-app purchases and VR only.
6. Languages and full audio languages are counts. The list is stored as text, and one language is written as K'iche' without its opening quote, which stops the text being read as a Python list, so the count is the number of commas plus one. One game has "Hungarian,Polish" as a single entry, and the comma count gets that right as two languages.
7. `self_published` is True when a developer is also a publisher. That's 75.8% of all games and 63.9% of the labelled ones.
8. `developer_games_before` counts the same developer's games released on an earlier day, so two games out on the same day don't count each other. Choice of Games released two Heroes Rise games on 17 Jun 2014, and both get 0. It matches on the full developer text, since names like "KOEI TECMO GAMES CO., LTD." have commas in them, and games with no developer get 0. For labelled games the median is 0, the mean 2.2 and the highest 166.
9. `screenshots` and `about_words` (the words in About the game) describe the store page. The medians are 7 screenshots and 177 words.
10. Genres, categories and tags also stay as text for the EDA. `positive_share` is empty for games with no reviews, and `well_reviewed` is empty for unlabelled games.

Leakage list, meaning columns that are only known after launch or have changed since:

11. Left out because they describe how the game did: estimated owners, peak players, playtime, recommendations, the Metacritic and user scores, score rank and the reviews text.
12. Steam Trading Cards. 30.3% of labelled games have them against 2.2% of the rest. Valve only allows cards once a game has sold enough, so the flag says the game sold. Left out.
13. DLC count. 32.7% of labelled games have DLC against 8.4% of the rest, and most DLC comes after a game has done well. Discount is the discount on the day the data was collected (32.4% of games were on sale). Both left out.
14. Family Sharing is on 78.4% of games, so it barely separates them. Left out.
15. Tags. Players add them, and they're missing for 44.6% of games under 50 reviews. Kept for the EDA only.
16. Kept, with a warning: price, achievements, screenshots, the description, languages, platforms and genres are as they were in March 2026, not at launch. A studio can change any of them later, and a game that sells has more reason to add languages and Mac or Linux versions. Early Access is also the status on that day, so a game that has left early access counts as a full release. The test in step 4 therefore compares games still in early access with the rest.

## EDA, 29 Nov 2026

The charts are in notebooks/03_eda.ipynb and reports/figures. Rates are for the 30,201 labelled games, where 55.2% are well reviewed.

1. Releases went from 1,487 in 2014 to 21,462 in 2025, but the number of games reaching 50 reviews stayed between about 2,400 and 3,200 a year from 2016 to 2024. From 2011 to 2014 over 90% of games got there, and by 2024 it was 17.9%.
2. The well-reviewed rate went the other way, from 38.8% for 2014 games to 67.4% for 2024. The games that reach 50 reviews are a smaller and better group every year. So the release year goes into the models, the test set will have a higher rate than train, and 2025 games (7.0% reached 50) stay out of the split as planned.
3. Review counts run from one to 8.8 million (Counter-Strike 2), and the median positive share is 82.1%, just above the 80% line. That's why the classes are close to even.
4. Price: the best band is 5 to 9.99 at 63.1%. Free games are at 47.9% and the 106 games at 40 or more at 44.3%, with under 5 at 52.9% in between.
5. Genre: massively multiplayer is far below everything else at 21.0%. Early access (43.9%), free to play, sports, racing, strategy and simulation are all under 50%, and only casual (58.8%), adventure and indie are above the overall rate.
6. The yes or no features with the biggest gaps are in-app purchases (28.2% against 56.3%) and single-player (games without it are at 32.2%). Steam Cloud, full controller support, Linux and Mac are 9 to 16 points above the games without them, and games without English are at 65.6%, about 11 points above the rest.
7. Several of those features also change which games reach 50 reviews. 42.9% of Steam Cloud games and 39.4% of Mac games get there, against 20% to 23% without, so some of their higher rate may come from bigger or more polished games. That's a reason to read the step 4 tests and the step 6 coefficients as associations only. Self-published games reach 50 reviews less often (22.0% against 38.8%) but do a little better once they do (56.9% against 52.4%).
8. The rate rises slowly with the number of languages (53.4% for one or none up to 64.6% for 20 or more) and is higher once there are any achievements (46.6% with none, 56% to 59% with some). The description length, the number of screenshots and the release month barely matter.
9. A developer's second game does better than a first, 57.3% against 54.0%, but the rate doesn't keep rising with more games, and 59% of labelled games are a developer's first. Developers with many labelled games range from 0% (Ripknot Systems, 45 games) to 81.2% (Kairosoft, 48), so the developer matters, but the count of earlier games only picks up part of it.
10. Outliers: 240 games have 100,000 reviews or more and 83.3% are well reviewed. A few big games carry an old date, such as Counter-Strike 2, which is dated 2012 like the game it replaced. Price needs a cap or bands because of games like the five at 199.99 with 51 to 66 reviews each.
11. Tags (not used in the models): survival, crafting, open world and PvP sit at 42% to 46%, and tags about tone and art style (emotional, romance, hand-drawn, cute, visual novel) at 73% to 79%.

## Hypothesis tests, 30 Nov 2026

notebooks/04_hypothesis_tests.ipynb, on the 30,201 labelled games. The significance level is 0.05, or 0.01 per test with a Bonferroni correction for five tests. I take 5 percentage points as the smallest difference a studio would act on.

| Test | H0 | Difference (with minus without) | 95% CI | p-value | Effect size |
| --- | --- | --- | --- | --- | --- |
| Welch t-test, early access | Same mean positive share | -4.7 points (74.2% vs 78.9%) | -5.5 to -4.0 | 5 x 10^-34 | Cohen's d -0.29 |
| Chi-square, free | Well reviewed is independent of free | -8.5 points (47.9% vs 56.3%) | -10.2 to -6.8 | 2 x 10^-23 | Cramér's V 0.057 |
| Chi-square, Mac | Independent of Mac support | +9.2 points (61.8% vs 52.7%) | 7.9 to 10.4 | 1 x 10^-46 | V 0.083 |
| Chi-square, Linux | Independent of Linux support | +9.2 points (62.7% vs 53.5%) | 7.8 to 10.6 | 1 x 10^-35 | V 0.072 |
| Chi-square, in-app purchases | Independent of in-app purchases | -28.1 points (28.2% vs 56.3%) | -30.7 to -25.4 | 2 x 10^-78 | V 0.108 |

1. Every H0 is rejected, at 0.05 and at 0.01. With groups this big, even a one-point difference would be significant, so the p-values say little about size. The differences and intervals do that.
2. Free, Mac, Linux and in-app purchases are past 5 points. Early access is right at the line on the positive share (4.7 points, 4.0 to 5.5), and further past it on the well-reviewed rate (43.9% against 56.1%), since a lot of games sit near 80% and a small shift moves many of them across.
3. The effect sizes are small: Cohen's d -0.29 for early access and Cramér's V 0.06 to 0.11 for the rest. Each feature on its own explains little of which games do well, even where the gap in the rate is big for a studio.
4. The assumptions hold. The groups are different games, the t-test is Welch's since the variances differ (0.174 and 0.152 standard deviation), the Mann-Whitney test agrees with it (p about 6 x 10^-36), and the smallest expected count in the chi-square tables is 515.
5. Release year changes every difference. The early access gap shrinks from 10.4 points for 2014 to 2018 games to 3.9 for 2022 to 2024. The Mac and Linux gaps are 12 to 18 points inside each year group from 2014 on, bigger than overall, because those versions were more common in the older years when fewer games were well reviewed. Free games fall further behind from 2022 (12.6 points), and in-app purchases are 31 to 38 points behind from 2019.
6. None of this shows cause. Mac and Linux versions may come from studios with more money, and those games also reach 50 reviews more often. The regression in step 6 puts the features and the year in together.

## Split, 30 Nov 2026

`time_split()` in src/data.py, checked in notebooks/05_split.ipynb. Train is the labelled games released up to 31 Dec 2023, test the ones from 2024, and later games are left out.

| | Games | Released | Well reviewed |
| --- | --- | --- | --- |
| Train | 25,502 | 30 Jun 1997 to 31 Dec 2023 | 52.8% |
| Test | 3,192 | 1 Jan 2024 to 31 Dec 2024 | 67.4% |

1. 2024 games had time to collect reviews. 17.9% reached 50 against 20.2% of 2023 games, and every month of 2024 is between 14.9% and 20.0%, so the end of the year isn't short of labels.
2. 2025 can't be used. January to May 2025 games reached 50 reviews 13.5% to 18.3% of the time, then it drops to 1% to 2% from June. A month's difference in release date can't explain that, so the review counts for the later games were most likely taken soon after they came out. The counts in the file aren't all from the same day.
3. Test is 14.6 points more often well reviewed than train, following the rise from 56.9% for 2019 to 63.6% for 2023. A model fitted on train will predict too few well-reviewed games in 2024. ROC-AUC isn't affected, but precision, recall and F1 at a fixed threshold are, so the threshold gets checked again in step 9.
4. The release year is a feature, and 2024 is outside the years in train. A linear model carries the year's trend on into 2024, but a tree treats every game after its last split point the same way and can't follow the trend further. That's something to compare in step 8.
5. 8 test games share a name with a train game. Only one is the same developer (Tank Operations: European Campaign, 2013 and 2024), and the rest are different games with common names, so they stay in.
6. 33.7% of test games are from a developer with a game in train, and they're well reviewed about as often as the rest (66.9% against 67.7%). `developer_games_before` only counts earlier days, so it doesn't see the future.
7. The 2024 mix is different: fewer free games (5.7% against 14.6%), a higher mean price (8.08 against 4.86), more early access (11.2% against 6.4%), more Steam Cloud and controller support, and fewer Mac and Linux versions (17.1% and 11.2% against 29.9% and 20.0%).

## Linear regression, 30 Nov 2026

notebooks/06_linear_regression.ipynb. OLS from statsmodels on the positive share in points (0 to 100) for the 25,502 train games, with the features from `build_features()` in the new src/features.py: price bands with under 5 as the reference, 28 genre, platform and category flags, mature rating, first game, achievements, and the log of languages, screenshots and description words. The year goes in as one dummy per year (2013 and earlier as one group). The test games aren't used.

R² is 0.175 (adjusted 0.173). The features explain about a sixth of the variation in the positive share, so most of how a game is received isn't on its store page.

| Feature | Coefficient (points) | 95% CI | Plain difference on train |
| --- | --- | --- | --- |
| Early access | -4.9 | -5.7 to -4.0 | -6.3 |
| Massively multiplayer | -4.4 | -5.7 to -3.2 | |
| In-app purchases | -4.1 | -5.1 to -3.1 | -7.6 |
| Simulation | -3.5 | -4.0 to -3.1 | |
| English | -2.4 | -3.5 to -1.3 | -2.9 |
| Price 5 to 9.99 (against under 5) | +2.3 | 1.9 to 2.8 | |
| Price 40 and up | -5.4 | -9.5 to -1.3 | |
| Free | +1.3 | 0.5 to 2.2 | -1.9 |
| Mac | +3.1 | 2.6 to 3.6 | +3.8 |
| Linux | +1.7 | 1.2 to 2.2 | +3.8 |
| Full controller support | +2.9 | 2.5 to 3.4 | |
| Steam Workshop | +3.9 | 3.2 to 4.7 | |
| Steam Cloud | +4.0 | 3.6 to 4.4 | +6.3 |
| VR only | +4.1 | 3.2 to 5.0 | |

1. Holding the year and the other features fixed, early access, MMO, in-app purchases and simulation are the biggest negatives, and Steam Cloud, VR only, Workshop, Mac and controller support the biggest positives. Prices from 5 to 20 are 2.2 to 2.3 points above under 5.
2. Most gaps shrink once the other features are in, Linux from +3.8 to +1.7 and in-app purchases from -7.6 to -4.1. Free games turn around, from 1.9 points lower to 1.3 higher, so the lower share of free games comes with the kinds of games that are free (multiplayer, MMO, in-app purchases), not with the price itself.
3. The description length, the number of languages and whether it's the developer's first game make no clear difference (intervals across zero). Co-op, indie, mature and the 20 to 40 price band don't either.
4. Multicollinearity: the highest VIF is 3.38 (multi-player, which overlaps with PvP and co-op), then free and Free To Play at 2.77 and 2.70. All under 5, so every feature stays.
5. Linearity: with the year as one number R² is 0.143 and the residuals are off by year (+6.0 points for 2013 and earlier, -3.5 for 2014), so the year needs the dummies. They go from -7.4 for 2014 to +3.6 for 2023 against 2013 and earlier. For the three log features the mean residual by tenth stays within about 1.7 points of zero.
6. Independence: 53% of train games are from a developer with more than one game in train. Standard errors clustered by developer give the same answer at 0.05 for every feature.
7. Normal residuals: no. There's a long negative tail (skew -0.91), since a share can't go above 100 and a game can be received far worse than its features suggest. With 25,502 games the coefficient estimates are still close to normal, so the intervals are fine, but a prediction for one game wouldn't be.
8. Equal variance: no. Breusch-Pagan p is about 10^-199, and the residual spread falls from 15.7 points for games with 50 to 86 reviews to 11.5 for 1,468 reviews or more, because a share from few reviews is noisier. The model uses HC3 standard errors, which allow for that.
9. These are associations. A studio that adds Steam Cloud shouldn't expect 4 points from it, since games with Steam Cloud may differ in ways the data doesn't show.

## Logistic regression, 30 Nov 2026

notebooks/07_logistic_regression.ipynb, with src/models.py (`folds()`, `majority()`, `logistic()`, `cv_scores()` and `cv_predict()`). The target is well reviewed, scored with 5-fold cross-validation on train, and the results table in the README now has two rows.

1. The folds keep each developer's games together (StratifiedGroupKFold), since two-thirds of the 2024 games are from developers with no game in train. Each fold has about the same well-reviewed rate.
2. The log-odds by year are flat from 2011 to 2013, drop to -0.45 in 2014 and 2015 and then rise to 0.56 in 2023, so a straight line in the year doesn't fit the early years. `build_features()` now has a `before_2014` flag, which takes the ROC-AUC from 0.681 to 0.691. Notebook 06 drops the flag along with the year, since it uses year dummies, and gives the same results as before.
3. Logistic regression: ROC-AUC 0.691 (folds 0.680 to 0.699), accuracy 64.6%, precision 0.649, recall 0.720 and F1 0.682. The majority class gets 0.500, 52.8%, 0.528, 1.000 and 0.691. C from 0.01 to 10 changes nothing, so the default stays.
4. At 0.5 the model finds 72.0% of the well-reviewed games and 56.5% of the others, so 43.5% of the badly received games get a well-reviewed prediction. The probabilities are mostly between 0.41 and 0.65, so the model is rarely sure.
5. Which metric matters. A studio would use this to check a plan before launch, and the costly mistake is being told a game will be well reviewed when it won't, because nothing gets changed. That's a false positive, so precision on the well-reviewed class matters most, with recall on the other class (56.5%) as the share of bad launches the model warns about. ROC-AUC is the measure for comparing models, because it doesn't depend on the threshold and the threshold has to move for 2024 anyway (67.4% well reviewed against 52.8% in train).
6. F1 on the well-reviewed class can't be used to pick a model here. The majority class beats the logistic regression on it, 0.691 against 0.682, just by calling every game well reviewed.
7. The odds ratios follow the linear regression. Workshop 1.70, Steam Cloud 1.58, Mac 1.42, VR only 1.40, price 5 to 9.99 1.38 and full controller support 1.37 raise the odds the most, and MMO 0.44, in-app purchases 0.48, 40 and up 0.56 and early access 0.60 lower them the most. Each later year multiplies the odds by 1.15.

## Tree models and the test run, 1 Dec 2026

notebooks/08_tree_models.ipynb, with `decision_tree()`, `random_forest()` and `xgboost()` added to src/models.py. Each model was tuned with GridSearchCV on the grouped folds, scored on ROC-AUC.

| Model | Best settings | CV ROC-AUC | Test ROC-AUC |
| --- | --- | ---: | ---: |
| Logistic regression | C = 1 | 0.691 | 0.676 |
| Decision tree | depth 10, 200 games per leaf | 0.665 | 0.656 |
| Random forest | 300 trees, full depth, 5 per leaf, sqrt of the features per split | 0.713 | 0.710 |
| XGBoost | 500 trees, depth 5, learning rate 0.03 | 0.719 | 0.707 |

1. Grids: the tree tried depths 4 to 12 and leaves of 20 to 200 games (20 settings), the forest depths 8, 12, 16 and full with leaves of 5, 20 and 50 and two feature shares (24), and XGBoost 200 or 500 trees, depths 3, 5 and 7 and learning rates 0.03 and 0.1 (12). The best settings were ahead of the next ones by less than 0.004, so the tuning mattered less than the kind of model.
2. XGBoost is the champion, chosen on CV ROC-AUC (0.719 against 0.713 for the forest). It also has the best CV precision, 0.672 against 0.649 for the logistic regression, at the same recall. A single tree is behind the logistic regression on every measure.
3. The test set has one release year, so the year can't help to rank inside it. Scored inside each year from 2019 to 2023, the out-of-fold ROC-AUC is 0.694 to 0.710 for XGBoost and 0.663 to 0.695 for the logistic regression. That's the fair comparison for the test scores.
4. The test run, once: XGBoost 0.707 ROC-AUC, in line with its within-year CV scores. The forest is at 0.710, 0.003 ahead, which is inside the spread between folds (standard deviation about 0.007), so the champion stays as chosen. The logistic regression is at 0.676 and the tree at 0.656.
5. The year trend, as expected in step 5: 67.4% of 2024 games are well reviewed, the logistic regression predicts 68.0% on average because it carries the trend on, and the trees predict 61.6% to 63.4% because they treat 2024 like 2023. That's why the logistic regression has a test recall of 0.948 at 0.5 and XGBoost 0.858. The threshold gets set properly in step 9.
6. XGBoost precision on test is 0.739: of the 2024 games it calls well reviewed, 73.9% are, against 67.4% for a guess.
7. XGBoost's gain puts MMO and Steam Cloud first (0.091 each), then in-app purchases, Mac, the year, simulation, strategy and early access, the same features the regressions picked out. Permutation importance on the test games puts the number of languages first (a drop of 0.035 in ROC-AUC when it's shuffled), then simulation, full controller support, Mac and action. Languages had no clear coefficient in either regression, so XGBoost uses it in a way a straight line can't.

## Decision, 1 Dec 2026

notebooks/09_decision.ipynb, with three charts in reports/figures (warning_list.png, calibration.png, languages_effect.png). The champion is refitted with the same settings, and nothing is fitted on the test games.

What the features mean for a studio, in points of the well-reviewed rate. Every train game is given the feature and then not given it, everything else kept the same, and the average predicted probabilities are compared:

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
| 10 languages (against 1) | -3.9 | -1.3 |

Results:

1. The two models agree on the direction of every feature. For a studio the clearest messages are that early access and in-app purchases go with about 10 to 16 points less, prices of 5 to 20 with 4 to 7 points more than under 5, and Steam Cloud, controller support and a Mac version with 7 to 10 points more.
2. These gaps are bigger than the positive-share coefficients in step 6 (early access -4.9 points of share, -12 points of the well-reviewed rate) because many games sit just above or below 80%, and a small change in the share moves a lot of them across the line.
3. The number of languages gives no usable pattern. The plain rise in the EDA (53.4% to 64.6%) goes away once the other features are fixed: the logistic regression falls slightly with more languages, and XGBoost jumps around (55.6% for one, 48.5% for eight, 62.9% for twenty). Its high permutation importance in step 8 comes from those jumps.
4. The probabilities can't be read as chances on 2024 games. The order is right (every tenth of the scores has a higher actual rate than the one below, from 34.1% to 91.6%), but every tenth is 1.4 to 8.0 points under the actual rate, since the trees can't follow the rise into 2024.
5. So the model is used as a ranking: a warning list of the quarter of games with the lowest scores. On the 2024 games, 54.5% of that list weren't well reviewed, against 32.6% of all 2024 games (1.7 times as likely), and it holds 41.8% of all the games that weren't well reviewed. The logistic regression's list gets 50.3% and 38.6%.
6. The list picks out games that end up just under the line more than disasters. Its median positive share is 78.7%, against 86.4% for all 2024 games.
7. Where it's wrong: ROC-AUC is 0.724 for adventure and 0.717 for action games but 0.647 for RPGs and strategy. 27 of the 320 games in the top tenth of scores (8.4%) weren't well reviewed, and 18 of those 27 still had 70% or more positive reviews. ROC-AUC goes from 0.674 for games with 50 to 90 reviews to 0.738 for more than 666, since the label is less certain with fewer reviews.

For a studio planning a game, my recommendation is to treat the model as a check, not a forecast. If a plan lands on the warning list, look again at the things that go with it (early access, in-app purchases, a price under 5 or over 40, no cloud saves or controller support), knowing that the store page explains only part of how a game is received (R² 0.175 in step 6, ROC-AUC 0.707 on 2024).

Limitations and ethics:

8. Only games still on the store when the data was collected are in it. Games that were taken down are missing, and if those were mostly badly received, the well-reviewed rate of the older years is flattered.
9. The label only exists for games with 50 or more reviews, which is 17.9% of 2024 releases. The model says nothing about whether a game gets noticed at all, which is the bigger problem for most small studios.
10. The store pages, prices and early access status are from 2026, not from launch. A game that sells has more reason to add a Mac version, languages or controller support later, so some of the positive features may be a result of doing well, not a cause.
11. The review counts aren't all from the same day (step 5), and a positive share from 50 reviews is noisy. Reviews also stand in for reception and say nothing about sales.
12. Everything here is an association. Holding the other features fixed takes out what the data shows, but not budget, team size, marketing or how good the game is, which the data doesn't have.
13. The data has no personal information, only public store pages. Developer names are only used to keep each developer's games in one fold and to count their earlier releases, and no developer is scored or named as a failure. Scored this way, the model would favour games that look like past successes, so it would be a poor tool for judging an unusual game, and it shouldn't be used to decide which studios to fund.

## README and summary, 1 Dec 2026

The README now follows PACE, with the data source and revision, the leakage list, the ethics note, the hypothesis tests, the regression checks, the results table, the warning list, what didn't work, limitations and how to run. The one-page executive summary is in reports/. Notebook 09 now ends by saving data/scored_test_games.csv (one row per 2024 game with its XGBoost score, its tenth of the scores and whether it's on the warning list) and data/test_features_long.csv (one row per game and feature) for the Power BI page.

## Power BI page, 1 Dec 2026

powerbi/launch_reviews.pbip is a one-page report on data/scored_test_games.csv and data/test_features_long.csv, which notebook 09 saves at the end. It's saved as a Power BI project, so the model and the report are text files in the repo.

1. The cards match the decision notebook: 3,192 games, 67.4% well reviewed, 798 on the warning list, 54.5% of the list not well reviewed against 32.6% of all 2024 games.
2. Tenth 1 has the lowest scores. The column chart puts the well-reviewed rate next to the mean score in each tenth, so the calibration gap shows: the predicted bar is under the actual one in every tenth.
3. The line adds up the badly received games from tenth 1 upwards. The warning list is the first two and a half tenths.
4. The price and feature charts are plain rates on the 2024 games with nothing held fixed. Under 5 (69.6%) and 40 and up (69.2%) are at the top on price there, and free games at 55.2%. That's different from the effects table, where the other features are held fixed, and the 40 and up band has only 26 games in 2024.
5. The feature chart uses a second table with one row per game and feature, so the nine features can share one axis. It has no relationship to the games table and isn't filtered by it.

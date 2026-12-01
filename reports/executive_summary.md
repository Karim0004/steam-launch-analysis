# Steam launch analysis: executive summary

## Overview

Steam gets more new games every year, 21,462 in 2025 against 1,487 in 2014, and most of them are made by small studios. Before launch a studio decides the price, the genre, whether to release in early access, which platforms to support and what goes on the store page. This project asks which of those choices go with a game being well reviewed, meaning at least 80% positive with 50 or more reviews, and whether a model built on them can warn a studio when a plan looks like the games that were badly received. It uses the public Steam Games Dataset by Fronkon Games, 115,850 games after cleaning.

## Problem

Only 17.9% of the games released in 2024 reached 50 reviews, and of those, 32.6% weren't well reviewed. A studio can't see its reviews before it launches, and the choices it makes are hard to change afterwards. The question is whether those choices say enough about the reception to be worth checking.

## Solution

Hypothesis tests and a linear regression on 25,502 games released up to 2023 measured how much each choice goes with the share of positive reviews. Logistic regression, a decision tree, a random forest and XGBoost were then trained on the same games to classify a game as well reviewed or not, tuned with cross-validation and tested once on the 3,192 games from 2024. XGBoost was chosen, and its lowest-scoring quarter of games forms a warning list.

## Key findings

- On 2024 games XGBoost ranks with a ROC-AUC of 0.707. 54.5% of the games on its warning list weren't well reviewed, against 32.6% overall, and the list holds 41.8% of all the badly received games.
- Early access goes with about 12 points less chance of being well reviewed and in-app purchases with 10 to 16 points less. Prices from 5 to 9.99 do best, 6 to 7 points above games under 5.
- Steam Cloud goes with about 10 points more, and full controller support and a Mac version with about 7 to 8.
- The store page explains only part of the reception (R² 0.175), so the model works as a check on a plan, not a forecast.

![Badly received games caught by the warning list on 2024 games](figures/warning_list.png)

## Next steps

- Refit the model on 2025 games once they've had a year to collect reviews, since the well-reviewed rate has risen every year since 2014 and the probabilities run low on new games.
- Collect store pages at launch instead of years later, so that features added after a game did well, like extra platforms and languages, can be told apart from the choices made at launch.
- Look at what decides whether a game reaches 50 reviews at all, which this model doesn't cover and which matters more to most small studios.

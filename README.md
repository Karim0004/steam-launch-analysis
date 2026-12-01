# Steam launch analysis

Which of the choices a small studio makes before launch (price, genre, early access, platforms, languages) go with a game being well reviewed on Steam, and how well can they predict it?

## Results

Cross-validation (CV) is 5-fold on the training set (games released up to the end of 2023), with each developer's games kept in the same fold. The settings of the tree models were chosen with GridSearchCV on those folds, and XGBoost was picked as the champion on CV ROC-AUC. The test set (3,192 games from 2024) was used once, after that. Precision, recall and F1 are for the well-reviewed class at a threshold of 0.5.

| Model | CV ROC-AUC | CV precision | CV recall | CV F1 | Test ROC-AUC | Test precision | Test recall | Test F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Majority class | 0.500 | 0.528 | 1.000 | 0.691 | 0.500 | 0.674 | 1.000 | 0.805 |
| Logistic regression | 0.691 | 0.649 | 0.720 | 0.682 | 0.676 | 0.708 | 0.948 | 0.810 |
| Decision tree | 0.665 | 0.633 | 0.680 | 0.656 | 0.656 | 0.712 | 0.867 | 0.782 |
| Random forest | 0.713 | 0.659 | 0.725 | 0.690 | 0.710 | 0.733 | 0.878 | 0.799 |
| XGBoost (champion) | 0.719 | 0.672 | 0.718 | 0.694 | 0.707 | 0.739 | 0.858 | 0.794 |

67.4% of the 2024 games are well reviewed against 52.8% in train, so the threshold measures on test aren't comparable with the CV ones, and the majority class gets a high F1 by calling every game well reviewed.

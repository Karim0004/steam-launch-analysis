# Steam launch analysis

Which of the choices a small studio makes before launch (price, genre, early access, platforms, languages) go with a game being well reviewed on Steam, and how well can they predict it?

## Results

Scored with 5-fold cross-validation on the training set (games released up to the end of 2023), with each developer's games kept in the same fold. Precision, recall and F1 are for the well-reviewed class at a threshold of 0.5. The test set (games from 2024) is only used once, at the end.

| Model | CV ROC-AUC | Accuracy | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Majority class | 0.500 | 0.528 | 0.528 | 1.000 | 0.691 |
| Logistic regression | 0.691 | 0.646 | 0.649 | 0.720 | 0.682 |

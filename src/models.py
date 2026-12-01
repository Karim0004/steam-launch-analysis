import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedGroupKFold, cross_val_predict, cross_validate
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier

SCORING = ["roc_auc", "accuracy", "precision", "recall", "f1"]


def folds():
    """Five folds that keep each developer's games together and the well-reviewed rate the same in each."""
    return StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=0)


def majority():
    return DummyClassifier(strategy="most_frequent")


def logistic(C=1.0):
    return make_pipeline(StandardScaler(), LogisticRegression(C=C, max_iter=2000))


def decision_tree(**params):
    return DecisionTreeClassifier(random_state=0, **params)


def random_forest(**params):
    return RandomForestClassifier(n_estimators=300, n_jobs=-1, random_state=0, **params)


def xgboost(**params):
    return XGBClassifier(subsample=0.8, colsample_bytree=0.8, n_jobs=-1, random_state=0, **params)


def cv_scores(model, X, y, groups):
    """The scores on each of the five folds, one row per fold."""
    result = cross_validate(model, X, y, cv=folds(), groups=groups, scoring=SCORING)
    return pd.DataFrame({s: result["test_" + s] for s in SCORING})


def cv_predict(model, X, y, groups):
    """Out-of-fold probability of being well reviewed for every game, on the same folds as cv_scores()."""
    return cross_val_predict(model, X, y, cv=folds(), groups=groups, method="predict_proba")[:, 1]

"""Schematy przyszłych wyników, bez fikcyjnych wartości i bez oceny na testach.

Liczenie metryk, ważności i końcowych porównań pozostaje do zaimplementowania
przy modelowaniu. Puste tabele poniżej opisują planowany format tych wyników.
"""

import pandas as pd

METRICS = ["f1", "precision", "recall", "balanced_accuracy"]


def validation_results_template() -> pd.DataFrame:
    return pd.DataFrame(columns=["model", "variant", "fold", "n_sensors", *METRICS])


def test_results_template() -> pd.DataFrame:
    return pd.DataFrame(columns=["solution", "test_set", "model", "variant", *METRICS])


def importance_results_template() -> pd.DataFrame:
    return pd.DataFrame(columns=["model", "variant", "fold", "feature_or_group",
                                 "importance_mean", "importance_std"])

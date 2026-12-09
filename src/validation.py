"""Wspólne przedziały czasowe oraz kontrola rozdzielenia danych."""

import pandas as pd
from sklearn.model_selection import TimeSeriesSplit

from src.data import load_config


def make_time_cv():
    settings = load_config()["validation"]
    return TimeSeriesSplit(n_splits=settings["n_splits"],
                           test_size=settings["test_size"], gap=settings["gap"])


def checked_splits(train):
    """Ten sam podział dla wszystkich modeli, bez losowego mieszania minut."""
    if not train.date.is_monotonic_increasing or train.date.duplicated().any():
        raise ValueError("Daty muszą być rosnące i różne.")
    splits = list(make_time_cv().split(train))
    for fit, check in splits:
        if train.iloc[fit].date.max() >= train.iloc[check].date.min():
            raise ValueError("Dane uczące muszą być wcześniejsze od danych sprawdzających.")
        if check[0] - fit[-1] - 1 != load_config()["validation"]["gap"]:
            raise ValueError("Niepoprawna przerwa między częściami.")
        if any(train.iloc[idx].Occupancy.nunique() != 2 for idx in [fit, check]):
            raise ValueError("Każda część musi zawierać obie klasy.")
    return splits


def validation_summary(train, splits):
    rows = []
    for number, (fit, check) in enumerate(splits, 1):
        rows.append({"podzial": number, "liczba_uczacych": len(fit), "liczba_sprawdzajacych": len(check),
                     "uczenie_od": train.iloc[fit].date.min(), "uczenie_do": train.iloc[fit].date.max(),
                     "sprawdzanie_od": train.iloc[check].date.min(),
                     "sprawdzanie_do": train.iloc[check].date.max(),
                     "przerwa_wiersze": check[0] - fit[-1] - 1,
                     "obecnosc_uczenie": train.iloc[fit].Occupancy.mean(),
                     "obecnosc_sprawdzanie": train.iloc[check].Occupancy.mean()})
    return pd.DataFrame(rows)


def check_features(train, X):
    from src.features import make_features
    if not train.index.equals(X.index):
        raise ValueError("Kolejność cech różni się od kolejności danych.")
    if {"Occupancy", "date", "row_id"}.intersection(X.columns):
        raise ValueError("Etykieta, data lub ID trafiły do modelu.")
    pd.testing.assert_frame_equal(X, make_features(train.drop(columns="Occupancy")))
    pd.testing.assert_frame_equal(X.iloc[:100], make_features(train.iloc[:100]))
    return True

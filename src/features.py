"""Cechy bieżącego pomiaru i zestawy fizycznych czujników."""

from itertools import combinations

import numpy as np
import pandas as pd

from src.data import SENSORS
# Zgodność z wcześniejszymi importami; czyszczenie ma teraz osobny moduł.
from src.cleaning import clean_data, standardize_types, validate_measurements

CALENDAR_FEATURES = ["hour_sin", "hour_cos", "weekday_sin", "weekday_cos", "is_weekend"]


def make_features(frame: pd.DataFrame, variant: str | None = None) -> pd.DataFrame:
    """Cechy bieżącego pomiaru, bez etykiety i bez korzystania z przyszłości.

    Transformacja nie wymaga fit: każdy wiersz zależy tylko od własnych danych.
    date i row_id pozostają metadanymi poza macierzą X.
    """
    # Przy predykcji wymagamy tylko wejść użytych przez wybrany model.
    columns = feature_sets()[variant]["columns"] if variant else [*SENSORS, "HumidityRatio", *CALENDAR_FEATURES]
    measurements = [c for c in columns if c not in CALENDAR_FEATURES]
    result = frame[measurements].copy()
    if not set(columns).intersection(CALENDAR_FEATURES):
        return result
    dates = pd.to_datetime(frame["date"], errors="raise")
    if dates.isna().any():
        raise ValueError("Nie można utworzyć cech kalendarzowych bez daty.")
    hour = dates.dt.hour + dates.dt.minute / 60 + dates.dt.second / 3600
    weekday = dates.dt.dayofweek
    result["hour_sin"] = np.sin(2 * np.pi * hour / 24)
    result["hour_cos"] = np.cos(2 * np.pi * hour / 24)
    result["weekday_sin"] = np.sin(2 * np.pi * weekday / 7)
    result["weekday_cos"] = np.cos(2 * np.pi * weekday / 7)
    result["is_weekend"] = (weekday >= 5).astype("int64")
    return result


def feature_sets() -> dict[str, dict]:
    """15 podzbiorów czujników z wariantami kalendarza i HumidityRatio.

    HumidityRatio wymaga obu czujników: Temperature oraz Humidity.
    Liczba kolumn nie oznacza liczby fizycznych czujników.
    """
    variants = {}
    for count in range(1, len(SENSORS) + 1):
        for subset in combinations(SENSORS, count):
            sensors = list(subset)
            for ratio in [False, True]:
                if ratio and not {"Temperature", "Humidity"}.issubset(sensors):
                    continue
                for calendar in [False, True]:
                    name = "+".join(sensors)
                    columns = sensors + (["HumidityRatio"] if ratio else [])
                    if ratio:
                        name += "__ratio"
                    if calendar:
                        name += "__calendar"
                        columns += CALENDAR_FEATURES
                    variants[name] = {"sensors": sensors, "n_sensors": count,
                                      "humidity_ratio": ratio, "calendar": calendar,
                                      "columns": columns}
    return variants

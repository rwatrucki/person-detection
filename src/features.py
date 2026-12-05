"""Czyszczenie danych i tworzenie cech do późniejszego porównania modeli."""

from itertools import combinations

import numpy as np
import pandas as pd

from src.data import SENSORS

CALENDAR_FEATURES = ["hour_sin", "hour_cos", "weekday_sin", "weekday_cos", "is_weekend"]


def standardize_types(frame: pd.DataFrame) -> pd.DataFrame:
    """Ujednolica typy na kopii; nie zmienia wartości ani kolejności wierszy."""
    result = frame.copy()
    result[[*SENSORS, "HumidityRatio"]] = result[[*SENSORS, "HumidityRatio"]].astype(float)
    result["Occupancy"] = result["Occupancy"].astype("int64")
    return result


def validate_measurements(frame: pd.DataFrame) -> pd.DataFrame:
    """Proste reguły dziedzinowe. Braki pomiarów zostają do imputacji w foldzie."""
    invalid = ((frame["Humidity"].notna() & ~frame["Humidity"].between(0, 100))
               | (frame[["Light", "CO2", "HumidityRatio"]] < 0).any(axis=1))
    if invalid.any():
        raise ValueError(f"Pomiary niezgodne z regułami w {int(invalid.sum())} wierszach.")
    return frame


def clean_data(frame: pd.DataFrame) -> pd.DataFrame:
    """Jawne kroki czyszczenia z .pipe, bez dopasowania statystyk do danych."""
    return frame.pipe(standardize_types).pipe(validate_measurements)


def make_features(frame: pd.DataFrame) -> pd.DataFrame:
    """Cechy bieżącego pomiaru, bez etykiety i bez korzystania z przyszłości.

    Transformacja nie wymaga fit: każdy wiersz zależy tylko od własnych danych.
    date i row_id pozostają metadanymi poza macierzą X.
    """
    result = frame[[*SENSORS, "HumidityRatio"]].copy()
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

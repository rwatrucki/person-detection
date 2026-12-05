"""Cechy i przygotowanie walidacji do późniejszego porównania modeli."""

from itertools import combinations

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import TimeSeriesSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.feature_selection import VarianceThreshold

from src.data import SENSORS, load_config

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


def make_time_cv() -> TimeSeriesSplit:
    """Te same granice czasowe dla wszystkich modeli i zestawów cech."""
    config = load_config()["validation"]
    return TimeSeriesSplit(n_splits=config["n_splits"],
                           test_size=config["test_size"], gap=config["gap"])


def make_preprocessor(scale: bool = True) -> Pipeline:
    """Nowy, niedopasowany potok. Fit tylko na treningu danego folda.

    Docelowo potok powinien być częścią Pipeline zakończonego klasyfikatorem.
    Drzewa i las nie wymagają skalowania: dla nich scale=False.
    """
    steps = [("imputer", SimpleImputer(strategy="median", keep_empty_features=True))]
    if scale:
        steps.append(("scaler", StandardScaler()))
    return Pipeline(steps).set_output(transform="pandas")


def make_model_pipeline(columns, model, scale=True, remove_constant=False) -> Pipeline:
    """Gotowy schemat do następnego etapu; samo utworzenie nie uczy modelu.

    Kolumny wybiera ColumnTransformer. Opcjonalna selekcja stałych cech jest
    uczona wewnątrz folda; domyślnie wyłączona, bo krótki okres może nie
    zawierać np. weekendu. Estymator musi już mieć ustawiony wspólny seed.
    """
    forbidden = {"Occupancy", "date", "row_id"}.intersection(columns)
    if forbidden:
        raise ValueError(f"Niedozwolone cechy modelu: {sorted(forbidden)}")
    transformer = ColumnTransformer(
        [("numeric", make_preprocessor(scale), list(columns))],
        remainder="drop", verbose_feature_names_out=False,
    ).set_output(transform="pandas")
    selector = VarianceThreshold() if remove_constant else "passthrough"
    return Pipeline([("preparation", transformer), ("selection", selector),
                     ("model", clone(model))])

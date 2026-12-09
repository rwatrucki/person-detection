"""Stałe reguły czyszczenia i ćwiczenie uzupełniania braków."""

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer

from src.data import MEASUREMENTS


def standardize_types(frame):
    """Ujednolica typy na kopii, zachowując wartości i kolejność wierszy."""
    result = frame.copy()
    result[MEASUREMENTS] = result[MEASUREMENTS].astype(float)
    if "Occupancy" in result:
        result["Occupancy"] = result["Occupancy"].astype("int64")
    return result


def measurement_rules(frame):
    """Liczba naruszeń czterech prostych reguł poprawności."""
    return pd.Series({
        "wilgotnosc_poza_0_100": int((frame.Humidity.notna() & ~frame.Humidity.between(0, 100)).sum()),
        "ujemne_swiatlo": int(frame.Light.lt(0).sum()),
        "ujemne_CO2": int(frame.CO2.lt(0).sum()),
        "ujemny_HumidityRatio": int(frame.HumidityRatio.lt(0).sum()),
    }, name="naruszenia")


def validate_measurements(frame):
    """Braki zostają do uzupełnienia w potoku; błędne pomiary zatrzymują kod."""
    result = frame.copy()
    if measurement_rules(result).gt(0).any():
        raise ValueError("Pomiary niezgodne z regułami. Sprawdź measurement_rules().")
    if np.isinf(result[MEASUREMENTS].to_numpy(dtype=float)).any():
        raise ValueError("Pomiar nie może być nieskończonością.")
    return result


def clean_data(frame):
    """Kroki bez uczenia statystyk; ta sama funkcja dla treningu i testów."""
    return frame.pipe(standardize_types).pipe(validate_measurements)


def compare_imputation(train, splits, seed, missing_fraction=0.1):
    """Ukrywa pomiary w pierwszym przedziale sprawdzania modelu.

    Średnia i mediana pochodzą tylko z wcześniejszej części uczącej.
    Ćwiczenie nie zmienia danych i nie służy do wyboru modelu.
    """
    fit_idx, val_idx = splits[0]
    fit = train.iloc[fit_idx][MEASUREMENTS]
    known = train.iloc[val_idx][MEASUREMENTS]
    if fit.isna().any().any() or known.isna().any().any():
        raise ValueError("Ćwiczenie wymaga znanych wartości wszystkich pomiarów.")
    mask = np.random.default_rng(seed).random(known.shape) < missing_fraction
    rows = []
    for strategy in ["mean", "median"]:
        imputer = SimpleImputer(strategy=strategy).set_output(transform="pandas")
        filled = imputer.fit(fit).transform(known.mask(mask))
        for j, column in enumerate(MEASUREMENTS):
            hidden = mask[:, j]
            mae = (filled.loc[hidden, column] - known.loc[hidden, column]).abs().mean()
            rows.append({"metoda": strategy, "cecha": column,
                         "ukryte_komorki": int(hidden.sum()), "MAE": mae,
                         "MAE_przez_std_train": mae / fit[column].std()})
    return pd.DataFrame(rows).set_index(["cecha", "metoda"])

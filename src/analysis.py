"""Tabele opisujące dane treningowe. Funkcje nie odczytują testów."""

import pandas as pd

from src.data import MEASUREMENTS

STATE_LABELS = {0: "Brak osób", 1: "Obecność"}


def class_summary(frame):
    counts = frame.Occupancy.value_counts().reindex([0, 1], fill_value=0)
    result = pd.DataFrame({"liczba": counts, "udzial_pct": counts / len(frame) * 100})
    result.index = result.index.map(STATE_LABELS)
    return result


def daily_summary(frame):
    return frame.assign(dzien=frame.date.dt.date).groupby("dzien").Occupancy.agg(
        liczba="size", obecne="sum", udzial_obecnosci="mean")


def hourly_summary(frame):
    return frame.assign(godzina=frame.date.dt.hour).groupby("godzina").Occupancy.agg(
        liczba="size", udzial_obecnosci="mean")


def autocorrelation_table(frame, delays=(1, 5, 15, 60)):
    return pd.DataFrame({f"opoznienie_{delay}": frame[[*MEASUREMENTS, "Occupancy"]].apply(
        lambda values: values.autocorr(lag=delay)) for delay in delays})


def outlier_summary(frame):
    rows = []
    for column in MEASUREMENTS:
        values = frame[column]
        q1, q3 = values.quantile([0.25, 0.75])
        low, high = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
        flag = values.lt(low) | values.gt(high)
        rows.append({"cecha": column, "dolny_prog": low, "gorny_prog": high,
                     "poza_IQR": int(flag.sum()), "udzial_pct": flag.mean() * 100,
                     "min": values.min(), "max": values.max(),
                     "decyzja": "zachowano; reguła IQR nie potwierdza błędu"})
    return pd.DataFrame(rows).set_index("cecha")

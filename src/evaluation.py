"""Metryki, zestawienia wyników i analiza pomyłek."""

import numpy as np
import pandas as pd
from sklearn.metrics import (balanced_accuracy_score, confusion_matrix, f1_score,
                             precision_score, recall_score)

METRICS = ["f1", "precision", "recall", "balanced_accuracy"]


def classification_scores(y_true, prediction):
    tn, fp, fn, tp = confusion_matrix(y_true, prediction, labels=[0, 1]).ravel()
    return {"f1": f1_score(y_true, prediction, zero_division=0),
            "precision": precision_score(y_true, prediction, zero_division=0),
            "recall": recall_score(y_true, prediction, zero_division=0),
            "balanced_accuracy": balanced_accuracy_score(y_true, prediction),
            "tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)}


def summarize_validation(details):
    """Średnia i odchylenie opisują dwa przedziały; nie są przedziałem ufności."""
    keys = ["candidate", "model", "variant", "parameters", "n_sensors", "calendar", "humidity_ratio"]
    aggregations = {f"mean_{metric}": (metric, "mean") for metric in METRICS}
    aggregations.update({f"std_{metric}": (metric, "std") for metric in METRICS})
    return (details.groupby(keys, as_index=False).agg(**aggregations)
            .sort_values(["mean_f1", "std_f1", "candidate"], ascending=[False, True, True])
            .reset_index(drop=True))


def choose_solutions(summary, max_f1_drop):
    """Wybór wyłącznie z walidacji, według reguły zapisanej przed obliczeniami."""
    proper = summary.loc[summary.model.ne("dummy")].copy()
    full = proper.loc[proper.n_sensors.eq(4)].sort_values(
        ["mean_f1", "std_f1", "candidate"], ascending=[False, True, True])
    if full.empty:
        raise ValueError("Brak wyniku dla czterech czujników.")
    reference = full.iloc[0]
    eligible = proper.loc[proper.mean_f1.ge(reference.mean_f1 - max_f1_drop)].sort_values(
        ["n_sensors", "mean_f1", "std_f1", "candidate"], ascending=[True, False, True, True])
    selected = eligible.iloc[0]
    rows = []
    for model in ["dummy", "logistic_regression", "decision_tree", "random_forest"]:
        candidates = summary.loc[summary.model.eq(model) & summary.n_sensors.eq(4)]
        row = candidates.sort_values(["mean_f1", "std_f1", "candidate"],
                                     ascending=[False, True, True]).iloc[0].to_dict()
        row.update(solution=model + "_full", best_full=row["candidate"] == reference.candidate,
                   reason="najwyższe średnie F1 tego modelu z czterema czujnikami")
        rows.append(row)
    row = selected.to_dict()
    row.update(solution="minimal", best_full=False,
               reason="najmniej czujników przy spadku F1 nie większym niż ustalona tolerancja")
    rows.append(row)
    result = pd.DataFrame(rows)
    result["reference_f1"] = reference.mean_f1
    result["required_f1"] = reference.mean_f1 - max_f1_drop
    result["threshold"] = 0.5
    return result


def feature_effects(summary):
    """Porównuje cechy przy tych samych czujnikach i parametrach modelu."""
    rows = []
    lookup = summary.set_index(["model", "variant", "parameters"])
    for row in summary.itertuples():
        if row.model == "dummy":
            continue
        for suffix, label in [("__calendar", "kalendarz"), ("__ratio", "HumidityRatio")]:
            if suffix not in row.variant:
                continue
            base = row.variant.replace(suffix, "")
            key = (row.model, base, row.parameters)
            if key in lookup.index:
                before = lookup.loc[key]
                rows.append({"model": row.model, "variant": row.variant, "porownanie": label,
                             "parameters": row.parameters, "f1_przed": before.mean_f1,
                             "f1_po": row.mean_f1, "zmiana_f1": row.mean_f1 - before.mean_f1})
    return pd.DataFrame(rows)


def prediction_table(frame, prediction, solution, split):
    actual = frame.Occupancy.to_numpy()
    predicted = np.asarray(prediction)
    errors = np.select([(actual == 0) & (predicted == 1), (actual == 1) & (predicted == 0)],
                       ["FP", "FN"], default="poprawna")
    result = pd.DataFrame({"row_id": frame.index, "date": frame.date.to_numpy(),
                           "actual": actual, "prediction": predicted, "error": errors,
                           "solution": solution, "test_set": split})
    # Pierwszy wiersz nie ma poprzednika w tym zbiorze.
    transitions = pd.Series(actual).diff().abs().eq(1).to_numpy()
    near = np.zeros(len(frame), dtype=bool)
    for position in np.flatnonzero(transitions):
        near[max(0, position - 5):min(len(frame), position + 6)] = True
    result["near_transition"] = near
    return result


def error_summary(predictions):
    return predictions.assign(bledna=predictions.error.ne("poprawna")).groupby(
        ["solution", "test_set", "near_transition"], as_index=False).agg(
            liczba=("bledna", "size"), bledy=("bledna", "sum"), udzial_bledow=("bledna", "mean"))

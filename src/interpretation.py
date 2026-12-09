"""Wyjaśnianie modeli na późniejszych częściach treningu, bez testów."""

import json

import numpy as np
import pandas as pd
from sklearn.metrics import f1_score
from threadpoolctl import threadpool_limits

from src.cleaning import clean_data
from src.data import SENSORS, load_config, load_training_data
from src.experiments import pipeline_for, predict_binary
from src.features import CALENDAR_FEATURES, feature_sets, make_features
from src.reporting import save_table, write_manifest
from src.validation import checked_splits


def permutation_importance(selected):
    """Spadek F1 po przemieszaniu kolumn w danych sprawdzających.

    Rozrzut powtórzeń opisuje losowanie, nie niepewność dla nowych pomieszczeń.
    Grupa temperatury, wilgotności i HumidityRatio jest mieszana wspólnie.
    """
    train = clean_data(load_training_data())
    X, y = make_features(train), train.Occupancy
    config = load_config()
    repeats = config["experiments"]["permutation_repeats"]
    rows, coefficients, tree_rows = [], [], []
    with threadpool_limits(limits=1):
        for spec in selected.to_dict("records"):
            if spec["model"] == "dummy":
                continue
            columns = feature_sets()[spec["variant"]]["columns"]
            groups = {column: [column] for column in columns}
            related = [c for c in ["Temperature", "Humidity", "HumidityRatio"] if c in columns]
            if len(related) >= 2:
                groups["Temperatura i wilgotność razem"] = related
            calendar = [c for c in CALENDAR_FEATURES if c in columns]
            if calendar:
                groups["Kalendarz razem"] = calendar
            for number, (fit, check) in enumerate(checked_splits(train), 1):
                pipeline = pipeline_for(spec).fit(X.iloc[fit], y.iloc[fit])
                validation = X.iloc[check]
                base_f1 = f1_score(y.iloc[check], predict_binary(pipeline, validation))
                for group, members in groups.items():
                    rng = np.random.default_rng(config["random_seed"] + number)
                    for repetition in range(repeats):
                        shuffled = validation.copy()
                        order = rng.permutation(len(shuffled))
                        shuffled[members] = validation[members].iloc[order].to_numpy()
                        score = f1_score(y.iloc[check], predict_binary(pipeline, shuffled), zero_division=0)
                        rows.append({"solution": spec["solution"], "model": spec["model"],
                                     "podzial": number, "cecha_lub_grupa": group,
                                     "kolumny": json.dumps(members), "powtorzenie": repetition + 1,
                                     "f1_przed": base_f1, "f1_po": score, "spadek_f1": base_f1 - score})
                model = pipeline.named_steps["model"]
                if hasattr(model, "coef_"):
                    coefficients.extend({"solution": spec["solution"], "podzial": number,
                                         "cecha": c, "wspolczynnik": float(v)}
                                        for c, v in zip(columns, model.coef_[0]))
                if hasattr(model, "feature_importances_"):
                    tree_rows.extend({"solution": spec["solution"], "podzial": number,
                                      "cecha": c, "waznosc_drzewa": float(v)}
                                     for c, v in zip(columns, model.feature_importances_))
    raw = pd.DataFrame(rows)
    per_period = raw.groupby(["solution", "model", "podzial", "cecha_lub_grupa"], as_index=False).agg(
        sredni_spadek_f1=("spadek_f1", "mean"), std_losowania=("spadek_f1", "std"))
    save_table(raw, "importance_repetitions", index=False)
    save_table(per_period, "importance_validation", index=False)
    save_table(pd.DataFrame(coefficients), "logistic_coefficients", index=False)
    save_table(pd.DataFrame(tree_rows), "tree_importance", index=False)
    write_manifest("interpretacja", extra={"scope": "tylko walidacja treningu", "repeats": repeats,
                   "note": "ważność opisowa; po wyborze spośród wielu kandydatów; nie służy do ponownego wyboru"})
    return per_period

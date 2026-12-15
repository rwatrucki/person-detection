"""Obliczenia na treningu, zapisywanie wyników i ustalenie rozwiązań do testów."""

from datetime import datetime, timezone
from hashlib import sha256
from importlib.metadata import version
import json
import platform

import joblib
import pandas as pd
from sklearn.model_selection import ParameterGrid
from threadpoolctl import threadpool_limits

from src.cleaning import clean_data
from src.data import (PROJECT_ROOT, SENSORS, dataset_files, ensure_dataset,
                      file_sha256, load_config, load_training_data)
from src.evaluation import (choose_solutions, classification_scores, feature_effects,
                            summarize_validation)
from src.features import feature_sets, make_features
from src.models import model_templates
from src.reporting import output_dir, read_json, save_json, save_table, write_manifest
from src.validation import check_features, checked_splits, validation_summary

FULL_VARIANT = "+".join(SENSORS)


def training_identity():
    """Identyfikacja danych, ustawień i kodu wpływającego na uczenie."""
    modules = ["data", "cleaning", "features", "models", "validation", "evaluation", "experiments"]
    record = {"config": load_config(),
              "training_sha256": file_sha256(ensure_dataset() / dataset_files()["train"]),
              "code": {name: file_sha256(PROJECT_ROOT / "src" / f"{name}.py") for name in modules},
              "environment": {"python": platform.python_version(),
                              **{name: version(name) for name in ["numpy", "pandas", "scikit-learn", "scipy", "joblib"]}}}
    record["fingerprint"] = sha256(json.dumps(record, sort_keys=True).encode()).hexdigest()
    return record


def candidate_specs():
    """Wszystkie zestawy i parametry mają te same dwa przedziały oceny."""
    specs = []
    grids = load_config()["experiments"]["parameter_grids"]
    for model, grid in grids.items():
        for variant, definition in feature_sets().items():
            for params in ParameterGrid(grid):
                encoded = json.dumps(params, sort_keys=True)
                key = json.dumps([model, variant, params], sort_keys=True)
                specs.append({"candidate": sha256(key.encode()).hexdigest()[:16], "model": model,
                              "variant": variant, "parameters": encoded,
                              **{k: definition[k] for k in ["n_sensors", "calendar", "humidity_ratio"]}})
    specs.append({"candidate": "dummy", "model": "dummy", "variant": FULL_VARIANT,
                  "parameters": "{}", "n_sensors": 4, "calendar": False, "humidity_ratio": False})
    return specs


def pipeline_for(spec):
    columns = feature_sets()[spec["variant"]]["columns"]
    pipeline = model_templates(columns)[spec["model"]]
    return pipeline.set_params(**json.loads(spec["parameters"]))


def predict_binary(pipeline, X):
    """Stały próg prawdopodobieństwa klasy 1; próg nie jest strojony."""
    classes = list(pipeline.classes_)
    if 1 not in classes:
        raise ValueError("Część ucząca nie zawierała klasy obecności.")
    threshold = load_config()["experiments"]["probability_threshold"]
    return (pipeline.predict_proba(X)[:, classes.index(1)] >= threshold).astype(int)


def run_validation(progress=True):
    """Pełne obliczenia lub wznowienie niezmienionego eksperymentu.

    Zapis po każdym kandydacie pozwala kontynuować po przerwaniu procesu.
    Funkcja odczytuje wyłącznie trening.
    """
    train = clean_data(load_training_data())
    X, y = make_features(train), train.Occupancy
    check_features(train, X)
    splits = checked_splits(train)
    identity = training_identity()
    specs = candidate_specs()
    meta_path = output_dir("tables") / "experiment_identity.json"
    results_path = output_dir("tables") / "model_validation.csv"
    frozen_path = output_dir("tables") / "frozen_solutions.json"
    if frozen_path.exists():
        check_validation_files(read_json("frozen_solutions"))
    rows = []
    if meta_path.exists() and read_json("experiment_identity")["fingerprint"] == identity["fingerprint"]:
        if results_path.exists():
            rows = pd.read_csv(results_path, float_precision="round_trip").to_dict("records")
    save_json(identity, "experiment_identity")
    completed = set()
    if rows:
        counts = pd.DataFrame(rows).groupby("candidate").podzial.nunique()
        completed = set(counts.index[counts == len(splits)])
    rows = [row for row in rows if row["candidate"] in completed]
    with threadpool_limits(limits=1):
        for index, spec in enumerate(specs, 1):
            if spec["candidate"] in completed:
                continue
            for number, (fit, check) in enumerate(splits, 1):
                pipeline = pipeline_for(spec)
                pipeline.fit(X.iloc[fit], y.iloc[fit])
                prediction = predict_binary(pipeline, X.iloc[check])
                rows.append({**spec, "podzial": number, "n_train": len(fit), "n_validation": len(check),
                             **classification_scores(y.iloc[check], prediction)})
            save_table(pd.DataFrame(rows), "model_validation", index=False)
            if progress and (index % 10 == 0 or index == len(specs)):
                print(f"Obliczono {index}/{len(specs)} kandydatów: {spec['model']}", flush=True)
    details = pd.DataFrame(rows)
    expected = {(spec["candidate"], number) for spec in specs for number in range(1, len(splits) + 1)}
    actual = set(details[["candidate", "podzial"]].itertuples(index=False, name=None))
    if actual != expected or len(details) != len(expected):
        raise ValueError("Niekompletne lub powtórzone wyniki porównania.")
    summary = summarize_validation(details)
    save_table(summary, "model_summary", index=False)
    save_table(feature_effects(summary), "feature_effects", index=False)
    save_table(validation_summary(train, splits), "validation_periods", index=False)
    baseline = baseline_results(summary)
    save_table(baseline, "baseline_models", index=False)
    selected = choose_solutions(summary, load_config()["experiments"]["max_f1_drop"])
    save_table(selected, "selected_solutions", index=False)
    write_manifest("modelowanie", extra={"model_training_complete": True,
                   "fingerprint": identity["fingerprint"], "candidates": len(specs),
                   "fitted_pipelines": len(details), "test_used_for_selection": False})
    return details, summary, selected


def baseline_results(summary):
    defaults = {"logistic_regression": {"model__C": 1.0},
                "decision_tree": {"model__max_depth": None, "model__min_samples_leaf": 1},
                "random_forest": {"model__max_depth": None, "model__min_samples_leaf": 1}, "dummy": {}}
    mask = summary.apply(lambda r: r.variant == FULL_VARIANT and
                          json.loads(r.parameters) == defaults[r.model], axis=1)
    return summary.loc[mask].reset_index(drop=True)


def compare_constant_selection():
    """Osobne porównanie usuwania stałych kolumn, bez zmiany reguły wyboru."""
    train = clean_data(load_training_data())
    X, y = make_features(train), train.Occupancy
    rows = []
    for remove in [False, True]:
        for number, (fit, check) in enumerate(checked_splits(train), 1):
            pipeline = model_templates(feature_sets()[FULL_VARIANT + "__calendar"]["columns"])["logistic_regression"]
            if remove:
                from sklearn.feature_selection import VarianceThreshold
                pipeline.set_params(selection=VarianceThreshold())
            pipeline.fit(X.iloc[fit], y.iloc[fit])
            rows.append({"usun_stale": remove, "podzial": number,
                         **classification_scores(y.iloc[check], predict_binary(pipeline, X.iloc[check]))})
    result = pd.DataFrame(rows)
    save_table(result, "constant_selection", index=False)
    return result


def check_validation_files(frozen):
    """Etapy 06 i 07 muszą czytać tabele z tego samego wyboru w 05."""
    if frozen["fingerprint"] != training_identity()["fingerprint"]:
        raise RuntimeError("Niezgodne dane, kod lub ustawienia wyboru modeli.")
    for name, digest in frozen["validation_files"].items():
        if file_sha256(output_dir("tables") / name) != digest:
            raise RuntimeError(f"Tabela {name} zmieniła się po wyborze modeli.")


def freeze_solutions(selected):
    """Zapisuje ustaloną listę i uczy potoki na całym oryginalnym treningu."""
    identity = training_identity()
    path = output_dir("tables") / "frozen_solutions.json"
    definitions = selected.to_dict("records")
    if path.exists():
        old = read_json("frozen_solutions")
        if old["fingerprint"] != identity["fingerprint"] or old["solutions"] != definitions:
            raise RuntimeError("Lista ustalonych rozwiązań zmieniła się. Nie nadpisano modeli.")
        for item in old["model_files"]:
            model_path = PROJECT_ROOT / item["path"]
            if not model_path.exists() or file_sha256(model_path) != item["sha256"]:
                raise RuntimeError("Brakuje ustalonego modelu lub zmienił się jego plik.")
        return old
    train = clean_data(load_training_data())
    X, y = make_features(train), train.Occupancy
    files = []
    with threadpool_limits(limits=1):
        for spec in definitions:
            pipeline = pipeline_for(spec).fit(X, y)
            model_path = output_dir("models") / f"{spec['solution']}.joblib"
            joblib.dump(pipeline, model_path)
            files.append({"solution": spec["solution"], "path": model_path.relative_to(PROJECT_ROOT).as_posix(),
                          "sha256": file_sha256(model_path),
                          "columns": feature_sets()[spec["variant"]]["columns"]})
    frozen = {**identity, "frozen_at_utc": datetime.now(timezone.utc).isoformat(),
              "solutions": definitions, "model_files": files,
              "validation_files": {name: file_sha256(output_dir("tables") / name) for name in
                                   ["model_validation.csv", "model_summary.csv", "selected_solutions.csv"]},
              "decision_source": "wyłącznie walidacja czasowa na oryginalnym treningu"}
    save_json(frozen, "frozen_solutions")
    return frozen


if __name__ == "__main__":
    _, _, selected = run_validation()
    compare_constant_selection()
    freeze_solutions(selected)
    print("Porównanie i zapis modeli zakończone. Nie oceniano testów.")

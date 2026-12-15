"""Końcowa ocena ustalonych modeli na dwóch oryginalnych testach."""

from datetime import datetime, timezone

import joblib
import pandas as pd
from threadpoolctl import threadpool_limits

from src.cleaning import clean_data
from src.data import PROJECT_ROOT, dataset_files, ensure_dataset, file_sha256, load_dataset, load_training_data
from src.evaluation import classification_scores, error_summary, prediction_table
from src.experiments import predict_binary, check_validation_files
from src.features import make_features
from src.reporting import output_dir, read_json, read_table, save_json, save_table, write_manifest


def evaluate_frozen_solutions():
    """Ponowne uruchomienie odczytuje wyniki tego samego ustalonego badania.

    Zmieniony model lub zbiór nie nadpisuje zakończonej oceny. Po wynikach
    nie wracamy do doboru cech i parametrów tego badania.
    """
    frozen = read_json("frozen_solutions")
    check_validation_files(frozen)
    for item in frozen["model_files"]:
        if file_sha256(PROJECT_ROOT / item["path"]) != item["sha256"]:
            raise RuntimeError("Zmieniony plik ustalonego modelu.")
    test_hashes = {split: file_sha256(ensure_dataset() / dataset_files()[split]) for split in ["test_1", "test_2"]}
    identity = {"fingerprint": frozen["fingerprint"], "frozen_sha256": file_sha256(
        output_dir("tables") / "frozen_solutions.json"), "tests": test_hashes,
        "evaluation_code_sha256": file_sha256(PROJECT_ROOT / "src" / "final_evaluation.py")}
    if (output_dir("tables") / "final_evaluation_record.json").exists():
        record = read_json("final_evaluation_record")
        if record["identity"] != identity:
            raise RuntimeError("Zmiana po końcowej ocenie: zachowano poprzednie wyniki.")
        for name, digest in record["outputs"].items():
            if file_sha256(output_dir("tables") / name) != digest:
                raise RuntimeError("Zapisane wyniki oceny zostały zmienione.")
        return read_table("test_results"), read_table("test_predictions", parse_dates=["date"])
    train_dates = load_training_data().date
    metrics, predictions, audits = [], [], []
    with threadpool_limits(limits=1):
        for split in ["test_1", "test_2"]:
            test = clean_data(load_dataset(split))
            if split == "test_1" and test.date.max() >= train_dates.min():
                raise ValueError("Pierwszy test musi kończyć się przed treningiem.")
            if split == "test_2" and test.date.min() <= train_dates.max():
                raise ValueError("Drugi test musi zaczynać się po treningu.")
            audits.append({"test_set": split, "wiersze": len(test), "od": str(test.date.min()),
                           "do": str(test.date.max()), "braki": int(test.isna().sum().sum()),
                           "brak_osob": int(test.Occupancy.eq(0).sum()), "obecnosc": int(test.Occupancy.eq(1).sum())})
            for spec, model_file in zip(frozen["solutions"], frozen["model_files"], strict=True):
                if spec["solution"] != model_file["solution"]:
                    raise ValueError("Niepoprawne przypisanie plików modeli.")
                pipeline = joblib.load(PROJECT_ROOT / model_file["path"])
                X = make_features(test.drop(columns="Occupancy"), spec["variant"])
                if list(X.columns) != model_file["columns"]:
                    raise ValueError("Kolumny nie pasują do zapisanego modelu.")
                prediction = predict_binary(pipeline, X)
                metrics.append({"solution": spec["solution"], "test_set": split, "model": spec["model"],
                                "variant": spec["variant"], "n_sensors": spec["n_sensors"],
                                "validation_f1": spec["mean_f1"], "threshold": spec["threshold"],
                                **classification_scores(test.Occupancy, prediction)})
                predictions.append(prediction_table(test, prediction, spec["solution"], split))
    results = pd.DataFrame(metrics)
    results["f1_minus_validation"] = results.f1 - results.validation_f1
    predictions = pd.concat(predictions, ignore_index=True)
    paths = [save_table(results, "test_results", index=False),
             save_table(predictions, "test_predictions", index=False),
             save_table(pd.DataFrame(audits), "test_data_audit", index=False),
             save_table(error_summary(predictions), "test_error_summary", index=False),
             save_table(predictions.loc[predictions.error.ne("poprawna")], "test_errors", index=False)]
    save_json({"identity": identity, "completed_at_utc": datetime.now(timezone.utc).isoformat(),
               "outputs": {p.name: file_sha256(p) for p in paths},
               "prior_test_access": "Wyniki testów były już znane. Powtarzamy ustalony eksperyment.",
               "post_test_tuning": False}, "final_evaluation_record")
    write_manifest("ocena_koncowa", splits=("train", "test_1", "test_2"),
                   extra={"fingerprint": frozen["fingerprint"], "test_evaluation_complete": True})
    return results, predictions

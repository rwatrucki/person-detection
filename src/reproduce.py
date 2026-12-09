"""Powtórzenie całego badania w osobnym katalogu, bez korzystania z wyników."""

from datetime import datetime, timezone
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import pandas as pd

from src.data import PROJECT_ROOT, dataset_files, ensure_dataset
from src.reporting import output_dir, read_json, save_json


def main():
    temporary = PROJECT_ROOT / "tmp"
    temporary.mkdir(exist_ok=True)
    replica = Path(tempfile.mkdtemp(prefix="reproduction_", dir=temporary))
    for folder in ["src", "notebooks", "tests"]:
        shutil.copytree(PROJECT_ROOT / folder, replica / folder,
                        ignore=shutil.ignore_patterns("__pycache__", ".ipynb_checkpoints"))
    for name in ["config.yaml", "requirements.txt", "requirements.lock.txt"]:
        shutil.copy2(PROJECT_ROOT / name, replica / name)
    data = replica / "data" / "raw"
    data.mkdir(parents=True)
    source = ensure_dataset()
    for name in dataset_files().values():
        shutil.copy2(source / name, data / name)
    print("Powtórzenie bez zapisanych wyników:", replica.relative_to(PROJECT_ROOT), flush=True)
    subprocess.run([sys.executable, "-m", "src.run_notebooks", "--html"], cwd=replica, check=True)
    tables = ["model_validation", "model_summary", "selected_solutions", "baseline_models", "feature_effects",
              "constant_selection", "importance_repetitions", "importance_validation", "logistic_coefficients",
              "tree_importance", "test_results", "test_predictions", "test_error_summary", "test_data_audit",
              "test_errors", "dane_audyt", "eda_statystyki", "eda_korelacje_pearson", "eda_autokorelacja",
              "czyszczenie_przed_po", "fe_imputacja_symulacja", "fe_zestawy_cech", "validation_periods",
              "validation_membership", "skalowanie_przyklad", "odpowiedzi_badawcze"]
    compared = []
    for name in tables:
        original = pd.read_csv(output_dir("tables") / f"{name}.csv")
        repeated = pd.read_csv(replica / "outputs" / "tables" / f"{name}.csv")
        pd.testing.assert_frame_equal(original, repeated, check_exact=False, rtol=1e-12, atol=1e-14)
        compared.append({"table": name, "rows": len(original), "matches": True})
    repeated_frozen = read_json_at(replica / "outputs" / "tables" / "frozen_solutions.json")
    original_frozen = read_json("frozen_solutions")
    if original_frozen["fingerprint"] != repeated_frozen["fingerprint"]:
        raise ValueError("Identyfikacja powtórzonego badania różni się od oryginału.")
    test_run = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
                              cwd=replica, capture_output=True, text=True, encoding="utf-8")
    (output_dir("tables") / "unit_tests.txt").write_text(test_run.stdout + test_run.stderr, encoding="utf-8")
    test_run.check_returncode()
    record = {"completed_at_utc": datetime.now(timezone.utc).isoformat(),
              "replica": replica.relative_to(PROJECT_ROOT).as_posix(),
              "started_without_outputs": True, "all_model_fits_repeated": True,
              "fingerprint": original_frozen["fingerprint"], "tables": compared,
              "notebook_execution": read_json_at(replica / "outputs" / "tables" / "notebook_execution.json"),
              "unit_tests_passed": True, "tolerance": {"rtol": 1e-12, "atol": 1e-14}}
    save_json(record, "full_reproduction")
    print(f"OK: wszystkie notebooki, {len(tables)} tabel i testy funkcji. Wyniki zgodne.", flush=True)


def read_json_at(path):
    import json
    return json.loads(path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()

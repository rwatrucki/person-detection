"""Powtórzenie całego badania w osobnym katalogu, bez korzystania z wyników."""

from datetime import datetime, timezone
from pathlib import Path
import json
import shutil
import subprocess
import sys
import tempfile

import pandas as pd

from src.data import PROJECT_ROOT, dataset_files, ensure_dataset, file_sha256
from src.reporting import output_dir, read_json, save_json


def main():
    temporary = PROJECT_ROOT / "tmp"
    temporary.mkdir(exist_ok=True)
    replica = Path(tempfile.mkdtemp(prefix="reproduction_", dir=temporary))
    for folder in ["src", "notebooks", "tests"]:
        shutil.copytree(PROJECT_ROOT / folder, replica / folder,
                        ignore=shutil.ignore_patterns("__pycache__", ".ipynb_checkpoints", "archiwum"))
    for name in ["config.yaml", "requirements.txt", "requirements.lock.txt"]:
        shutil.copy2(PROJECT_ROOT / name, replica / name)
    data = replica / "data" / "raw"
    data.mkdir(parents=True)
    source = ensure_dataset()
    for name in dataset_files().values():
        shutil.copy2(source / name, data / name)
    print("Powtórzenie bez zapisanych wyników:", replica.relative_to(PROJECT_ROOT), flush=True)
    subprocess.run([sys.executable, "-m", "src.run_notebooks", "--html"], cwd=replica, check=True)
    # Porównujemy wszystkie tabele obliczone od zera, także wyniki każdego podziału.
    tables = sorted(p.stem for p in (replica / "outputs" / "tables").glob("*.csv"))
    if not {"test_predictions", "test_results", "model_validation", "selected_solutions"}.issubset(tables):
        raise ValueError("Brakuje tabel z walidacji lub oceny.")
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
    figures = sorted((replica / "outputs" / "figures").glob("*.png"))
    matching = [p.name for p in figures if file_sha256(p) == file_sha256(output_dir("figures") / p.name)]
    record = {"completed_at_utc": datetime.now(timezone.utc).isoformat(),
              "replica": replica.relative_to(PROJECT_ROOT).as_posix(),
              "started_without_outputs": True, "all_model_fits_repeated": True,
              "fingerprint": original_frozen["fingerprint"], "tables": compared,
              "png_count": len(figures), "identical_png": matching,
              "notebook_execution": read_json_at(replica / "outputs" / "tables" / "notebook_execution.json"),
              "unit_tests_passed": True, "tolerance": {"rtol": 1e-12, "atol": 1e-14}}
    save_json(record, "full_reproduction")
    print(f"OK: wszystkie notebooki, {len(tables)} tabel i testy funkcji. Wyniki zgodne.", flush=True)


def read_json_at(path):
    return json.loads(path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()

"""Uruchomienie wszystkich notebooków w osobnych procesach Pythona."""

import argparse
import json
import os
from pathlib import Path
import sys
import time


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("names", nargs="*", help="Opcjonalne pełne nazwy notebooków")
    parser.add_argument("--html", action="store_true", help="Zapisz również raporty HTML bez kodu")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    for name, folder in {"MPLCONFIGDIR": "matplotlib", "IPYTHONDIR": "ipython",
                         "JUPYTER_RUNTIME_DIR": "jupyter_runtime", "JUPYTER_CONFIG_DIR": "jupyter_config",
                         "JUPYTER_DATA_DIR": "jupyter_data"}.items():
        path = root / "tmp" / folder
        path.mkdir(parents=True, exist_ok=True)
        os.environ[name] = str(path)
    kernel_folder = root / "tmp" / "jupyter_data" / "kernels" / "person-detection"
    kernel_folder.mkdir(parents=True, exist_ok=True)
    (kernel_folder / "kernel.json").write_text(json.dumps({
        "argv": [sys.executable, "-m", "ipykernel_launcher", "-f", "{connection_file}"],
        "display_name": "Python person-detection", "language": "python"}), encoding="utf-8")
    import nbformat
    from nbclient import NotebookClient
    from nbconvert import HTMLExporter
    from src.data import file_sha256
    from src.reporting import output_dir, save_json

    paths = sorted((root / "notebooks").glob("*.ipynb"))
    if args.names:
        missing = set(args.names) - {p.name for p in paths}
        if missing:
            parser.error(f"Nieznane notebooki: {sorted(missing)}")
        paths = [p for p in paths if p.name in args.names]
    reports = root / "outputs" / "reports"
    if args.html:
        reports.mkdir(parents=True, exist_ok=True)
    # Przy wykonaniu jednego poprawionego notebooka zachowaj aktualne wyniki pozostałych.
    record_path = output_dir("tables") / "notebook_execution.json"
    records = []
    if args.names and record_path.exists():
        previous = json.loads(record_path.read_text(encoding="utf-8"))
        for item in previous["notebooks"]:
            path = root / "notebooks" / item["notebook"]
            if item["notebook"] not in args.names and path.exists() and file_sha256(path) == item["sha256"]:
                records.append(item)
    for path in paths:
        print(f"START {path.name}", flush=True)
        start = time.perf_counter()
        notebook = nbformat.read(path, as_version=4)
        client = NotebookClient(notebook, timeout=900, kernel_name="person-detection",
                                resources={"metadata": {"path": str(root / "notebooks")}})
        client.execute()
        nbformat.validate(notebook)
        nbformat.write(notebook, path)
        if args.html:
            exporter = HTMLExporter()
            exporter.exclude_input = True
            exporter.exclude_input_prompt = True
            exporter.exclude_output_prompt = True
            body, _ = exporter.from_notebook_node(notebook)
            (reports / (path.stem + ".html")).write_text(body, encoding="utf-8")
        elapsed = time.perf_counter() - start
        records.append({"notebook": path.name, "sha256": file_sha256(path),
                        "code_cells": sum(c.cell_type == "code" for c in notebook.cells),
                        "seconds": round(elapsed, 2), "status": "OK"})
        print(f"OK {path.name} ({elapsed:.1f} s)", flush=True)
    save_json({"python": sys.version, "interpreter": str(sys.executable),
               "separate_kernels": True,
               "notebooks": sorted(records, key=lambda item: item["notebook"])}, "notebook_execution")
    print("Wszystkie wskazane notebooki wykonano bez błędów.")


if __name__ == "__main__":
    main()

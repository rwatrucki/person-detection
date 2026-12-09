"""Zapis tabel, wykresów i informacji pozwalających odtworzyć analizę."""

import json
import platform
from datetime import datetime, timezone
from importlib.metadata import version

import matplotlib.pyplot as plt
import pandas as pd
from IPython.display import display

from src.data import PROJECT_ROOT, dataset_files, ensure_dataset, file_sha256, load_config


def output_dir(kind: str):
    path = PROJECT_ROOT / load_config()["paths"][kind]
    path.mkdir(parents=True, exist_ok=True)
    return path


def save_table(table, name: str, index=True, kind="tables", **csv_options):
    path = output_dir(kind) / f"{name}.csv"
    table.to_csv(path, encoding="utf-8-sig", index=index, **csv_options)
    return path


def show_table(table, name=None, index=True, rows=None):
    """Pokaż tabelę; opcjonalnie zapisz całość, także gdy pokazujesz tylko początek."""
    display(table if rows is None else table.head(rows))
    return save_table(table, name, index=index) if name else None


def read_table(name, **kwargs):
    return pd.read_csv(output_dir("tables") / f"{name}.csv", **kwargs)


def save_json(value, name, kind="tables"):
    path = output_dir(kind) / f"{name}.json"
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
    return path


def read_json(name, kind="tables"):
    return json.loads((output_dir(kind) / f"{name}.json").read_text(encoding="utf-8"))


def save_figure(fig, name: str, show=True):
    path = output_dir("figures") / f"{name}.png"
    fig.savefig(path, dpi=180, bbox_inches="tight")
    fig.savefig(path.with_suffix(".svg"), bbox_inches="tight")
    if show:
        plt.show()
    plt.close(fig)
    return path


def write_manifest(name: str, splits=("train",), extra=None):
    """Rzeczywiste wersje bibliotek i sumy kontrolne plików źródłowych."""
    folder = ensure_dataset()
    manifest = {
        "source_url": "https://archive.ics.uci.edu/dataset/357/occupancy+detection",
        "source_doi": "10.24432/C5X01N",
        "random_seed": load_config()["random_seed"],
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "files": {split: {"path": str((folder / dataset_files()[split]).relative_to(PROJECT_ROOT)),
                          "sha256": file_sha256(folder / dataset_files()[split])}
                  for split in splits},
        "environment": {"python": platform.python_version(),
                        **{name: version(name) for name in
                           ["numpy", "pandas", "scikit-learn", "matplotlib", "seaborn", "PyYAML"]}},
        "config": load_config(),
        **(extra or {}),
    }
    path = output_dir("tables") / f"{name}_manifest.json"
    path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return path

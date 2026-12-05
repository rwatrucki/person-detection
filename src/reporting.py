"""Zapis tabel, wykresów i informacji pozwalających odtworzyć analizę."""

import json
import platform
from importlib.metadata import version

import matplotlib.pyplot as plt

from src.data import PROJECT_ROOT, dataset_files, ensure_dataset, file_sha256, load_config


def output_dir(kind: str):
    path = PROJECT_ROOT / load_config()["paths"][kind]
    path.mkdir(parents=True, exist_ok=True)
    return path


def save_table(table, name: str):
    path = output_dir("tables") / f"{name}.csv"
    table.to_csv(path, encoding="utf-8-sig")
    return path


def save_figure(fig, name: str):
    path = output_dir("figures") / f"{name}.png"
    fig.savefig(path, dpi=140, bbox_inches="tight")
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

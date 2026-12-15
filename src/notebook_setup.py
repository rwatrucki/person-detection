"""Wspólne ustawienia notebooków; bez odczytu danych i bez uczenia modeli."""

import platform
from importlib.metadata import version

import pandas as pd
import seaborn as sns
from IPython.display import display

from src.data import load_config, set_seed


def initialize_notebook():
    """Ustaw seed, wygląd wykresów i wyświetlanie tabel; pokaż rzeczywiste wersje."""
    config = load_config()
    seed = set_seed()
    sns.set_theme(style="whitegrid", context="notebook", font="DejaVu Sans")
    pd.set_option("display.max_columns", 30)
    pd.set_option("display.max_colwidth", 160)
    pd.set_option("display.precision", 4)
    print("Seed:", seed, "| Python:", platform.python_version())
    display(pd.Series({name: version(name) for name in
                      ["numpy", "pandas", "scikit-learn", "matplotlib", "seaborn", "PyYAML"]},
                     name="wersja").to_frame())
    return config, seed

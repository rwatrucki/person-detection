"""Wspólny odczyt oryginalnych plików Occupancy Detection, bez uczenia transformacji."""

from hashlib import sha256
from pathlib import Path
import random
from zipfile import ZipFile

import numpy as np
import pandas as pd
import yaml

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SENSORS = ["Temperature", "Humidity", "Light", "CO2"]
MEASUREMENTS = SENSORS + ["HumidityRatio"]
EXPECTED_COLUMNS = ["date", *MEASUREMENTS, "Occupancy"]


def load_config() -> dict:
    """Ścieżki i parametry mają jedno źródło: config.yaml w katalogu projektu."""
    config = yaml.safe_load((PROJECT_ROOT / "config.yaml").read_text(encoding="utf-8"))
    settings = config["experiments"]
    if (settings["primary_metric"] != "f1" or settings["probability_threshold"] != 0.5
            or settings["selection_rule"] != "min_sensors_then_max_mean_f1_then_min_std_then_name"):
        raise ValueError("Ten eksperyment obsługuje tylko F1, próg 0,5 i ustaloną regułę wyboru.")
    return config


def set_seed() -> int:
    """To samo ziarno dla random i NumPy; modelom trzeba przekazać random_state=SEED."""
    seed = int(load_config()["random_seed"])
    random.seed(seed)
    np.random.seed(seed)
    return seed


def dataset_files() -> dict[str, str]:
    dataset = load_config()["dataset"]
    return {"train": dataset["training_file"],
            "test_1": dataset["test_files"][0], "test_2": dataset["test_files"][1]}


def verify_dataset(folder: Path) -> Path:
    """Sprawdza bajty plików bez analizowania etykiet."""
    expected = load_config()["dataset"]["sha256"]
    for name in dataset_files().values():
        if file_sha256(folder / name) != expected[name]:
            raise ValueError(f"Niezgodna suma SHA-256 pliku {name} w {folder.name}. Sprawdź dane UCI.")
    return folder


def ensure_dataset() -> Path:
    """Użyj lokalnych plików lub rozpakuj tylko trzy oczekiwane pliki z ZIP.

    Nie pobiera danych z internetu i nie polega na znaczniku .complete.
    Rozpakowanie nie oznacza odczytu etykiet testowych do analizy.
    """
    paths = load_config()["paths"]
    extract_dir = PROJECT_ROOT / paths["extracted_data"]
    raw_dir = PROJECT_ROOT / paths["raw_data"]
    names = list(dataset_files().values())
    if all((extract_dir / name).is_file() for name in names):
        return verify_dataset(extract_dir)
    if all((raw_dir / name).is_file() for name in names):
        return verify_dataset(raw_dir)
    zip_path = raw_dir / "occupancy+detection.zip"
    if not zip_path.is_file():
        raise FileNotFoundError(
            f"Brak danych. Umieść occupancy+detection.zip w {raw_dir} "
            "lub trzy pliki TXT w data/raw/. Instrukcja: data/README.md."
        )
    extract_dir.mkdir(parents=True, exist_ok=True)
    with ZipFile(zip_path) as archive:
        for name in names:
            matches = [item for item in archive.infolist()
                       if not item.is_dir() and Path(item.filename).name == name]
            if len(matches) != 1:
                raise ValueError(f"Archiwum musi zawierać dokładnie jeden plik {name}.")
            destination = extract_dir / name
            if not destination.is_file():
                # Zapis pod ustaloną nazwą; ścieżka z ZIP nie steruje miejscem zapisu.
                destination.write_bytes(archive.read(matches[0]))
    return verify_dataset(extract_dir)


def load_dataset(split: str = "train") -> pd.DataFrame:
    """Wczytaj jeden zbiór, zachowując oryginalną kolejność i identyfikatory.

    Nie scala zbiorów, nie usuwa wierszy i nie uzupełnia braków pomiarów.
    Błędne etykiety, czas, schemat lub nieskończoności zatrzymują analizę.
    """
    files = dataset_files()
    if split not in files:
        raise ValueError(f"Nieznany zbiór {split!r}. Dostępne: {list(files)}")
    path = ensure_dataset() / files[split]
    # Pierwsza kolumna jest ID wiersza, którego nie ma w nagłówku pliku UCI.
    frame = pd.read_csv(path, index_col=0)
    if frame.columns.tolist() != EXPECTED_COLUMNS:
        raise ValueError(f"Nieoczekiwane kolumny w {path.name}: {frame.columns.tolist()}")
    if frame.empty:
        raise ValueError(f"Pusty zbiór: {path.name}")
    frame.index.name = "row_id"
    frame["date"] = pd.to_datetime(frame["date"], errors="raise")
    for column in MEASUREMENTS + ["Occupancy"]:
        frame[column] = pd.to_numeric(frame[column], errors="raise")
    if frame["Occupancy"].isna().any() or not frame["Occupancy"].isin([0, 1]).all():
        raise ValueError(f"Occupancy musi zawierać wyłącznie 0 lub 1: {path.name}")
    if frame["date"].isna().any() or frame["date"].duplicated().any():
        raise ValueError(f"Brakujące lub powtórzone znaczniki czasu: {path.name}")
    if not frame["date"].is_monotonic_increasing:
        raise ValueError(f"Nieuporządkowany czas w {path.name}; sprawdź plik źródłowy.")
    if frame.index.has_duplicates or frame.index.isna().any():
        raise ValueError(f"Brakujące lub powtórzone ID: {path.name}")
    if np.isinf(frame[MEASUREMENTS].to_numpy(dtype=float)).any():
        raise ValueError(f"Nieskończone wartości pomiarów: {path.name}")
    frame["Occupancy"] = frame["Occupancy"].astype("int64")
    return frame


def load_training_data() -> pd.DataFrame:
    """Skrót używany w EDA i feature engineeringu. Odczytuje tylko trening."""
    return load_dataset("train")


def quality_summary(frame: pd.DataFrame) -> pd.Series:
    """Kontrola techniczna bez analizy rozkładu etykiet."""
    delta = frame["date"].diff().dt.total_seconds()
    return pd.Series({
        "wiersze": len(frame), "kolumny": len(frame.columns),
        "braki": int(frame.isna().sum().sum()),
        "duplikaty_wierszy": int(frame.duplicated().sum()),
        "duplikaty_czasu": int(frame["date"].duplicated().sum()),
        "duplikaty_id": int(frame.index.duplicated().sum()),
        "od": frame["date"].min(), "do": frame["date"].max(),
        "czas_rosnacy": frame["date"].is_monotonic_increasing,
        "min_odstep_s": delta.min(), "mediana_odstep_s": delta.median(),
        "max_odstep_s": delta.max(),
    })


def file_sha256(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()

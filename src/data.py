from pathlib import Path
from zipfile import ZipFile

PROJECT_ROOT = Path(__file__).resolve().parent.parent

ZIP_PATH = PROJECT_ROOT / "data" / "raw" / "occupancy+detection.zip"
EXTRACT_DIR = PROJECT_ROOT / "data" / "extracted"


def ensure_dataset() -> Path:
    marker = EXTRACT_DIR / ".complete"

    if marker.exists():
        return EXTRACT_DIR

    if not ZIP_PATH.is_file():
        raise FileNotFoundError(
            f"Dataset not found: {ZIP_PATH}"
        )

    EXTRACT_DIR.mkdir(parents=True, exist_ok=True)

    print("Extracting dataset...")

    with ZipFile(ZIP_PATH) as archive:
        archive.extractall(EXTRACT_DIR)

    marker.touch()

    return EXTRACT_DIR
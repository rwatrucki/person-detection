"""Zebranie kodu i wykonanych wyników do jednego pliku ZIP do konsultacji."""

from datetime import datetime, timezone
import json
from zipfile import ZIP_DEFLATED, ZipFile

from src.data import PROJECT_ROOT, file_sha256
from src.reporting import read_json, save_json
from src.run_notebooks import NOTEBOOKS


def main():
    execution = read_json("notebook_execution")
    reproduction = read_json("full_reproduction")
    if [item["notebook"] for item in execution["notebooks"]] != NOTEBOOKS or not reproduction["unit_tests_passed"]:
        raise RuntimeError("Najpierw wykonaj i sprawdź komplet notebooków.")
    if reproduction["fingerprint"] != read_json("frozen_solutions")["fingerprint"]:
        raise RuntimeError("Powtórzenie dotyczy innego badania.")
    for name, digest in execution["sources"].items():
        if file_sha256(PROJECT_ROOT / name) != digest:
            raise RuntimeError(f"Plik {name} zmienił się po wykonaniu notebooków.")
    for item in execution["notebooks"]:
        if file_sha256(PROJECT_ROOT / "notebooks" / item["notebook"]) != item["sha256"]:
            raise RuntimeError("Notebook zmienił się po wykonaniu. Uruchom go ponownie.")
    names = ["README.md", "config.yaml", "environment.yml", "requirements.txt", "requirements.lock.txt",
             ".gitignore", "data/README.md", "docs/plan_pracy.md", "docs/audyt.md",
             "docs/opis_projektu_dyplomowego.pdf"]
    for pattern in ["src/*.py", "tests/*.py", "outputs/figures/*.png",
                    "outputs/figures/*.svg", "outputs/models/*.joblib", "outputs/reports/*.html",
                    "outputs/tables/*.csv", "outputs/tables/*.json", "outputs/tables/*.txt"]:
        names.extend(p.relative_to(PROJECT_ROOT).as_posix() for p in PROJECT_ROOT.glob(pattern)
                     if p.name != "package_manifest.json")
    names.extend("notebooks/" + name for name in NOTEBOOKS)
    names = sorted(set(names))
    entries = [{"path": name, "bytes": (PROJECT_ROOT / name).stat().st_size,
                "sha256": file_sha256(PROJECT_ROOT / name)} for name in names]
    destination = PROJECT_ROOT / "outputs" / "konsultacje.zip"
    with ZipFile(destination, "w", compression=ZIP_DEFLATED, compresslevel=6) as archive:
        for name in names:
            archive.write(PROJECT_ROOT / name, "person-detection/" + name)
        archive.writestr("person-detection/START.txt",
                         "Materiał obliczeniowy do konsultacji\n\n"
                         "Rozpakuj cały katalog. Najpierw otwórz plik:\n"
                         "outputs/reports/07_ocena_koncowa_i_wnioski.html\n\n"
                         "Nie wymaga uruchamiania Pythona. Szczegóły są w raportach 00–06.\n"
                         "README.md opisuje strukturę, wyniki i sposób odtworzenia.\n"
                         "Wykresy PNG i SVG są w outputs/figures/, tabele w outputs/tables/.\n"
                         "Kod źródłowy, notebooki i testy są dołączone.\n"
                         "Dane źródłowe należy pobrać zgodnie z data/README.md.\n"
                         "Plik pracy DOCX nie jest częścią tego etapu.\n")
        archive.writestr("person-detection/package_contents.json",
                         json.dumps(entries, ensure_ascii=False, indent=2))
    with ZipFile(destination) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("Niepoprawna suma kontrolna pliku w ZIP.")
    save_json({"created_at_utc": datetime.now(timezone.utc).isoformat(),
               "archive": destination.relative_to(PROJECT_ROOT).as_posix(),
               "sha256": file_sha256(destination), "files": len(entries) + 2,
               "raw_data_included": False, "docx_included": False}, "package_manifest")
    print(f"Pakiet: {destination.relative_to(PROJECT_ROOT)}, {destination.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()

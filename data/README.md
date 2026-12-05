# Dane

Źródło: Occupancy Detection, UCI Machine Learning Repository, ID 357.
https://archive.ics.uci.edu/dataset/357/occupancy+detection

Autor: Luis Candanedo. Licencja: CC BY 4.0.
DOI zbioru: https://doi.org/10.24432/C5X01N

Do `data/raw/` wkładamy oryginalne archiwum `occupancy+detection.zip`
albo trzy pliki TXT bez zmiany ich zawartości:
- `datatraining.txt` — zbiór treningowy;
- `datatest.txt` i `datatest2.txt` — dwa zbiory testowe.

Na stronie UCI wybierz Download. Funkcja `ensure_dataset()` w `src/data.py`
używa istniejących plików z `data/extracted/` lub `data/raw/`, a gdy ich nie ma,
rozpakowuje oczekiwane pliki z lokalnego ZIP do `data/extracted/`.
Nie pobiera niczego automatycznie. Kontrola danych i opis źródła są w
`notebooks/00_projekt_i_dane.ipynb`.

Zachowujemy oryginalny podział. Nie łączymy plików w celu losowego podziału.
Modele, parametry, zestawy czujników i progi dobieramy na danych treningowych.

Pliki przetworzone zapisujemy w `processed/`. Danych nie dodajemy do Git.
Sumy SHA-256 plików są zapisywane w `outputs/tables/dane_manifest.json`.
Data pierwotnego pobrania obecnego archiwum nie została zapisana.
Nie utożsamiamy jej z datą uruchomienia notebooka ani czasem modyfikacji pliku.

Notebook 02 (`02_przygotowanie_danych.ipynb`) tworzy `train_features.csv`
i `feature_sets.json` w `processed/`. Są to cechy bez skalowania uczonego na całym zbiorze.
Granice `validation_folds.csv` zapisuje 03.
EDA i feature engineering nie używają testów do wyboru cech lub ustawień.

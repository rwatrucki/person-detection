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

## Kontrola wersji

Przy odczycie `src/data.py` porównuje SHA-256 każdego TXT z `dataset.sha256`
w `config.yaml`. Zmiana nawet jednego bajtu zatrzymuje analizę. W razie błędu
sprawdź też `data/extracted/`, bo komplet plików w tym katalogu ma pierwszeństwo.
Zachowaj starszą kopię oddzielnie. Nie zmieniaj sum, żeby ominąć kontrolę.

SHA-256 użytego ZIP-a wynosi
`4ae3f46aa98eedff564a9f6924d1635173e2fd2c816004342a9be93076d3a81a`.
O wersji danych decydują trzy pliki wewnątrz. Pierwotnej daty pobrania nie zapisano.
Przy samodzielnym pobieraniu zanotuj faktyczną datę.

| Plik | Rola | Liczba pomiarów | Okres w lutym 2015 |
| --- | --- | ---: | --- |
| datatest.txt | test_1 | 2665 | 2–4 lutego |
| datatraining.txt | trening i walidacja | 8143 | 4–10 lutego |
| datatest2.txt | test_2 | 9752 | 11–18 lutego |

Pierwszy test kończy się 4 lutego o 10:43, a trening zaczyna o 17:51.
Pliki nie mają wspólnych znaczników czasu. Źródło nie podaje w plikach strefy czasowej.

## Co powstaje po uruchomieniu?

Notebook 03 zapisuje `processed/train_features.csv` i `processed/feature_sets.json`.
Notebook 04 zapisuje `processed/validation_periods.csv` oraz przypisanie każdego
wiersza w `outputs/tables/validation_membership.csv`. To materiały do kontroli.
Modelowanie ponownie tworzy cechy i podziały z oryginalnego treningu.
Eksport zawiera też datę, indeks i etykietę. Nie przekazuj całej tabeli jako cech.

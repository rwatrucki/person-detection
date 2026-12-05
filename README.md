# Detekcja obecności osób na podstawie czujników środowiskowych

Projekt pracy końcowej ze studiów podyplomowych Data Science — temat 18.

## Cel

Porównanie modeli wykrywających obecność osób na podstawie temperatury,
wilgotności, światła i CO₂ oraz wskazanie minimalnego zestawu czujników
z zachowaniem użytecznej jakości klasyfikacji.

## Stan projektu

Lista 0–12 od prowadzącego jest checklistą kompletności, nie listą 13 plików.
Grupujemy ją w pięciu notebookach, zgodnie ze wzorcową strukturą w opisie pracy:

| Notebook | Zakres | Stan |
| --- | --- | --- |
| [00_projekt_i_dane](notebooks/00_projekt_i_dane.ipynb) | Konfiguracja, odłożenie testów, audyt techniczny, karta zbioru i diagram | Przygotowanie wykonane |
| [01_eda](notebooks/01_eda.ipynb) | EDA i audyt treningu, w tym zależności czasowe | Wykonane |
| [02_przygotowanie_danych](notebooks/02_przygotowanie_danych.ipynb) | Czyszczenie, braki, wartości odstające i cechy | Przygotowanie wykonane |
| [03_modelowanie](notebooks/03_modelowanie.ipynb) | Walidacja, Pipeline, selekcja, modele, strojenie i audyt wycieku | Walidacja i demonstracje gotowe; eksperymenty są szablonem |
| [04_wyniki_i_wykresy](notebooks/04_wyniki_i_wykresy.ipynb) | Interpretacja, koszt, dwa testy, błędy i wnioski | Szablon |

Dokładna [checklista 0–12, wymagania PDF i układ tekstu](docs/plan_pracy.md)
rozróżniają wykonany kod, częściowe przygotowanie i przyszłe wyniki.
Szablony mają puste tabele, nie fikcyjne metryki. Uruchomienie obecnej wersji
03–04 nie uczy klasyfikatorów ani nie ocenia predykcji na testach.

## Środowisko i uruchomienie

Projekt korzysta z **Pythona 3.12**. Lista bibliotek i ich dokładnych wersji
znajduje się w [requirements.txt](requirements.txt). Conda ani mamba nie są
wymagane. Wersje zapisano na podstawie istniejącego środowiska projektu;
instalacja przez pip w świeżym środowisku nie została jeszcze zweryfikowana.

### Instalacja przez pip

Polecenia wykonuj z katalogu projektu. Zalecane jest osobne środowisko,
aby zależności projektu nie kolidowały z innymi projektami.

Windows (PowerShell):

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m jupyterlab
```

Linux / macOS (z zainstalowanym Pythonem 3.12):

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m jupyterlab
```

Nie trzeba aktywować środowiska: polecenia wskazują bezpośrednio jego
interpreter. W JupyterLab otwórz notebook z katalogu `notebooks/`.

### Notebooki w VS Code

Otwórz katalog projektu i zainstaluj rozszerzenia Python i Jupyter.
W notebooku wybierz `Select Kernel`, a następnie interpreter ze środowiska
`.venv` (na Windows: `.venv\Scripts\python.exe`). Możesz użyć także innego
środowiska z Pythonem 3.12 i bibliotekami z `requirements.txt`.

### Opcjonalnie: conda lub mamba

Plik `environment.yml` pozostaje alternatywą dla osób korzystających
z conda-forge:

```powershell
conda env create -f environment.yml
conda activate person-detection
python -m jupyterlab
```

Zamiast `conda` można użyć `mamba`. Plik `environment.yml` nie blokuje
wersji wszystkich bibliotek, więc sam nie gwarantuje tego samego zestawu
wersji co `requirements.txt`.

## Struktura

- `docs/` — wymagania uczelni i dokumentacja projektu.
- `data/raw/`, `data/extracted/`, `data/processed/` — archiwum, dane rozpakowane i przetworzone, poza Git.
- `notebooks/` — pięć etapów 00–04, z oznaczeniem wykonanych części i szablonów.
- `src/data.py` — konfiguracja, wspólny seed, rozpakowanie i odczyt danych oraz audyt techniczny.
- `src/features.py` — kroki czyszczenia, tworzenie cech i zestawy czujników.
- `src/models.py` — podział czasowy, potoki i niedopasowane szablony czterech modeli.
- `src/evaluation.py` — schematy przyszłych tabel walidacji, testów i ważności.
- `src/notebook_setup.py` — wspólny seed, prezentacja wersji i ustawienia notebooków.
- `src/reporting.py` — zapis wykresów, tabel i manifestów z wersjami bibliotek.
- `tests/` — kontrole poprawności odczytu, zależności czujników i ochrony przed wyciekiem.
- `outputs/figures/`, `outputs/tables/`, `outputs/models/` — wyniki kodu.
- `praca/` — tekst pracy i prezentacja.
- `config.yaml` — ścieżki, nazwy plików i ziarno losowości.

Kolejność wykonania: `00` → `01` → `02` → `03` → `04`.
Pełne nazwy i zakresy są w tabeli powyżej. Dawny `02_feature_engineering.ipynb`
został zastąpiony `02_przygotowanie_danych.ipynb`. Jego walidację, demonstrację
skalowania i konstrukcję potoków przeniesiono do 03. Obsługa zapisu wyników
znajduje się w `src/reporting.py`; usunięto zduplikowany moduł `src/outputs.py`.

## Dane i metodyka

Occupancy Detection, UCI ID 357, autor Luis Candanedo, CC BY 4.0.
Źródło i instrukcja pobrania: [data/README.md](data/README.md).

Zachowujemy oryginalny trening i dwa zbiory testowe. Walidacja wewnątrz
treningu jest czasowa: dwa późniejsze okna po 2880 pomiarów, z przerwą 60 pomiarów.
Każda część ucząca i walidacyjna zawiera obie klasy. To roboczy schemat dla
krótkiego szeregu, a nie gwarancja niezależności obserwacji.
Transformacje uczone z danych będą dopasowywane
w potokach wyłącznie na części treningowej. Zbiory testowe nie służą
doborowi modeli, cech ani progów.

Plan modeli: punkt odniesienia DummyClassifier, regresja logistyczna,
drzewo decyzyjne i las losowy. Plan metryk: recall, precision, F1
i balanced accuracy. HumidityRatio jest cechą pochodną temperatury
i wilgotności, a nie dodatkowym fizycznym czujnikiem.

Przygotowano 15 niepustych podzbiorów czterech czujników oraz warianty z kalendarzem
i dopuszczalnym HumidityRatio: łącznie 38 zestawów cech. Reguła wyboru najmniejszego
zestawu dopuszcza spadek średniego walidacyjnego F1 o 0.02 względem najlepszego
wariantu z czterema czujnikami. To umowna tolerancja, zapisana przed modelowaniem
w `config.yaml`. Bez cen urządzeń liczba czujników jest jedynie uproszczeniem kosztu.

## Odtwarzalność

Używamy względnych ścieżek i ziarna losowości z `config.yaml`.
Notebooki najlepiej czytać w podanej kolejności, ale każdy uruchamia się
samodzielnie od początku, bez `%run` poprzedniego notebooka.
Seed ustawia wspólna funkcja `set_seed()`; modelom należy przekazać `random_state=SEED`.
Notebook 00 wykonuje techniczny audyt wszystkich plików, bez analizy rozkładów testów.
EDA i feature engineering odczytują wyłącznie trening.

Wykresy zapisują się w `outputs/figures/`, tabele i manifesty w `outputs/tables/`.
Manifesty `dane_manifest.json`, `eda_manifest.json` i `fe_manifest.json` zawierają
sumy SHA-256 źródeł, seed, konfigurację i rzeczywiste wersje bibliotek.
Notebook 02 zapisuje nieskalowane cechy w `data/processed/train_features.csv`,
listę wariantów w `feature_sets.json`. Notebook 03 zapisuje granice walidacji
w `validation_folds.csv` i manifest przygotowania `modelowanie_przygotowanie_manifest.json`.
Szablony nie zapisują pustych tabel pod nazwami sugerującymi gotowe wyniki modeli.
Do modelu wybieramy wyłącznie kolumny określone przez dany wariant, bez daty,
ID i etykiety. Skalowanie oraz imputacja mają być uczone wewnątrz każdego folda.

Notebooki sprawdzamy od początku w osobnych kernelach Pythona 3.12 w istniejącym
środowisku projektu. To kontrola kodu przygotowania i bezpiecznego wykonania szablonów,
nie wykonanie modelowania ani potwierdzenie odtwarzalności w świeżym środowisku.
Instalacja `requirements.txt` od zera pozostaje do weryfikacji przed oddaniem.

Testy funkcji pomocniczych można uruchomić z katalogu projektu:

```powershell
python -m unittest discover -s tests -v
```

## Wykorzystanie AI

AI wspiera organizację projektu, programowanie i wyjaśnianie metod.
Wyniki muszą pochodzić z wykonania kodu; autor samodzielnie opracowuje
tekst pracy i odpowiada za jego treść zgodnie z wymaganiami uczelni.

# Detekcja obecności osób na podstawie czujników środowiskowych

Projekt pracy końcowej ze studiów podyplomowych Data Science — temat 18.

## Cel

Porównanie modeli wykrywających obecność osób na podstawie temperatury,
wilgotności, światła i CO₂ oraz wskazanie minimalnego zestawu czujników
z zachowaniem użytecznej jakości klasyfikacji.

## Stan projektu

Pozyskano dane i wykonano ich kontrolę w `notebooks/00_load_data.ipynb`.
Analiza treningu znajduje się w `notebooks/01_eda.ipynb`: rozkłady klas
i pomiarów, przebiegi czasowe, korelacje i autokorelacja. Modele nie zostały
jeszcze wytrenowane. Następny etap to przygotowanie walidacji czasowej.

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
- `notebooks/` — kolejne etapy analizy, dodawane w miarę realizacji.
- `src/` — funkcje wielokrotnego użytku, dodawane w miarę realizacji.
- `outputs/figures/`, `outputs/tables/`, `outputs/models/` — wyniki kodu.
- `praca/` — tekst pracy i prezentacja.
- `config.yaml` — ścieżki, nazwy plików i ziarno losowości.

Planowana kolejność notebooków:
1. `00_load_data.ipynb`
2. `01_eda.ipynb`
3. `02_przygotowanie_danych.ipynb`
4. `03_modelowanie.ipynb`
5. `04_wyniki_i_wykresy.ipynb`

## Dane i metodyka

Occupancy Detection, UCI ID 357, autor Luis Candanedo, CC BY 4.0.
Źródło i instrukcja pobrania: [data/README.md](data/README.md).

Zachowujemy oryginalny trening i dwa zbiory testowe. Walidacja wewnątrz
treningu będzie czasowa. Transformacje uczone z danych będą dopasowywane
w potokach wyłącznie na części treningowej. Zbiory testowe nie służą
doborowi modeli, cech ani progów.

Plan modeli: punkt odniesienia DummyClassifier, regresja logistyczna,
drzewo decyzyjne i las losowy. Plan metryk: recall, precision, F1
i balanced accuracy. HumidityRatio jest cechą pochodną temperatury
i wilgotności, a nie dodatkowym fizycznym czujnikiem.

## Odtwarzalność

Używamy względnych ścieżek i ziarna losowości z `config.yaml`.
Notebooki należy wykonywać od początku w podanej kolejności.
Notebook EDA zapisuje wykresy `outputs/figures/eda_*.png`, tabele
`outputs/tables/eda_*.csv` oraz `eda_manifest.json` z sumą kontrolną treningu
i rzeczywistymi wersjami bibliotek. Nie wczytuje zbiorów testowych.
Wyniki EDA są opisowe; nie ma jeszcze wyników modelowania.
Notebook EDA zweryfikowano na Pythonie 3.14.0; dokładne wersje tego wykonania
są w manifeście. Zgodność z deklarowanym środowiskiem Python 3.12
i `requirements.txt` wymaga jeszcze osobnej weryfikacji.

## Wykorzystanie AI

AI wspiera organizację projektu, programowanie i wyjaśnianie metod.
Wyniki muszą pochodzić z wykonania kodu; autor samodzielnie opracowuje
tekst pracy i odpowiada za jego treść zgodnie z wymaganiami uczelni.

# Detekcja obecności osób na podstawie czujników środowiskowych

Projekt pracy końcowej ze studiów podyplomowych Data Science — temat 18.

## Cel

Porównanie modeli wykrywających obecność osób na podstawie temperatury,
wilgotności, światła i CO₂ oraz wskazanie minimalnego zestawu czujników
z zachowaniem użytecznej jakości klasyfikacji.

## Stan projektu

Przygotowano strukturę projektu i konfigurację. Dane nie zostały jeszcze
pobrane, a modele nie zostały wytrenowane. Następny etap to notebook
pozyskania i kontroli danych.

## Środowisko i uruchomienie (Windows PowerShell)

Polecenia wykonuj z katalogu projektu:

```powershell
mamba env create -f environment.yml
mamba activate person-detection
```

Środowisko projektu: `person-detection`, Python 3.12, pakiety z conda-forge.
Lista zależności znajduje się w `environment.yml`. Środowisko jest tworzone
w katalogu środowisk Miniforge, poza repozytorium i OneDrive.

W VS Code otwórz katalog `person-detection` i zainstaluj polecane rozszerzenia
Python i Jupyter. Naciśnij `Ctrl+Shift+P`, wybierz `Python: Select Interpreter`,
a następnie środowisko `person-detection`. Jeśli nie pojawi się na liście,
wybierz `Enter interpreter path` i wskaż
`C:\Users\radwa\miniforge3\envs\person-detection\python.exe`.
W notebookach wybierz również to środowisko przez `Select Kernel`.

Jeśli `mamba` nie jest dostępna w terminalu PowerShell, utwórz środowisko
w Miniforge Prompt albo uruchom z katalogu projektu:

```powershell
& "$env:USERPROFILE\miniforge3\condabin\mamba.bat" env create -f environment.yml
```

Opcjonalnie JupyterLab można uruchomić poleceniem
`mamba run -n person-detection jupyter lab`.
Plik `environment.yml` określa zależności, ale nie blokuje wszystkich wersji.
Po instalacji dokładny zestaw pakietów na Windows można zapisać poleceniem
`mamba list -n person-detection --explicit > environment-win-64.lock.txt`.
Tak utworzony plik pozwala odtworzyć środowisko poleceniem
`mamba create -n person-detection -f environment-win-64.lock.txt`.

## Struktura

- `docs/` — wymagania uczelni i dokumentacja projektu.
- `data/raw/`, `data/processed/` — dane źródłowe i przetworzone, poza Git.
- `notebooks/` — kolejne etapy analizy, dodawane w miarę realizacji.
- `src/` — funkcje wielokrotnego użytku, dodawane w miarę realizacji.
- `outputs/figures/`, `outputs/tables/`, `outputs/models/` — wyniki kodu.
- `praca/` — tekst pracy i prezentacja.
- `config.yaml` — ścieżki, nazwy plików i ziarno losowości.

Planowana kolejność notebooków:
1. `00_pozyskanie_danych.ipynb`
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
Instrukcję odtworzenia wyników i podsumowanie rezultatów uzupełnimy
po wykonaniu eksperymentów. Obecnie nie ma wyników analizy.

## Wykorzystanie AI

AI wspiera organizację projektu, programowanie i wyjaśnianie metod.
Wyniki muszą pochodzić z wykonania kodu; autor samodzielnie opracowuje
tekst pracy i odpowiada za jego treść zgodnie z wymaganiami uczelni.

# Detekcja obecności osób na podstawie czujników środowiskowych

Projekt pracy końcowej ze studiów podyplomowych Data Science — temat 18.

## Cel

Porównanie modeli wykrywających obecność osób na podstawie temperatury,
wilgotności, światła i CO₂ oraz wskazanie minimalnego zestawu czujników
z zachowaniem użytecznej jakości klasyfikacji.

## Stan projektu

Przygotowano od nowa trzy notebooki z opisami kroków i wnioskami z obliczeń:

1. [00_projekt_i_dane.ipynb](notebooks/00_projekt_i_dane.ipynb) — opis tematu 18,
   cele, źródło i słownik danych, odłożenie testów, audyt oraz karta zbioru.
2. [01_eda.ipynb](notebooks/01_eda.ipynb) — analiza treningu: klasy, rozkłady,
   czas, braki, wartości odstające, korelacje i autokorelacja.
3. [02_feature_engineering.ipynb](notebooks/02_feature_engineering.ipynb) —
   czyszczenie przez `.pipe`, walidacja czasowa, ćwiczenie z imputacji,
   cechy kalendarzowe, zestawy czujników, konstrukcja Pipeline i audyt wycieku.

Modele nie zostały wytrenowane. Następny etap to ich porównanie i strojenie,
interpretacja ważności cech oraz końcowa ocena na obu odłożonych testach.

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
- `src/data.py` — konfiguracja, wspólny seed, rozpakowanie i odczyt danych oraz audyt techniczny.
- `src/features.py` — kroki czyszczenia, tworzenie cech, zestawy czujników, podział czasowy i potoki.
- `src/reporting.py` — zapis wykresów, tabel i manifestów z wersjami bibliotek.
- `tests/` — kontrole poprawności odczytu, zależności czujników i ochrony przed wyciekiem.
- `outputs/figures/`, `outputs/tables/`, `outputs/models/` — wyniki kodu.
- `praca/` — tekst pracy i prezentacja.
- `config.yaml` — ścieżki, nazwy plików i ziarno losowości.

Kolejność notebooków (03 i 04 pozostają planem):

1. `00_projekt_i_dane.ipynb`
2. `01_eda.ipynb`
3. `02_feature_engineering.ipynb`
4. `03_modelowanie.ipynb`
5. `04_wyniki_i_wykresy.ipynb`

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
listę wariantów w `feature_sets.json` i granice walidacji w `validation_folds.csv`.
Do modelu wybieramy wyłącznie kolumny określone przez dany wariant, bez daty,
ID i etykiety. Skalowanie oraz imputacja mają być uczone wewnątrz każdego folda.

Wszystkie trzy notebooki wykonano od początku w osobnych kernelach na Pythonie
3.12.15 w istniejącym środowisku projektu. Przeszło 11 testów funkcji pomocniczych
oraz kontrole zapisu i ponownego odczytu cech. Wersje użytych bibliotek są
w manifestach; instalacja `requirements.txt` w świeżym środowisku pozostaje
niezweryfikowana.

Testy funkcji pomocniczych można uruchomić z katalogu projektu:

```powershell
python -m unittest discover -s tests -v
```

## Wykorzystanie AI

AI wspiera organizację projektu, programowanie i wyjaśnianie metod.
Wyniki muszą pochodzić z wykonania kodu; autor samodzielnie opracowuje
tekst pracy i odpowiada za jego treść zgodnie z wymaganiami uczelni.

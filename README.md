# Temat 18: Detekcja obecności osób na podstawie czujników środowiskowych

Na podstawie temperatury, wilgotności, światła i CO₂ przewiduję, czy w pokoju jest ktoś obecny. Sprawdzam też, ile rodzajów pomiaru wystarczy do wykrywania obecności.

## Dane

Używam zbioru Occupancy Detection (Luis Candanedo, 2016, UCI nr 357, licencja CC BY 4.0, DOI `10.24432/C5X01N`). Zbiór zawiera 20 560 pomiarów z jednego pomieszczenia. Zachowuję oryginalny podział na trening i dwa testy. [Źródło danych](https://doi.org/10.24432/C5X01N) · [Instrukcja pobrania](data/README.md)

## Uruchomienie

1. Zainstaluj Python 3.12.16. Instrukcja jest dla Windows x64 i PowerShella.
2. Pobierz archiwum `occupancy+detection.zip` i zapisz je w `data/raw/`.
3. Otwórz PowerShell w katalogu repozytorium i wykonaj poniższe polecenia.

```powershell
py -3.12 -m venv .venv-audyt
$python = ".\.venv-audyt\Scripts\python.exe"
& $python --version
& $python -m pip install --require-hashes -r requirements.lock.txt
& $python -m src.run_notebooks --html
```

Skrypt wykonuje notebooki od 00 do 07. W `outputs/` powstają wykresy, tabele, modele i raporty HTML. Wygenerowane pliki są domyślnie ignorowane przez Git. Materiały wybrane do pracy można dodać pojedynczo.

Aby sprawdzić odtwarzalność, po pierwszym przebiegu uruchom poniższe polecenie.

```powershell
& $python -m src.reproduce
```

Skrypt liczy wyniki od nowa w osobnym katalogu, porównuje tabele i uruchamia testy. Raport zapisuje w `outputs/tables/full_reproduction.json`.


## Struktura projektu

- `notebooks/` zawiera kolejne etapy. Notebooki 00–04 opisują dane i przygotowanie, 05 porównuje modele, 06 wyjaśnia ich działanie, a 07 przedstawia ocenę i wnioski.
- `src/` zawiera kod wspólny dla notebooków. Parametry i podział czasowy są zapisane w `config.yaml`.

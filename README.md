# Temat 18: Detekcja obecności osób na podstawie czujników środowiskowych

Na podstawie temperatury, wilgotności, światła i CO₂ przewiduję, czy w pokoju jest ktoś obecny. Sprawdzam też, ile rodzajów pomiaru wystarczy do wykrywania obecności.

## Dane

Używam zbioru Occupancy Detection (Luis Candanedo, 2016, UCI nr 357, licencja CC BY 4.0, DOI `10.24432/C5X01N`). Zbiór zawiera 20 560 pomiarów z jednego pomieszczenia. Zachowuję oryginalny podział na trening i dwa testy. [Źródło danych](https://doi.org/10.24432/C5X01N) · [Instrukcja pobrania](data/README.md)

## Uruchomienie na Windows x64

Potrzebujesz programu Git, dostępu do repozytorium i narzędzia [uv](https://docs.astral.sh/uv/getting-started/installation/). Jeśli nie masz `uv`, w PowerShellu wpisz `winget install --id=astral-sh.uv -e`, a potem otwórz PowerShell ponownie.

W katalogu, w którym chcesz zapisać projekt, wykonaj poniższe polecenia. Jeśli masz już kopię projektu, otwórz jej katalog i pomiń pierwsze dwie linie.

```powershell
git clone https://github.com/rwatrucki/person-detection.git
Set-Location person-detection

uv --system-certs venv --python 3.12.16 .venv-audyt
$python = ".\.venv-audyt\Scripts\python.exe"
uv --system-certs pip install --python $python --require-hashes -r requirements.lock.txt

$zip = "data/raw/occupancy+detection.zip"
if (-not (Test-Path -LiteralPath $zip)) {
    Invoke-WebRequest -UseBasicParsing -Uri "https://archive.ics.uci.edu/static/public/357/occupancy+detection.zip" -OutFile $zip
}

& $python -m src.run_notebooks --html
```

`uv` przygotuje osobne środowisko i w razie potrzeby pobierze Pythona 3.12.16. PowerShell pobierze dane z UCI, jeśli w katalogu `data/raw/` brakuje archiwum. Projekt sprawdzi sumy kontrolne plików i wykona notebooki od 00 do 07.

**Wyniki** znajdziesz w `outputs/reports/07_ocena_koncowa_i_wnioski.html`. Otwórz ten plik w przeglądarce. Wykresy, tabele i modele również trafiają do `outputs/`. Git pomija te pliki.

## Sprawdzenie odtwarzalności

Po pierwszym uruchomieniu wykonaj w katalogu projektu polecenie poniżej.

```powershell
& ".\.venv-audyt\Scripts\python.exe" -m src.reproduce
```

Skrypt liczy wyniki od nowa w osobnym katalogu, porównuje tabele i uruchamia testy. Raport zapisuje w `outputs/tables/full_reproduction.json`.

## Struktura projektu

- `notebooks/` zawiera kolejne etapy. Notebooki 00–04 opisują dane i przygotowanie, 05 porównuje modele, 06 wyjaśnia ich działanie, a 07 przedstawia ocenę i wnioski.
- `src/` zawiera kod wspólny dla notebooków. Parametry i podział czasowy są zapisane w `config.yaml`.
- [Plan pracy i proponowana bibliografia](docs/plan_pracy.md) łączą rozdziały pracy z odpowiednimi notebookami.

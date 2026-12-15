# Detekcja obecności osób na podstawie czujników środowiskowych

Projekt dyplomowy Data Science. Na podstawie temperatury, wilgotności, światła i CO₂ przewiduję, czy w pokoju jest ktoś obecny. Sprawdzam też, ile rodzajów pomiaru wystarczy do wykrywania obecności. [Opis pracy dyplomowej, temat 18](docs/opis_projektu_dyplomowego.pdf)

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

## Główne wyniki

Porównuję modele w dwóch podziałach czasowych treningu. Główną miarą jest F1 dla klasy „obecność”. Wybrane warianty oceniam osobno na obu oryginalnych testach.

| Rozwiązanie | Średnie F1 walidacji | F1 test 1 | F1 test 2 |
| --- | ---: | ---: | ---: |
| Model bazowy „zawsze pusto” | 0,0000 | 0,0000 | 0,0000 |
| Regresja logistyczna, cztery pomiary i kalendarz | 0,9672 | 0,9709 | 0,9857 |
| Drzewo decyzyjne, cztery pomiary | 0,9777 | 0,9709 | 0,9838 |
| Las losowy, cztery pomiary | 0,9374 | 0,9418 | 0,9566 |
| **Regresja logistyczna, światło i kalendarz** | **0,9888** | **0,9715** | **0,9867** |

Najwyższe F1 w walidacji wyniosło **0,9892** dla regresji wykorzystującej wilgotność, światło i kalendarz. Dla tego wariantu podaję wyłącznie wynik walidacji. Najmniejszy zestaw spełniający przyjęte kryterium potrzebuje **pomiaru światła i zegara**. Liczba rodzajów pomiaru służy jako przybliżenie kosztu. Wyniki dotyczą jednego pokoju i krótkiego okresu. Test 1 przypada przed treningiem, a test 2 po nim. [Ocena i wnioski](notebooks/07_ocena_koncowa_i_wnioski.ipynb)

## Struktura projektu

- `notebooks/` zawiera kolejne etapy. Notebooki 00–04 opisują dane i przygotowanie, 05 porównuje modele, 06 wyjaśnia ich działanie, a 07 przedstawia ocenę i wnioski.
- `src/` zawiera kod wspólny dla notebooków. Parametry i podział czasowy są zapisane w `config.yaml`.
- Szczegóły metody, ograniczeń i weryfikacji są w dokumentacji. [Plan pracy](docs/plan_pracy.md) · [Raport audytu](docs/audyt.md)

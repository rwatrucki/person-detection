# Detekcja obecności osób na podstawie czujników środowiskowych

Temat 18, projekt końcowy na studiach podyplomowych Data Science.

**Obliczenia do konsultacji wykonane — 8 grudnia 2026 r.**
Modelowanie, porównanie czujników, ważność cech, dwa testy i analiza błędów
zawierają rzeczywiste wyniki. Tekst pracy w DOCX pozostaje do własnego opracowania.

## Wyniki

Porównano 495 kandydatów w dwóch podziałach czasowych (990 dopasowań).
Najwyższe średnie F1 ze wszystkich wariantów to **0.9892**:
regresja logistyczna, wilgotność + światło + kalendarz.
Najlepszy wariant z czterema czujnikami to **drzewo**, F1 **0.9777**.
Według ustalonej reguły najmniejszy zestaw to **światło + kalendarz** z regresją,
F1 walidacyjne **0.9888**. Kalendarz zakłada dostęp do zegara.

| Rozwiązanie ustalone przed testami | F1 test_1 | F1 test_2 |
| --- | ---: | ---: |
| Stała odpowiedź: brak osób | 0.0000 | 0.0000 |
| Regresja, cztery czujniki + kalendarz | 0.9709 | 0.9857 |
| Drzewo, cztery czujniki | 0.9709 | 0.9838 |
| Las, cztery czujniki | 0.9418 | 0.9566 |
| Regresja, światło + kalendarz | 0.9715 | 0.9867 |

Wyboru dokonano na walidacji. Po testach nie wybierano nowego modelu i nie
zmieniano parametrów. Pierwszy test obejmuje czas wcześniejszy od treningu,
drugi późniejszy. Wyniki dotyczą jednego pomieszczenia i krótkiego okresu;
nie potwierdzają działania w dowolnym budynku. Liczba czujników upraszcza
koszt — nie zebrano cen urządzeń i nie wyznaczono najniższej ceny w złotych.

## Materiał do konsultacji

Najpierw otwórz [07 — ocena i wnioski](notebooks/07_ocena_koncowa_i_wnioski.ipynb).
Wersja bez uruchamiania Pythona: [raport HTML](outputs/reports/07_ocena_koncowa_i_wnioski.html).
Szczegóły: [05 — porównanie](notebooks/05_porownanie_modeli.ipynb),
[06 — interpretacja](notebooks/06_interpretacja.ipynb) i [plan pracy](docs/plan_pracy.md).

Wyniki są w `outputs/tables/`, wykresy w `outputs/figures/` (PNG i SVG),
ustalone potoki w `outputs/models/`, a raporty HTML w `outputs/reports/`.
`model_validation.csv` zawiera wynik każdego podziału, `model_summary.csv`
wyniki kandydatów, `selected_solutions.csv` wybór, `feature_effects.csv`
porównania cech, `importance_validation.csv` ważności, `test_results.csv`
końcowe metryki, a `test_errors.csv` wszystkie błędne minuty.

## Notebooki

| Notebook | Zakres | Punkty listy 0–12 |
| --- | --- | --- |
| [00_projekt_i_dane](notebooks/00_projekt_i_dane.ipynb) | Cel, źródło, podział oryginalny i kontrola danych | 0–2, 12 |
| [01_eda](notebooks/01_eda.ipynb) | Poznanie treningu, rozkłady i zależności w czasie | 2, 4–5 |
| [02_czyszczenie_i_braki](notebooks/02_czyszczenie_i_braki.ipynb) | Czyszczenie, ćwiczenie uzupełniania braków i decyzje o wartościach skrajnych | 3–5 |
| [03_tworzenie_cech](notebooks/03_tworzenie_cech.ipynb) | Cechy kalendarzowe, HumidityRatio i 38 zestawów | 6, 9 |
| [04_podzial_czasowy_i_potoki](notebooks/04_podzial_czasowy_i_potoki.ipynb) | Kolejność czasu, skala i przygotowanie potoków | 7, 9 |
| [05_porownanie_modeli](notebooks/05_porownanie_modeli.ipynb) | Model bazowy, strojenie, czujniki i zapis rozwiązań | 7–9 |
| [06_interpretacja](notebooks/06_interpretacja.ipynb) | Ważność przez przemieszanie, współczynniki i drzewo | 10 |
| [07_ocena_koncowa_i_wnioski](notebooks/07_ocena_koncowa_i_wnioski.ipynb) | Dwa testy, błędy, odpowiedzi i ograniczenia | 9, 11–12 |

Podział ułatwia czytanie etapów z dodatkowej listy do feature engineering.
Punkty 0–12 pozostają listą kompletności, nie liczbą wymaganych notebooków.
Notebooki używają wspólnych funkcji; nie uruchamiają się przez `%run` innego notebooka.
Każdy ma osobną sesję Pythona. Etapy 06–07 potrzebują zapisanych wyników z 05;
czytaj i uruchamiaj je w kolejności 00 → 07.

## Wspólny kod w src

- `data.py`: konfiguracja, ziarno losowości, odczyt i kontrola plików.
- `cleaning.py`: stałe reguły czyszczenia i ćwiczenie z uzupełniania braków.
- `analysis.py`: tabele opisujące trening.
- `features.py`: tworzenie cech i zestawów czujników.
- `validation.py`: wspólne podziały czasu i kontrole dostępności cech.
- `models.py`: budowa potoków przygotowania danych i modeli.
- `experiments.py`: porównanie parametrów, wybór i zapis modeli.
- `evaluation.py`: metryki, wybór najmniejszego zestawu i tabele błędów.
- `interpretation.py`: ważności i współczynniki na walidacji.
- `final_evaluation.py`: ocena zapisanych modeli na dwóch testach.
- `plotting.py`: wszystkie funkcje rysujące wykresy.
- `reporting.py`: pokazywanie, odczyt i zapis tabel, wykresów oraz plików JSON.
- `consultation.py`: odpowiedzi obliczane z tabel wynikowych.
- `notebook_setup.py`: wspólne ustawienia notebooków i wersje bibliotek.
- `run_notebooks.py`: wykonanie notebooków i eksport do HTML.
- `reproduce.py`: pełne powtórzenie od danych źródłowych w osobnym katalogu.
- `package_consultation.py`: zebranie kodu i wyników do ZIP-a.

## Uruchomienie

Projekt sprawdzono w nowym środowisku **Python 3.12.16**. Polecenia PowerShell,
wykonywane z katalogu projektu:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m src.run_notebooks --html
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Python 3.12 musi być wcześniej zainstalowany. Istniejące środowisko projektu
jest w `.venv/`; przy ponownym uruchomieniu pomiń jego tworzenie i instalację.
W VS Code wybierz `.venv/Scripts/python.exe` jako środowisko notebooka.
Opcjonalnie uruchom JupyterLab: `.\.venv\Scripts\python.exe -m jupyterlab`.

Na Linux/macOS utwórz środowisko przez `python3.12 -m venv .venv` i użyj
`.venv/bin/python` zamiast ścieżki Windows. `environment.yml` jest alternatywą
dla conda; dokładne wersje bezpośrednich zależności są w `requirements.txt`.
Pełna lista zablokowanych zależności jest w `requirements.lock.txt`.

Dane: umieść lokalny ZIP lub trzy pliki TXT zgodnie z [instrukcją](data/README.md).
Kod nie pobiera ich automatycznie. Dane i lokalne środowisko nie trafiają do Git.

## Zasady obliczeń i odtwarzania

Oryginalny trening i dwa testy pozostają rozdzielone. Dwa przedziały
sprawdzania w treningu mają po 2880 pomiarów, z przerwą 60 pomiarów.
Każda część zawiera obie klasy. Uzupełnianie braków i skala są uczone
wewnątrz potoku wyłącznie na wcześniejszych danych.

Główna miara: F1 obecności. Dodatkowe: precyzja, czułość i balanced accuracy.
Próg 0,5 pozostaje stały. `HumidityRatio` jest cechą pochodną; można ją użyć
tylko z temperaturą i wilgotnością. Reguła z `config.yaml` dopuszcza spadek
średniego F1 o 0,02 wobec najlepszego wariantu z czterema czujnikami.
To umowna tolerancja, a nie dowód równej jakości lub gotowości do wdrożenia.

W poprzedniej wersji wykonano techniczny audyt testów, zanim powstały modele.
Nie służył do wyboru cech i parametrów. Odstępstwo od ścisłej zasady, aby
wcześniej w ogóle nie otwierać testów, jest opisane w notebooku 00.

Identyfikacja badania obejmuje sumy danych treningowych, kodu obliczeń,
konfigurację i wersje bibliotek. Niezmienione porównanie odczytuje zapisane wyniki;
przerwane może dokończyć. Lista `frozen_solutions.json` powstała przed testami.
Końcowy zapis `final_evaluation_record.json` identyfikuje testy i wyniki.
Zmiana modelu lub ustawień nie nadpisuje zakończonego badania.

Aby ponownie wykonać wszystkie dopasowania, użyj osobnej kopii projektu
z tym samym kodem i danymi, bez plików w `outputs/`. Nie używaj obejrzanych
testów do kolejnego doboru modelu. Pełne wykonanie w świeżym środowisku
dotyczy tego samego ustalonego badania, a nie nowej selekcji.

Manifesty zawierają rzeczywiste wersje bibliotek i sumy kontrolne plików.
Raport `outputs/tables/notebook_execution.json` zawiera wynik wykonania
każdego notebooka w osobnej sesji.

Sprawdzono wszystkie osiem notebooków i 17 testów funkcji. Pełne powtórzenie
w osobnym katalogu, bez wcześniejszych wyników, ponownie wykonało 990 dopasowań
głównego porównania. Wszystkie 26 sprawdzanych tabel jest zgodnych z pierwszym
przebiegiem. Dowód: `outputs/tables/full_reproduction.json` i `unit_tests.txt`.
Taką kontrolę wykonuje polecenie `.\.venv\Scripts\python.exe -m src.reproduce`.

## Dane i wykorzystanie AI

Occupancy Detection, UCI ID 357, Luis Candanedo, licencja CC BY 4.0.
Pochodzenie, DOI i ograniczenia: [data/README.md](data/README.md).
Pierwotna data pobrania nie została zapisana.

AI wspierało organizację projektu, kod i opisy obliczeń. Wyniki pochodzą
z wykonania kodu. Autor samodzielnie opracowuje tekst pracy i odpowiada za
rozumienie zastosowanych metod. Plik `praca/praca_koncowa.docx` nie był
aktualizowany w ramach tego etapu.

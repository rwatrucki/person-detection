# Audyt projektu detekcji obecności

15 grudnia 2026 r. Wersja wyjściowa `7018462`, gałąź `audyt/odtwarzalnosc`.
Zakres wyznaczają [wymagania uczelni](opis_projektu_dyplomowego.pdf), w szczególności
temat 18, poziom podstawowy, zasady dotyczące kodu i załącznik B.
[Instrukcja uruchomienia](../README.md) podaje też kolejność notebooków i zadania skryptów.

**Najważniejszy wynik.** Kontrolne obliczenia potwierdziły wcześniejsze metryki.
Nie znalazłem przecieku etykiety do cech ani strojenia na testach w badanym kodzie.
Zostawiłem modele, siatki parametrów, ziarno 42, oba podziały, próg 0,5
i regułę redukcji. Poprawki dotyczą dostępności wejść, kontroli plików,
uruchamiania i wyjaśniania wyników.

## Potwierdzone problemy i poprawki

| Miejsce przed zmianą | Co sprawdziłem i jaki był skutek | Co zmieniłem |
| --- | --- | --- |
| `src/features.py`, `make_features` i `src/final_evaluation.py`, pętla po modelach | Dla samego światła i daty wystąpił `KeyError`. Funkcja żądała również temperatury, wilgotności, CO₂ i HumidityRatio. Potok je odrzucał, więc wynik nie był skutkiem użycia dodatkowych czujników. | Funkcja przyjmuje wariant. Ocena przygotowuje dokładnie potrzebne kolumny bez etykiety. Sprawdziłem wszystkie 38 schematów i osobno wszystkie predykcje wariantu minimalnego. |
| `src/data.py`, `ensure_dataset` | Pierwszeństwo miały stare rozpakowane TXT. Wcześniejszy odczyt nie porównywał ich z ustaloną wersją. W tej kopii były poprawne. | Każdy komplet przechodzi kontrolę SHA-256 z `config.yaml`. Test zmienionego pliku działa na kopii tymczasowej. |
| `src/final_evaluation.py`, `evaluate_frozen_solutions` | Sprawdzano kolejność wewnątrz plików, ale nie granice między nimi. Nakładania czasu w danych nie było. | Przed predykcją wymagam, żeby cały test 1 był przed treningiem, a test 2 po nim. |
| `src/experiments.py`, `predict_binary` oraz `src/evaluation.py`, `choose_solutions` | Kod predykcji czytał próg z YAML, a zapis wyników wpisywał zawsze 0,5. Również nazwa metryki i reguły mogły nie odpowiadać implementacji. Obecne wartości były zgodne. | Konfiguracja odrzuca ustawienia sprzeczne z tym eksperymentem. Nie dobierałem nowego progu. |
| `src/run_notebooks.py`, lista plików, dawny `02_przygotowanie_danych`, `data/README.md` | Wykonało się dziewięć notebooków zamiast ośmiu. Obie wersje 02 zapisywały tę samą symulację, dawna 02 i 03 te same cechy. Powstawał też nieaktualny `fe_manifest.json`. Instrukcja wskazywała dawny eksport. | Jawna lista 00–07, osobne kernele i wyczyszczenie starych wyników komórek. Starszy notebook z opisem historycznym w `notebooks/archiwum/`. Nie jest wejściem ani częścią paczki. Skrypty robocze i stare kopie w `tmp/` pozostają poza analizą. |
| `src/experiments.py`, `run_validation` i `freeze_solutions` | Ponowny odczyt CSV zmieniał ostatnie cyfry. Pośredni eksport JSON skracał średnie do 10 miejsc po przecinku. Zmieniało to różnicę test minus walidacja. | Odczyt CSV z zachowaniem precyzji i bezpośredni zapis listy rekordów. |
| Notebooki 06–07, odczyt wyboru i drzewa | Sam identyfikator kodu nie wykrywał podmiany tabeli wyboru. W 06 drzewo wczytywano bez sprawdzenia pliku. | Sprawdzam sumy trzech tabel walidacji i drzewa. Suma wykrywa zmianę względem własnego zapisu. Modele należy otwierać tylko z zaufanego źródła. |
| `src/reporting.py`, `run_notebooks.py`, pliki w Git | Wyniki komórek i raporty ujawniały lokalne ścieżki. Zastąpienie CRLF przez LF zmieniało sumy tabel i kodu. Link do PDF w HTML prowadził o jeden katalog za blisko. | Względne ścieżki, nazwa interpretera bez katalogu użytkownika, stałe końce linii, odnośnik z katalogu raportów. Rejestr uruchomienia obejmuje kod, YAML, blokadę wersji i notebooki. |
| `src/package_consultation.py`, lista plików i `docs/plan_pracy.md` | Skrypt wymagał ośmiu notebooków, a dostawał dziewięć. Wymagał też pliku Mermaid usuniętego w `7018462`. | Paczka korzysta z listy wykonania, dołącza raport audytu, a plan wskazuje istniejący diagram w PNG i SVG. |
| `src/plotting.py`, diagram, autokorelacja, porównania | Strzałki były białe na białym tle. Legendy zasłaniały część słupków, a etykiety odstępów trudno było odczytać. | Ciemne strzałki, legendy poza słupkami, jednostka przesunięcia w wierszach, opis punktów i kresek. |
| Notebooki 00–07, `src/consultation.py` | Powtarzały się listy wymagań, zbędne importy i opisy planowanych kroków. Nie było jasne, dlaczego najlepszy wariant ogółem nie ma wyniku testowego. | Skróciłem opisy, dodałem przykłady, rozdzieliłem obserwacje, przypuszczenia i ograniczenia. Poprawiłem wskazanie tabeli źródłowej. |

## Kontrola metody

- **Dane.** Sprawdziłem opis [UCI 357](https://archive.ics.uci.edu/dataset/357/occupancy+detection)
  i porównałem bajty lokalnego ZIP-a z TXT. W trzech plikach jest łącznie 20 560 wierszy.
  Nie ma pustych pól, pełnych duplikatów ani powtórzonych dat. Odstępy wynoszą
  59–61 sekund. Między treningiem i pierwszym testem występują trzy wspólne
  kombinacje czterech pomiarów, ale przy innych datach. To nie dowodzi powielenia
  obserwacji. Nie usunąłem ich.
- **Czas.** Pierwszy test kończy się 7 godzin i 8 minut przed treningiem.
  Drugi zaczyna się 29 godzin i 15 minut po nim. Tylko drugi symuluje późniejszy okres.
  W treningu autokorelacja etykiety wynosi 0,985 dla jednego wiersza i 0,751 dla 60.
  Losowy podział pomieszałby bardzo podobne minuty. Przerwa 60 wierszy ogranicza
  bezpośrednie sąsiedztwo. Nie usuwa całej zależności.
- **Wspólna walidacja.** `checked_splits` zwraca 2323 i 5203 wiersze uczące.
  Oba okna oceny mają po 2880 różnych wierszy i po 480 oraz 588 zajętych minut.
  W każdej części są obie klasy. Z pierwszego okna oceny 2820 obserwacji trafia
  do uczenia w drugim podziale. To przeszłość względem drugiej oceny.
  [Granice okresów](../outputs/tables/validation_periods.csv) i przypisania w
  `validation_membership.csv` pozwalają odtworzyć podział.
- **Cechy.** `Occupancy` służy jako etykieta, a po predykcji pozwala opisać pomyłki.
  Usunięcie etykiety nie zmienia cech. Data jest źródłem kalendarza. ID pozostaje
  indeksem. Nie ma opóźnionych etykiet ani średnich z przyszłości. HumidityRatio
  pochodzi z pliku i wymaga temperatury oraz wilgotności. Kod nie odtwarza wzoru
  urządzenia. Wybór światła z zegarem nie wymaga tej zmiennej.
- **Uczenie.** Każdy kandydat dostaje nowy potok w każdym podziale. Mediana
  i skala regresji pochodzą z wcześniejszych wierszy. Drzewa nie wymagają skalowania.
  Opcjonalne usuwanie stałych kolumn sprawdzono oddzielnie. Ćwiczenie z brakami i progi
  IQR nie sterują wyborem. Losowość modeli, symulacji i przemieszania jest ustalona.
  Las pracuje na jednym wątku. Dla 38 wariantów porównano po 13 ustawień
  oraz jeden wspólny model większościowy. Daje to 990 dopasowań w głównej walidacji,
  poza dodatkowymi obliczeniami interpretacji i uczenia końcowego.
- **Metryki.** Sprawdziłem F1, precyzję, czułość i średnią czułości obu klas
  z liczebności macierzy pomyłek dla 990 wierszy walidacji i 10 wyników testowych.
  Przy braku wskazań obecności precyzję zapisujemy umownie jako zero.
  Model większościowy osiąga w treningu 78,77% trafności, lecz nie wykrywa obecności.
  Wybór wykorzystuje średnią z dwóch F1 z równą wagą, bez łączenia minut.
- **Dostęp do testów.** W wersji `1559c70` notebook 00 otwierał także testy.
  W tym samym stanie repozytorium istniały już reguła 0,02 i siatki w dawnym 03.
  Wyniki testowe są w historii od `310f4b1`. Nie znalazłem dowodu doboru na testach.
  Historia nie rozstrzyga, co robiono poza Git. Cały trening posłużył do analizy
  wstępnej i wyboru spośród wielu wariantów. Wynik walidacji może być optymistyczny.
  Ponowne wykonanie potwierdza obliczenia, ale nie przywraca nieznanego testu.

## Co zmieniło się w wynikach?

Każda para przedstawia F1 przed poprawkami i po nich. W obu przebiegach
najlepszy wynik walidacyjny ogółem to 0,9892 dla regresji z wilgotnością,
światłem i kalendarzem. Jej dwóch pomiarów nie obejmuje żadna z pięciu
ustalonych pozycji testowych. Nie dorabiałem dla niej dodatkowego testu.

| Rozwiązanie | Walidacja przed → po | Test 1 przed → po | Test 2 przed → po |
| --- | ---: | ---: | ---: |
| Zawsze pusto | 0,0000 → 0,0000 | 0,0000 → 0,0000 | 0,0000 → 0,0000 |
| Regresja, cztery pomiary i kalendarz | 0,9672 → 0,9672 | 0,9709 → 0,9709 | 0,9857 → 0,9857 |
| Drzewo, cztery pomiary | 0,9777 → 0,9777 | 0,9709 → 0,9709 | 0,9838 → 0,9838 |
| Las, cztery pomiary | 0,9374 → 0,9374 | 0,9418 → 0,9418 | 0,9566 → 0,9566 |
| Regresja, światło i kalendarz | 0,9888 → 0,9888 | 0,9715 → 0,9715 | 0,9867 → 0,9867 |

Wersje przed i po mają zgodnych 40 z 43 tabel przy tolerancjach względnej
1e-12 i bezwzględnej 1e-14. W `odpowiedzi_badawcze.csv` zmienił się tekst.
W `test_results.csv` i `walidacja_a_testy.csv` zmieniła się precyzja kopii
średniej walidacyjnej i różnicy względem niej (maksymalnie 4,74 × 10⁻¹¹).
Same wyniki walidacji, cztery metryki testowe i wszystkie 62 085 decyzji są
zgodne. Dodatkowo odtworzyłem 12 417 decyzji zapisanego modelu minimalnego
z samych kolumn `date` i `Light`. Zgodność wyniosła 100%.

**Co można powiedzieć na obronie?** Próg wyboru to 0,9777 − 0,02 ≈ 0,9577.
Przy takim samym C = 10 regresja z samym światłem osiągnęła w walidacji 0,9459,
a po dodaniu kalendarza 0,9888. To porównanie dwóch konkretnych wariantów.
Nie wynika z niego, że kalendarz zawsze pomaga. Po przemieszaniu światła
średnie F1 minimalnego modelu spadło o 0,7810. To wskazówka, z czego model
korzystał, bez dowodu przyczynowego.

W pierwszym teście wariant minimalny dał 55 fałszywych alarmów i 2 pominięcia,
w drugim 45 i 10. W pobliżu zmian stanu wystąpiło odpowiednio 45 z 57 i 55 z 55
błędów. Liczymy pomiary, nie oddzielne zdarzenia. To opis po predykcji.
Do wyznaczenia okolicy zmiany używam prawdziwych etykiet, których model nie widzi.

## Dziennik weryfikacji

Przed pracą `git status --short --branch` pokazał czysty `main`.
Po `git switch -c audyt/odtwarzalnosc` wykonałem i sprawdziłem bajt po bajcie
lokalną kopię wcześniejszych wyników, konfiguracji, kodu i eksportów w
`tmp/audyt_7018462/kopia/`. Poprzedni ZIP konsultacyjny jest w jej katalogu
`outputs/`. Kopie i logi są lokalne, poza Git. Pliki źródłowe pozostały bez zmian.

Środowisko Windows x64, CPython 3.12.16. Poniżej polecenia obliczeniowe.
W każdym katalogu polecenia z `-m` uruchamiałem tym samym nowym interpreterem.
Katalogi `przed` i `po` dostały tylko kod, notebooki, testy, konfigurację,
wymagania i ZIP w `data/raw/`. Drugi przebieg skryptu użył źródłowych TXT.
Nie zmieniałem globalnych pakietów ani zastanego `.venv`.

```powershell
$env:UV_CACHE_DIR = "$PWD\.cache\uv"
$a = "tmp/audyt_7018462"
$p = "$PWD\tmp\audyt_7018462\env\Scripts\python.exe"
uv venv --offline --python .cache/python/cpython-3.12.16-windows-x86_64-none/python.exe "$a/env"
uv pip install --offline --python $p --link-mode copy -r requirements.lock.txt
uv pip check --python $p
# W katalogach przed i po
& $p -m src.run_notebooks --html
& $p -m unittest discover -s tests -v
# Dodatkowo w po
& $p -m src.reproduce
# W osobnej kopii z wynikami po
& $p -m src.run_notebooks 05_porownanie_modeli.ipynb 06_interpretacja.ipynb 07_ocena_koncowa_i_wnioski.ipynb --html
```

- Instalacja z lokalnej pamięci pakietów przeszła kontrolę 106 pakietów.
  Wersja wyjściowa wykonała 9 notebooków, 61 komórek kodu i 17 testów.
  Wszystkie 43 tabele zgadzały się z wcześniejszym zapisem w podanej tolerancji.
  Maksymalna różnica w liczbach `model_summary.csv` wyniosła 2,23 × 10⁻¹⁶ lub mniej.
- Po poprawkach wykonano 8 notebooków, 53 komórki kodu i 18 testów.
  Liczniki komórek rosły od 1 bez przerw, bez błędów. Nie wykryłem zależności
  od ukrytych zmiennych z poprzednich sesji. Przejrzałem także wykresy i teksty wynikowe.
  Oddzielna próba ponownego odczytu w 05–07 zachowała bajty wszystkich 43 CSV.
- Logi to `install.log`, `przed/run.log`, `po/run.log` i `wznowienie/run.log`
  pod `tmp/audyt_7018462/`. Dodatkowe kontrole metryk i ID zapisałem obok
  w `sprawdz.py` i plikach `comparison.log`. Jupyter ostrzegał o obsłudze pętli
  zdarzeń Windows i lokalnej komunikacji kernela po TCP bez szyfrowania.
  Żadne uruchomienie notebooków nie zatrzymało się na tych ostrzeżeniach.

## Powtórzenie po poprawkach

Oba czyste przebiegi dały **43 z 43 identycznych plików CSV, 16 z 16 identycznych PNG
i 5 z 5 identycznych modeli joblib** w porównaniu bajt po bajcie. W każdym wykonano
990 dopasowań głównego porównania i 18 testów funkcji. Nie wykryłem różnic
w predykcjach ani metrykach. Czasy, metadane notebooków i identyfikatory elementów
w SVG mogą się zmieniać. Nie wymagałem identyczności HTML, JSON ani SVG.

Identyfikator uczenia to
`6b39af926420dacc53dbabc3bead09b15307e59568e314b057ad0634ee5af991`.
[Raport powtórzenia](../outputs/tables/full_reproduction.json) zawiera wykaz tabel,
grafik i wykonanych notebooków. Katalog repliki podano względem głównego projektu.
[Wyniki testów](../outputs/tables/unit_tests.txt) i
[rejestr kodu](../outputs/tables/notebook_execution.json) uzupełniają raport.
Wyniki pierwszego poprawionego przebiegu są w `outputs/` i w notebookach.
Polecenie `python -m src.package_consultation` tworzy lokalnie `outputs/konsultacje.zip`.

## Czego nie sprawdzono i co pozostaje autorowi

- Nie potwierdzono działania w innych pokojach, sezonach ani po zmianie harmonogramu.
  Przed kolejnym eksperymentem ustal kryteria, zbierz nowy okres i odłóż go do
  jednorazowej oceny. Do sprawdzenia przenoszenia między budynkami odłóż całe
  pomieszczenia. Nie zmieniaj modelu po obejrzeniu wyników na takim zbiorze.
- Liczba rodzajów pomiaru to uproszczenie kosztu. Nie znamy cen, awaryjności
  ani oszczędności energii. W automatycznym oświetleniu sama decyzja modelu
  mogłaby zmienić jego odczyt. Warto zacząć od obserwacji bez sterowania lampą.
- Nie sprawdzono instalacji online przez pip, środowiska conda, innego systemu
  ani wersji Pythona. Nieznane są data pierwotnego pobrania i strefa czasowa.
  W pracy podaj rzeczywistą datę własnego pobrania lub zaznacz brak tej informacji.
- Plik Word pozostaje szablonem. W jego punkcie 2 dawny odsyłacz do `00_load_data`
  zastąp podczas pisania nazwą `00_projekt_i_dane`. Nie oceniałem składu dokumentu.
  Samodzielnie przygotuj tekst, bibliografię, podpisy, prezentację i oświadczenie
  o pomocy AI zgodnie z [planem](plan_pracy.md). Do potwierdzenia pozostają
  konsultacje, dostęp opiekuna oraz pełna kontrola prywatności historii Git.

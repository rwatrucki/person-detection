# Plan pracy i stan obliczeń

**Temat 18:** Detekcja obecności osób na podstawie czujników środowiskowych.

**Rodzaj:** projekt końcowy na studiach podyplomowych Data Science.

**Aktualizacja:** 8 grudnia 2026 r.

**Stan:** obliczenia wykonane; materiał gotowy do konsultacji. Tekst DOCX do opracowania.

## Cel i pytania badawcze

Porównanie modeli rozpoznających obecność oraz wskazanie najmniejszego
zestawu czujników według jawnej reguły jakości. Przewidujemy obecność 0/1,
bez liczenia osób i bez ich identyfikowania.

1. Który z porównywanych modeli najlepiej wykrywa obecność osób?
2. Które czujniki są najbardziej przydatne i jaki najmniejszy zestaw zachowuje przyjętą jakość?
3. Czy jakość wybranych rozwiązań jest podobna na dwóch oryginalnych testach?

Odpowiedzi wraz z liczbami są w notebooku 07 i `outputs/tables/odpowiedzi_badawcze.csv`.

## Podział notebooków

| Notebook | Zakres | Punkty listy 0–12 |
| --- | --- | --- |
| [00_projekt_i_dane](../notebooks/00_projekt_i_dane.ipynb) | Cel, źródło, podział oryginalny i kontrola danych | 0–2, 12 |
| [01_eda](../notebooks/01_eda.ipynb) | Poznanie treningu, rozkłady i zależności w czasie | 2, 4–5 |
| [02_czyszczenie_i_braki](../notebooks/02_czyszczenie_i_braki.ipynb) | Czyszczenie, ćwiczenie uzupełniania braków i decyzje o wartościach skrajnych | 3–5 |
| [03_tworzenie_cech](../notebooks/03_tworzenie_cech.ipynb) | Cechy kalendarzowe, HumidityRatio i 38 zestawów | 6, 9 |
| [04_podzial_czasowy_i_potoki](../notebooks/04_podzial_czasowy_i_potoki.ipynb) | Kolejność czasu, skala i przygotowanie potoków | 7, 9 |
| [05_porownanie_modeli](../notebooks/05_porownanie_modeli.ipynb) | Model bazowy, strojenie, czujniki i zapis rozwiązań | 7–9 |
| [06_interpretacja](../notebooks/06_interpretacja.ipynb) | Ważność przez przemieszanie, współczynniki i drzewo | 10 |
| [07_ocena_koncowa_i_wnioski](../notebooks/07_ocena_koncowa_i_wnioski.ipynb) | Dwa testy, błędy, odpowiedzi i ograniczenia | 9, 11–12 |

Dawne notebooki `02_przygotowanie_danych`, `03_modelowanie` i
`04_wyniki_i_wykresy` zastąpiły mniejsze etapy 02–07. Nie są już szablonami.
Taki podział oddziela czyszczenie, tworzenie cech, sposób sprawdzania modelu,
modelowanie, interpretację i końcową ocenę. Kod wspólny jest w `src`.

## Zgodność z dodatkową listą feature engineering

Oryginalne punkty 0–12 są listą kompletności. Nie oznaczają 13 notebooków.
Źródło pomocnicze: szablon zaliczenia z lokalnego katalogu kursu feature engineering.
Nie przenosimy automatycznie wymagań na wyższą ocenę z osobnego kursu na pracę dyplomową.

| Punkt | Zakres i dowód | Stan |
| --- | --- | --- |
| 0 | Konfiguracja, wspólne ziarno 42 i rzeczywiste wersje we wszystkich notebookach | Wykonane |
| 1 | Zachowanie oryginalnego treningu i dwóch testów; role opisane w 00 | Wykonane, z jawnym wcześniejszym audytem technicznym testów |
| 2 | Schemat, typy, braki, duplikaty, czas, cztery reguły i EDA | Wykonane w 00–01 |
| 3 | Funkcje-kroki z `.pipe`, raport przed i po; brak usuwania poprawnych wierszy | Wykonane w 02 i `src/cleaning.py` |
| 4 | Brak realnych braków; porównanie średniej i mediany po ukryciu 10% komórek | Wykonane ćwiczenie w 02; brak podstaw do rozpoznania mechanizmu realnej awarii |
| 5 | Reguła IQR i decyzje: wartości skrajne zachowano, bez potwierdzonego błędu | Wykonane w 01–02 |
| 6 | Godzina, dzień tygodnia, weekend, HumidityRatio; uzasadnienie i pomiar wpływu | Wykonane w 03 i 05 |
| 7 | Wybór kolumn, uzupełnianie braków, skala i model w jednym potoku | Wykonane w 04–05 |
| 8 | Model bazowy, regresja, drzewo, las; 495 kandydatów, 990 dopasowań | Wykonane w 05 |
| 9 | Kontrole dostępności cech, czasu, statystyk skali oraz zapis rozwiązań przed testami | Wykonane w 03–05 i 07, z ograniczeniem wcześniejszego audytu testów |
| 10 | Ważność przez przemieszanie, wspólne grupy, współczynniki i drzewo | Wykonane w 06 |
| 11 | Ustalona lista pięciu rozwiązań oceniona osobno na obu testach | Wykonane w 07; 10 wierszy końcowych wyników |
| 12 | Karta danych, odpowiedzi, błędy, ograniczenia i możliwe zastosowanie | Obliczenia i wnioski wykonane; tekst pracy do napisania |

Brak kategorii tekstowych oznacza brak potrzeby uczenia ich kodowania.
Godzinę i dzień tygodnia przeliczono stałym wzorem. Nie wprowadzano
obcinania wartości, dodatkowych przekształceń ani nowych metod tylko po to,
aby zwiększyć liczbę kroków. Wybór czujników sprawdzono przez wszystkie
niepuste podzbiory oraz przez ważność modelu.

## Metodyka wykonanych obliczeń

Zbiór Occupancy Detection, UCI 357. Cztery rodzaje pomiarów: temperatura,
wilgotność, światło, CO₂. `HumidityRatio` to cecha pochodna temperatury i
wilgotności. Oryginalny podział pozostał zachowany.

Dwa przedziały walidacji po 2880 pomiarów, z przerwą 60 pomiarów, bez mieszania
czasu. Wszystkie części zawierają obie klasy. Uzupełnianie braków i skala są
uczone osobno w każdym potoku. Modele otrzymują wspólne ziarno losowości.

Główna miara F1 obecności; dodatkowo precyzja, czułość, balanced accuracy
i macierze pomyłek. Próg 0,5 jest stały. Parametry i 38 zestawów dobrano
wyłącznie na treningu. Wybór dopuszcza spadek średniego F1 o 0,02 względem
najlepszego wariantu z czterema czujnikami; wybieramy najmniej czujników,
potem wyższe F1, mniejszy rozrzut i identyfikator kandydata.

Wcześniejszy techniczny audyt testów jest odstępstwem od ścisłego zakazu
ich otwierania z listy kursowej. Nie wykorzystywano go do wyboru modeli.
Cały trening posłużył wcześniej do EDA, więc walidacja jest oceną rozwojową.
Wyniki wybranego spośród wielu kandydatów modelu mogą być optymistyczne.

Przed testami ustalono po jednym pełnym wariancie każdej rodziny, punkt
odniesienia i mniejszy zestaw. Ich potoki nauczono na całym treningu.
Pierwszy test jest wcześniejszy od treningu, drugi późniejszy. Po ocenie
nie zmieniano parametrów ani listy. Zapis końcowy jest zabezpieczony sumami
kontrolnymi; ponowne uruchomienie odczytuje te same wyniki.

## Główne wyniki

| Rozwiązanie ustalone przed testami | F1 test_1 | F1 test_2 |
| --- | ---: | ---: |
| Stała odpowiedź: brak osób | 0.0000 | 0.0000 |
| Regresja, cztery czujniki + kalendarz | 0.9709 | 0.9857 |
| Drzewo, cztery czujniki | 0.9709 | 0.9838 |
| Las, cztery czujniki | 0.9418 | 0.9566 |
| Regresja, światło + kalendarz | 0.9715 | 0.9867 |

Najwyższe średnie F1 całego porównania: regresja z wilgotnością, światłem
i kalendarzem, **0.9892**. Najlepszy pełny wariant: drzewo,
**0.9777**. Najmniejszy zestaw zgodny z regułą: światło i kalendarz,
regresja, **0.9888**. Te wartości dotyczą walidacji.

## Ograniczenia do omówienia na konsultacji

- Jedno pomieszczenie i krótki okres, z silnym podobieństwem kolejnych minut.
- Tylko dwa podziały; rozrzut wyników nie stanowi wiarygodnego przedziału ufności.
- Wybór z wielu kandydatów może zawyżać ocenę walidacyjną wybranego modelu.
- Kalendarz opisuje lokalny plan dnia. Jeden czujnik oznacza światło wraz z zegarem.
- Brak cen i określonej instalacji: analizę kosztu ograniczono do liczby i rodzaju pomiarów.
  Nie wyznaczono najtańszego urządzenia ani zestawu w złotych.
- Nie badano awarii, nowych pomieszczeń, kosztów energii ani gotowości do wdrożenia.
- Pierwotna data pobrania i strefa czasowa źródłowych pomiarów nie są udokumentowane.

## Wymagania uczelni i prace przy DOCX

Podstawa: [opis projektu dyplomowego](opis_projektu_dyplomowego.pdf),
temat 18 oraz wymagania poziomu podstawowego. Lista kursowa i wymagania
tekstu pracy to dwa osobne źródła. Nie wymagamy dodatkowo SHAP,
zagnieżdżonej walidacji ani kalibracji dla samego zwiększenia zakresu.

Obliczeniowo przygotowano: trzy właściwe modele i punkt odniesienia,
cztery metryki, dwa testy, ważność cech, analizę błędów, porównanie liczby
czujników z jakością i ponad trzy informacyjne wykresy wyników.
Diagram procesu zapisano w PNG, SVG i [Mermaid](proces_analizy.mmd).

Do wykonania przy pisaniu pracy:

- [ ] Strona tytułowa i tekst zasadniczy zgodny z wymaganiami uczelni.
- [ ] Wstęp z celem i trzema pytaniami badawczymi.
- [ ] Charakterystyka danych, źródło, licencja, audyt i własne omówienie EDA.
- [ ] Metodyka: diagram, podział czasowy, potoki i uzasadnienie metryk.
- [ ] Wyniki: tabela modeli, co najmniej trzy wykresy, ważność i błędy.
- [ ] Dyskusja: ograniczenia, brak cen i ostrożna rekomendacja dalszego sprawdzenia.
- [ ] Wnioski odpowiadające na pytania, zgodne z liczbami z kodu.
- [ ] Streszczenie 150–250 słów po napisaniu wyników.
- [ ] Co najmniej osiem zweryfikowanych i cytowanych pozycji w jednym stylu.
- [ ] Wszystkie wykresy i tabele z numerami, podpisami i odwołaniami w tekście.
- [ ] Tekst zasadniczy 20–30 stron, 11 pkt, interlinia 1,15 i marginesy 2,5 cm.
- [ ] Zgodne z rzeczywistością oświadczenie o wykorzystaniu AI.
- [ ] Porównanie każdej liczby w DOCX z tabelą źródłową i sprawdzenie bibliografii.
- [ ] Kontrola danych poufnych w repozytorium i jego historii oraz dostępu opiekuna.
- [ ] Prezentacja około 10 minut i potwierdzenie wymaganych konsultacji.

Terminy konsultacji i obrony nie są zapisane w repozytorium. Nie uznano ich
za zrealizowane. Pliku `praca/praca_koncowa.docx` nie zmieniano w tym etapie.

## Układ tekstu

Strona tytułowa → streszczenie → wstęp → dane → metodyka → wyniki → dyskusja
i ograniczenia → wnioski → bibliografia. Notebooki i tabele są materiałem
do opracowania, nie gotowymi rozdziałami pracy.

## Odtwarzanie

Instrukcja uruchomienia jest w [README](../README.md). Wykonanie notebooków
w osobnych sesjach dokumentuje `outputs/tables/notebook_execution.json`.
Nowe środowisko Pythona zainstalowano z `requirements.txt`, a następnie
uzgodniono z pełną listą wersji `requirements.lock.txt`. Powtórzenie od samych
danych źródłowych w osobnym katalogu ponownie wykonało wszystkie osiem notebooków,
990 dopasowań głównego porównania i 17 testów funkcji. Wszystkie 26 porównywanych
tabel jest zgodnych z pierwszym przebiegiem. Raport:
`outputs/tables/full_reproduction.json`; wyniki testów: `unit_tests.txt`.
Instalacja środowiska conda pozostaje alternatywą, której osobno nie sprawdzano.

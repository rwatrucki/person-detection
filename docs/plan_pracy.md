# Plan pracy

**Temat:** Detekcja obecności osób na podstawie czujników środowiskowych  
**Rodzaj pracy:** projekt końcowy na studiach podyplomowych Data Science  
**Status:** wersja robocza do omówienia z prowadzącym  
**Data opracowania:** 14 października 2026 r.

## 1. Problem i zakres pracy

Praca dotyczy wykrywania obecności osób w pomieszczeniu na podstawie
pomiarów temperatury, wilgotności, natężenia światła i stężenia CO₂.
Zadanie zostanie potraktowane jako klasyfikacja binarna: obecność lub brak
osób. Zakres nie obejmuje określania liczby osób ani identyfikacji osób.

Projekt obejmie analizę istniejącego zbioru danych, przygotowanie i porównanie
modeli oraz eksperymenty z ograniczaniem zestawu czujników. Nie zakłada
budowy urządzenia pomiarowego ani wdrożenia systemu w rzeczywistym budynku.

## 2. Cel pracy i pytania badawcze

Celem pracy jest porównanie jakości modeli wykrywających obecność osób
oraz określenie, czy mniejszy zestaw czujników pozwala uzyskać wyniki
zbliżone do wyników uzyskanych z wykorzystaniem wszystkich czujników.

Pytania badawcze:

1. Który z porównywanych modeli osiąga najlepszą jakość wykrywania obecności osób?
2. Które czujniki i ich zestawy dostarczają najbardziej przydatnych informacji?
3. Jak ograniczenie liczby czujników wpływa na jakość klasyfikacji?
4. Czy jakość wybranego rozwiązania jest podobna na dwóch osobnych zbiorach testowych?

## 3. Dane

Planowane jest wykorzystanie zbioru **Occupancy Detection** z UCI Machine
Learning Repository (ID 357), wskazanego w dokumentacji projektu.
Instrukcja pozyskania danych znajduje się w [opisie danych](../data/README.md).

- Zmienna przewidywana: `Occupancy`.
- Podstawowe zmienne wejściowe: temperatura, wilgotność, światło i CO₂.
- Znacznik czasu: wykorzystany do analizy przebiegu pomiarów i walidacji czasowej.
- `HumidityRatio`: cecha pochodna temperatury i wilgotności, a nie osobny czujnik.

Zostanie zachowany oryginalny podział na plik treningowy i dwa pliki testowe.
Po pobraniu danych zostaną sprawdzone ich struktura, typy zmiennych, braki,
duplikaty, rozkład klas oraz zakres i kolejność znaczników czasu.

## 4. Metodyka

### Analiza i przygotowanie danych

Analiza danych treningowych obejmie rozkłady zmiennych, zależności między
pomiarami a obecnością osób oraz zmiany w czasie. Sposób obsługi braków
i ewentualnych nieprawidłowości zostanie ustalony po kontroli danych.
Transformacje wymagające uczenia z danych, w tym skalowanie lub uzupełnianie
braków, będą dopasowywane wyłącznie na części treningowej w potokach modelowania.

### Porównywane modele

- `DummyClassifier` jako prosty punkt odniesienia.
- Regresja logistyczna.
- Drzewo decyzyjne.
- Las losowy.

Dobór parametrów i zestawów cech zostanie przeprowadzony na zbiorze
treningowym z walidacją uwzględniającą kolejność czasową pomiarów.
Dokładny schemat walidacji zostanie ustalony po sprawdzeniu zakresu danych.
Zbiory testowe nie będą wykorzystywane do doboru modeli, parametrów,
zestawów czujników ani progów klasyfikacji.

### Ocena wyników

Planowaną główną metryką porównania jest F1 dla klasy oznaczającej obecność osób.
Dodatkowo zostaną przedstawione precision, recall, balanced accuracy
oraz macierze pomyłek. Pozwoli to ocenić zarówno pomijanie obecności osób,
jak i fałszywe alarmy.

Eksperymenty obejmą pełny zestaw czujników i jego mniejsze podzbiory.
Cecha `HumidityRatio` będzie dostępna tylko w wariantach obejmujących
temperaturę i wilgotność. Reguła wyboru najmniejszego akceptowalnego zestawu,
w tym dopuszczalny spadek F1 względem pełnego zestawu, zostanie zapisana
przed porównaniem wariantów i oceną na zbiorach testowych.

Końcowe wyniki wybranych na etapie walidacji rozwiązań zostaną podane
osobno dla każdego zbioru testowego.

## 5. Etapy realizacji

| Etap | Zakres działań | Rezultat |
| --- | --- | --- |
| 1. Ustalenie zakresu | Omówienie planu, wymagań uczelni i kryteriów oceny | Uzgodniony plan pracy |
| 2. Pozyskanie danych | Pobranie plików, kontrola struktury i jakości, zapis źródła i sum kontrolnych | Notebook `00_pozyskanie_danych.ipynb` |
| 3. Analiza danych | Wykresy, rozkłady klas i pomiarów, zależności i przebiegi czasowe | Notebook `01_eda.ipynb` i opis obserwacji |
| 4. Przygotowanie eksperymentów | Ustalenie walidacji czasowej, potoków i kryterium ograniczenia czujników | Notebook `02_przygotowanie_danych.ipynb` |
| 5. Modelowanie | Porównanie modeli i zestawów czujników na danych treningowych | Notebook `03_modelowanie.ipynb` i tabela wyników walidacji |
| 6. Ocena końcowa | Ocena wybranych rozwiązań na obu zbiorach testowych, analiza błędów | Notebook `04_wyniki_i_wykresy.ipynb`, tabele i wykresy |
| 7. Opracowanie pracy | Opis metod i wyników, wnioski, ograniczenia oraz prezentacja | Tekst pracy i prezentacja |

Terminy etapów zostaną dopisane po ustaleniu daty oddania pracy.
Opis danych i metodyki można przygotowywać równolegle z analizą.

## 6. Oczekiwane rezultaty i ograniczenia

Rezultatem będą odtwarzalne notebooki, porównanie jakości modeli,
ocena wpływu ograniczenia zestawu czujników oraz wnioski wynikające
z przeprowadzonych eksperymentów. Projekt nie zakłada z góry, który model
okaże się najlepszy ani czy redukcja liczby czujników będzie uzasadniona.

Wyniki będą dotyczyć warunków reprezentowanych w wykorzystanym zbiorze danych.
Nie będą stanowiły potwierdzenia skuteczności systemu w dowolnym pomieszczeniu.
W analizie trzeba uwzględnić zależności czasowe między pomiarami,
ewentualną nierównowagę klas i różnice między okresami pomiarowymi.

## 7. Wstępny układ pracy pisemnej

1. **Wstęp** — opis problemu, cel, pytania badawcze i zakres pracy.
2. **Podstawy teoretyczne** — detekcja obecności, klasyfikacja i wybrane modele.
3. **Dane i metodyka** — źródło danych, przygotowanie, walidacja i metryki.
4. **Eksperymenty i wyniki** — porównanie modeli, zestawów czujników i analiza błędów.
5. **Wnioski i ograniczenia** — odpowiedzi na pytania badawcze i możliwości dalszych badań.
6. **Bibliografia**.

## 8. Kwestie do uzgodnienia z prowadzącym

- Czy wymagany „plan pracy” oznacza koncepcję projektu, spis treści czy harmonogram?
- Czy uczelnia udostępnia obowiązkowy szablon i określa objętość dokumentu?
- Jaki jest termin oddania planu i gotowej pracy?
- Czy proponowany zakres modeli i eksperymentów jest wystarczający?

Plan opiera się na obecnych ustaleniach w README projektu. Zgodność
z dokumentem wymagań uczelni wymaga jeszcze sprawdzenia.

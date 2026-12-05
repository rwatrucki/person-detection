# Plan pracy

**Temat:** Detekcja obecności osób na podstawie czujników środowiskowych  
**Rodzaj pracy:** projekt końcowy na studiach podyplomowych Data Science  
**Status:** przygotowanie danych wykonane; modelowanie i ocena mają szablony

**Data opracowania:** 14 października 2026 r.

**Aktualizacja organizacji:** 5 grudnia 2026 r.

## 1. Problem i zakres pracy

Praca dotyczy wykrywania obecności osób w pomieszczeniu na podstawie
pomiarów temperatury, wilgotności, natężenia światła i stężenia CO₂.
Zadanie zostanie potraktowane jako klasyfikacja binarna: obecność lub brak
osób. Zakres nie obejmuje określania liczby osób ani identyfikacji osób.

Projekt obejmie analizę istniejącego zbioru danych, przygotowanie i porównanie
modeli oraz eksperymenty z ograniczaniem zestawu czujników.

## 2. Cel pracy i pytania badawcze

Celem pracy jest porównanie jakości modeli wykrywających obecność osób
oraz określenie, czy mniejszy zestaw czujników pozwala uzyskać wyniki
zbliżone do wyników uzyskanych z wykorzystaniem wszystkich czujników.

Pytania badawcze (trzy, zgodnie z wymaganiem 1–3 pytań w opisie pracy):

1. Który z porównywanych modeli najlepiej wykrywa obecność osób?
2. Które czujniki są najbardziej przydatne i jaki najmniejszy zestaw zachowuje akceptowalną jakość?
3. Czy jakość wybranych rozwiązań jest podobna na dwóch oryginalnych zbiorach testowych?

Pytanie 2 łączy wcześniejsze pytania o przydatność i redukcję czujników; zakres
eksperymentów pozostaje ten sam. Liczba fizycznych czujników jest na razie
uproszczeniem kosztu. Analiza w złotych wymaga cen urządzeń i jawnych założeń.

## 3. Dane

Zbiór danych to **Occupancy Detection** z UCI Machine
Learning Repository (ID 357), wskazanego w dokumentacji projektu.

- Zmienna przewidywana: `Occupancy`.
- Podstawowe zmienne wejściowe: temperatura, wilgotność, światło i CO₂.
- Znacznik czasu: wykorzystany do analizy przebiegu pomiarów i walidacji czasowej.
- `HumidityRatio`: cecha pochodna temperatury i wilgotności, a nie osobny czujnik.

Zachowano oryginalny podział na plik treningowy i dwa pliki testowe.
Sprawdzono ich strukturę, typy zmiennych, braki, duplikaty oraz zakres i kolejność
znaczników czasu. Rozkłady klas i pomiarów analizowano wyłącznie w treningu.

## 4. Metodyka

### Analiza i przygotowanie danych

Analiza danych treningowych obejmuje rozkłady zmiennych, zależności między
pomiarami a obecnością osób oraz zmiany w czasie. Decyzje o brakach
i wartościach skrajnych zapisano po audycie w notebooku 02.
Transformacje wymagające uczenia z danych, w tym skalowanie lub uzupełnianie
braków, będą dopasowywane wyłącznie na części treningowej w potokach modelowania.

### Porównywane modele

- `DummyClassifier` jako prosty punkt odniesienia.
- Regresja logistyczna.
- Drzewo decyzyjne.
- Las losowy.

Dobór parametrów i zestawów cech zostanie przeprowadzony na zbiorze
treningowym z walidacją uwzględniającą kolejność czasową pomiarów.
Roboczy schemat walidacji po sprawdzeniu zakresu danych zapisano poniżej
w ustaleniach przygotowania danych oraz w `config.yaml`.
Zbiory testowe nie będą wykorzystywane do doboru modeli, parametrów,
zestawów czujników ani progów klasyfikacji.

### Ocena wyników

Planowaną główną metryką porównania jest F1 dla klasy oznaczającej obecność osób.
Dodatkowo zostaną przedstawione precision, recall, balanced accuracy
oraz macierze pomyłek. Pozwoli to ocenić zarówno pomijanie obecności osób,
jak i fałszywe alarmy.

Eksperymenty obejmą pełny zestaw czujników i jego mniejsze podzbiory.
Cecha `HumidityRatio` będzie dostępna tylko w wariantach obejmujących
temperaturę i wilgotność. Regułę wyboru najmniejszego akceptowalnego zestawu,
w tym dopuszczalny spadek F1 względem pełnego zestawu, zapisano w konfiguracji
i notebooku 03 przed porównaniem wariantów i oceną na zbiorach testowych.

Końcowe wyniki wybranych na etapie walidacji rozwiązań zostaną podane
osobno dla każdego zbioru testowego.

## 5. Organizacja implementacji i checklisty

### Źródła wymagań i sposób czytania statusów

Oryginalna lista 0–12 od prowadzącego jest **checklistą kompletności implementacji**.
Nie oznacza 13 notebooków. Grupowanie „konfiguracja / EDA / cleaning / feature
engineering / ML / audyt / XAI / ocena / dokumentacja” jest naszą organizacją,
a nie dodatkowym wymaganiem prowadzącego.

Osobną podstawą są [wymagania pracy](opis_projektu_dyplomowego.pdf):

- część I, sekcja 3: struktura i objętość tekstu (strony z nadrukiem 3–4);
- sekcja 4: wymagania poziomu podstawowego (strona 4); temat 18 ma ten poziom;
- sekcje 5–6: repozytorium, odtwarzalność i błędy metodologiczne (strony 5–6);
- sekcje 8 i 10: prezentacja, konsultacje, źródła i AI (strony 7–8);
- temat 18: wymagane metody i rezultat (strona 19);
- załącznik B: wzorcowa struktura i lista przed oddaniem (strona 30).

To numery nadrukowane na stronach, nie numery stron w czytniku PDF. Przykładowe
nazwy notebooków w załączniku są punktem wyjścia; obowiązkowe są nazwy katalogów.
Zachowujemy pięć ponumerowanych notebooków 00–04, zgodnie z tą propozycją.

**Wykonane** oznacza działający kod/analizę. **Częściowo** oznacza np. gotowy
potok bez uczenia klasyfikatora. **Szablon** oznacza jedynie strukturę i puste
tabele — nie wynik ani ukończony punkt. Statusy opisują repozytorium; nie
oznaczają automatycznie, że rozdziały Word zostały już napisane.

### Mapa pięciu notebooków

| Notebook | Główny zakres | Punkty 0–12 | Stan |
| --- | --- | --- | --- |
| [00_projekt_i_dane](../notebooks/00_projekt_i_dane.ipynb) | Cel, źródło, odłożenie testów, audyt techniczny, karta i diagram procesu | 0–1, część 2 i 12 | Wykonane przygotowanie |
| [01_eda](../notebooks/01_eda.ipynb) | EDA szeregów, audyt, rozpoznanie braków i wartości skrajnych | 2, rozpoznanie do 4–5 | Wykonane |
| [02_przygotowanie_danych](../notebooks/02_przygotowanie_danych.ipynb) | Czyszczenie, ćwiczenie z imputacji, decyzje o wartościach skrajnych, cechy i zestawy czujników | 3–6, kontrola przygotowania do 9 | Wykonane przygotowanie |
| [03_modelowanie](../notebooks/03_modelowanie.ipynb) | Walidacja, potoki i selekcja, modele, strojenie, wybór rozwiązań, audyt | 7–9 | Walidacja i demonstracja skalowania wykonane; eksperymenty są szablonem |
| [04_wyniki_i_wykresy](../notebooks/04_wyniki_i_wykresy.ipynb) | Interpretacja na walidacji, koszt, zamrożenie rozwiązań, końcowe testy, błędy i wnioski | 10–12 i kontrola 9 | Szablon |

Wspólna konfiguracja (0) występuje w każdym notebooku. Punkt 9 jest kontrolą
powtarzaną przy przygotowaniu, uczeniu i końcowej ocenie, nie tylko pojedynczym
sprawdzeniem po zakończeniu projektu. Punkt 12 zaczyna się kartą danych w 00,
a kończy wnioskami z modeli w 04.

Przeniesiono dawny `02_feature_engineering.ipynb` do `02_przygotowanie_danych.ipynb`.
Gotowe komórki walidacji czasowej i demonstracji skalowania przeniesiono do 03.
Nie dopisano wyników uczenia. Każdy notebook odtwarza dane przez `src`, bez `%run`.

### Checklista kompletności 0–12

| Punkt | Oryginalny zakres | Gdzie i jak sprawdzić | Stan / warunek zamknięcia |
| --- | --- | --- | --- |
| 0 | Konfiguracja, ziarno losowości, wersje bibliotek | Początek wszystkich notebooków, `config.yaml`, `src/notebook_setup.py` | Wykonane; przyszłe metody losowe również muszą używać SEED |
| 1 | Wczytanie danych i odłożenie testów od razu | 00: jawne role oryginalnych plików, przed EDA i transformacjami | Wykonane; testy tylko technicznie skontrolowano, bez oceny predykcji |
| 2 | Audyt: profil, braki, duplikaty, reguły poprawności | 00–01: schemat, czas, typy, kompletność, rozkłady i reguły dziedzinowe | Wykonane |
| 3 | Czyszczenie: funkcje-kroki i `.pipe` | 02, `src/features.py`: typy i reguły, kontrola zachowania wierszy | Wykonane; brak podstaw do usuwania poprawnych obserwacji |
| 4 | Analiza braków: mechanizm i porównanie imputacji | 01–02: brak braków w treningu, ćwiczenie MCAR 10%, średnia i mediana dopasowane na wcześniejszym foldzie | Wykonane w dostępnym zakresie; nie rozpoznano realnego mechanizmu ani najlepszej metody na przyszłe awarie |
| 5 | Wartości odstające: wykrycie, klasyfikacja, decyzje | IQR w 01, decyzja w 02: wartości skrajne bez potwierdzonego błędu, zachowane | Wykonane; IQR nie jest automatycznym filtrem |
| 6 | Cechy pochodne, każda z uzasadnieniem | 02: HumidityRatio, godzina i dzień tygodnia, weekend; 38 kandydatów | Wykonane tworzenie; korzyść predykcyjną trzeba sprawdzić w 03 |
| 7 | Pipeline: ColumnTransformer, selekcja, model | 03 i `src/models.py`: jawny wybór kolumn, imputacja, skalowanie, opcjonalna selekcja stałych cech, klasyfikator | Częściowo: konstrukcja gotowa, dopasowanie i porównanie selekcji do wykonania |
| 8 | Porównanie modeli i strojenie | 03: cztery niedopasowane modele, robocze zakresy parametrów i pusta tabela wyników | Szablon; zamknąć po wykonaniu eksperymentów i zapisaniu wyników foldów |
| 9 | AUDYT WYCIEKU: osobna sekcja i lista | Kontrola przygotowania w 02, osobne audyty uczenia w 03 i przed testami w 04 | Częściowo; kontrole związane z przyszłym uczeniem i oceną pozostają otwarte |
| 10 | Interpretacja i ważność cech | 04: plan permutacji na walidacji i uwzględnienia współzależności czujników | Szablon; zamknąć po uzyskaniu ważności i własnej interpretacji |
| 11 | Pierwsza i jedyna końcowa ocena na odłożonych danych | 04: zamrożone rozwiązania, osobne wyniki obu testów | Szablon; obecna wersja 04 nie odczytuje testów i nie oblicza metryk |
| 12 | Karta zbioru danych i wnioski | Karta źródła w 00, karta przygotowania w 02; odpowiedzi na pytania i ograniczenia w 04 | Częściowo; końcowe wnioski wymagają wyników, a tekst Word własnego opracowania |

### Ustalenia eksperymentów zapisane przed modelowaniem

Wspólny seed wynosi 42. Wszystkie modele, permutacje i ewentualne losowe
przeszukiwania muszą korzystać z tego samego ustawienia z `config.yaml`.

Przyjęto dwa okna walidacji po 2880 kolejnych obserwacji, z przerwą 60 obserwacji.
Sprawdzono obie klasy w każdej części uczącej i walidacyjnej. Przerwa nie gwarantuje
niezależności; krótki okres i mała liczba foldów ograniczają wnioski o stabilności.
EDA objęła cały trening, więc walidacja służy do rozwoju i wyboru kandydatów.

Warianty obejmują 15 niepustych podzbiorów czterech czujników oraz kalendarz
i dopuszczalne HumidityRatio, łącznie 38 zestawów. Reguła wyboru dopuszcza spadek
średniego walidacyjnego F1 o 0.02 na skali 0–1 względem najlepszego wariantu
z czterema czujnikami. Wybieramy najmniejszą liczbę czujników, przy remisie
wyższe średnie F1, mniejszy rozrzut i nazwę alfabetyczną.

To umowna tolerancja, nie dowód równoważności ani próg gotowości do wdrożenia.
Przed testami należy zamrozić model, kolumny, parametry i próg. Nie dostrajamy
ich po obejrzeniu wyników testowych. Pierwszy oryginalny test jest wcześniejszy
od treningu, drugi późniejszy; wyniki raportujemy osobno.

### Zgodność z metodami tematu 18

| Wymaganie | Stan i dalszy dowód |
| --- | --- |
| Eksploracyjna analiza szeregów | Wykonana w 01: czas, agregacje i autokorelacja |
| Godzina i dzień tygodnia | Utworzone w 02; wpływ na modele do sprawdzenia w 03 |
| Regresja logistyczna, drzewo, las | Szablony potoków w 03; potrzebne wyniki i porównanie z DummyClassifier |
| Dwa oryginalne testy | Odłożone w 00; końcowa ocena w szablonie 04 |
| Koszt czujników a jakość | Kandydaci w 02, reguła w 03, tabela kosztów i plan wykresu w 04; ceny i wyniki nieznane |
| Rekomendacja minimalnego zestawu | Do sformułowania po walidacji i końcowej ocenie; wynik negatywny jest dopuszczalny |

### Lista przed oddaniem z załącznika B — osobno od 0–12

- [ ] Uruchomić całość w **czystym** środowisku i odtworzyć wszystkie liczby tekstu pracy.
  Wykonanie notebooków w istniejącym środowisku nie zamyka tego wymagania.
- [x] Odłożyć testy przed uczeniem imputacji, skalowania i selekcji. Docelowe potoki
  trzeba jeszcze sprawdzić po implementacji uczenia.
- [x] Sprawdzić dostępność czasową cech i wykluczyć etykietę oraz zmienne powstałe po zdarzeniu.
- [ ] Uzyskać wynik punktu odniesienia i porównać go z rzeczywistymi modelami.
- [ ] Uzasadnić wybrane metryki w tekście pracy; sam plan F1 i trzech metryk dodatkowych nie wystarcza.
- [ ] Zacytować dane, publikację źródłową, licencję i datę pobrania. Data pierwotnego
  pobrania jest nieznana — jawnie to zaznaczyć, nie wpisywać daty wykonania kodu.
- [ ] Zweryfikować brak danych osobowych i poufnych w plikach, wynikach i całej historii Git.
- [ ] Napisać rozdział o ograniczeniach i sprawdzić, czy wnioski nie sugerują przyczynowości.
- [ ] Dodać zgodne z rzeczywistością oświadczenie o zakresie wykorzystania AI.

### Dodatkowe wymagania PDF do zamknięcia

- [x] Zachować katalogi `data`, `notebooks`, `src`, `outputs`, `praca` i numerację notebooków.
- [x] Wykluczyć dane z Git i dostarczyć instrukcję pozyskania; `data/.gitignore` oraz główny `.gitignore`.
- [x] Zapisać wspólne funkcje w modułach i konfigurację w jednym miejscu; wyniki generuje kod.
- [x] Ograniczyć pytania badawcze do trzech; cele obejmują porównanie modeli, czujników i dwóch testów.
- [x] Przygotować diagram procesu w 00 i źródło [Mermaid](proces_analizy.mmd).
- [ ] Wstawić diagram do rozdziału Metodyka oraz uzasadnić metody i podział czasowy.
- [ ] Porównać punkt odniesienia i modele. Minimum poziomu podstawowego to dwa modele właściwe,
  ale temat 18 wymienia trzy — realizujemy regresję logistyczną, drzewo i las.
- [ ] Pokazać co najmniej trzy metryki z uzasadnieniem; plan obejmuje F1, precision, recall i balanced accuracy.
- [ ] W rozdziale Wyniki umieścić co najmniej trzy informacyjne wykresy, tabelę porównawczą,
  ważność cech i analizę błędów. Same wykresy EDA nie zastępują wyników modeli.
- [ ] Zebrać ceny i założenia sprzętowe do analizy kosztów albo jawnie uzasadnić ograniczenie
  do liczby/rodzaju czujników jako miary zastępczej. Nie traktować nieznanej ceny jako zera.
- [ ] Uzupełnić tekst pracy w strukturze z sekcji 7 poniżej; 20–30 stron tekstu zasadniczego,
  czcionka 11 pkt, interlinia 1.15, marginesy 2.5 cm, numeracja stron, podpisy i odwołania do tabel/rysunków.
- [ ] Napisać streszczenie 150–250 słów po uzyskaniu wyników.
- [ ] Dodać co najmniej osiem zweryfikowanych i cytowanych pozycji w jednym stylu;
  w tym dane i opisującą je publikację, jeśli istnieje.
- [ ] Uzupełnić README o rzeczywiste główne rezultaty i sprawdzić odtwarzanie w czystym środowisku.
- [ ] Sprawdzić historię commitów, dostęp opiekuna do repozytorium i aktualne odwołania w pliku Word.
- [ ] Przygotować około 10-minutową prezentację oraz potwierdzić dwie obowiązkowe konsultacje.
  Termin obrony i potwierdzenia konsultacji nie są zapisane w repozytorium; nie dopisujemy ich bez danych.

Pipeline wynika z naszej checklisty i dobrej organizacji eksperymentów. Zagnieżdżona
walidacja, SHAP i kalibracja nie są dodatkowymi obowiązkami dla podstawowego tematu 18.
Nie rozszerzamy wymagań o elementy przewidziane wyłącznie dla wyższych poziomów.

## 6. Oczekiwane rezultaty i ograniczenia

Rezultatem będą odtwarzalne notebooki, porównanie jakości modeli,
ocena wpływu ograniczenia zestawu czujników oraz wnioski wynikające
z przeprowadzonych eksperymentów. Projekt nie zakłada z góry, który model
okaże się najlepszy ani czy redukcja liczby czujników będzie uzasadniona.

Wyniki będą dotyczyć warunków reprezentowanych w wykorzystanym zbiorze danych.
Nie będą stanowiły potwierdzenia skuteczności systemu w dowolnym pomieszczeniu.
W analizie trzeba uwzględnić zależności czasowe między pomiarami,
ewentualną nierównowagę klas i różnice między okresami pomiarowymi.

## 7. Układ tekstu pracy według sekcji 3 opisu

| Element | Orientacyjny zakres | Materiał do opracowania |
| --- | --- | --- |
| Strona tytułowa | 1 strona | Temat, autor, studia, rok i opiekun |
| Streszczenie | 150–250 słów | Problem, dane, metoda, rzeczywisty wynik liczbowy i wniosek |
| 1. Wstęp | 2–3 strony | Kontekst, cel, trzy pytania i krótki przegląd literatury |
| 2. Charakterystyka zbioru danych | 3–5 stron | Źródło, licencja, zmienne, audyt i EDA z 00–01 |
| 3. Metodyka | 4–6 stron | Diagram, przygotowanie z 02, walidacja, potoki, metryki i wybór z 03 |
| 4. Wyniki | 5–8 stron | Wyniki z 03–04: baseline, modele, cechy, czujniki, dwa testy, ważność i błędy |
| 5. Dyskusja i ograniczenia | 2–4 strony | Znaczenie praktyczne, odniesienie do literatury i granice uogólnienia |
| 6. Wnioski | 1–2 strony | Odpowiedzi na trzy pytania, rekomendacja oparta na wynikach, dalsze badania |
| Bibliografia | Minimum 8 pozycji | Wyłącznie źródła zweryfikowane i przywołane w tekście |
| Załączniki | Według potrzeby | Repozytorium, dodatkowe tabele/wykresy, oświadczenie AI |

Objętości są orientacyjne i nie należy mechanicznie sumować górnych granic;
całość tekstu zasadniczego dla poziomu podstawowego to 20–30 stron.
To układ tekstu, nie dodatkowe notebooki. `praca/praca_koncowa.docx` pozostaje
szablonem do własnego opracowania i ma jeszcze stare odwołanie do nazwy notebooka 00.
Nie wpisujemy do niego wymyślonych wyników ani gotowych odpowiedzi przed eksperymentami.

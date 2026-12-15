# Plan pracy i stan obliczeń

**Temat 18:** Detekcja obecności osób na podstawie czujników środowiskowych.

**Rodzaj:** projekt końcowy na studiach podyplomowych Data Science.

**Aktualizacja:** 15 grudnia 2026 r.

**Stan:** obliczenia wykonane; materiał gotowy do konsultacji. Tekst DOCX do opracowania.

## Cel i pytania badawcze

Porównanie modeli rozpoznających obecność oraz wskazanie najmniejszego
zestawu czujników według jawnej reguły jakości. Przewidujemy obecność 0/1,
bez liczenia osób i bez ich identyfikowania.

1. Który z porównywanych modeli najlepiej wykrywa obecność osób?
2. Które czujniki są najbardziej przydatne i jaki najmniejszy zestaw zachowuje przyjętą jakość?
3. Czy jakość wybranych rozwiązań jest podobna na dwóch oryginalnych testach?

Odpowiedzi wraz z liczbami są w notebooku 07 i `outputs/tables/odpowiedzi_badawcze.csv`.

## Plan rozdziałów

Układ odpowiada rozdziałom w [szablonie pracy](../praca/praca_koncowa.docx).

| Rozdział | Co opisać | Materiały z projektu |
| --- | --- | --- |
| 1. Wstęp | Cel, pytania badawcze i możliwe zastosowania wykrywania obecności | Notebook 00 |
| 2. Charakterystyka zbioru danych | Źródło i sposób pomiaru, zmienne, udział obu klas i jakość danych | Notebooki 00–02 |
| 3. Metodyka | Cechy, podział czasowy, model bazowy, porównywane modele, metryki i reguła wyboru czujników | Notebooki 03–05, `config.yaml` |
| 4. Wyniki | Porównanie modeli w walidacji, ważność cech, wyniki na obu testach i analiza błędów | Notebooki 05–07, tabele i wykresy w `outputs/` |
| 5. Dyskusja i ograniczenia | Porównanie z literaturą, wpływ harmonogramu, ograniczenia pomiarów z jednego pokoju i koszt oceniany przez liczbę rodzajów pomiaru | Notebooki 06–07 |
| 6. Wnioski | Odpowiedzi na trzy pytania badawcze i wskazanie zestawu do dalszego sprawdzenia | Notebook 07 |

## Proponowana bibliografia

1. Candanedo, L. (2016). *Occupancy Detection* [zbiór danych]. UCI Machine Learning Repository. Źródło danych i licencji CC BY 4.0 do rozdziału 2. [DOI](https://doi.org/10.24432/C5X01N)
2. Candanedo, L. M., & Feldheim, V. (2016). Accurate occupancy detection of an office room from light, temperature, humidity and CO₂ measurements using statistical learning models. *Energy and Buildings, 112*, 28–39. Opis pomiarów i oznaczania obecności do rozdziału 2. W dyskusji porównaj podejścia, uwzględniając różne metryki. [DOI](https://doi.org/10.1016/j.enbuild.2015.11.071)
3. Azimi, S., & O’Brien, W. (2022). Fit-for-purpose: Measuring occupancy to support commercial building operations: A review. *Building and Environment, 212*, 108767. Przegląd zastosowań i doboru czujników do wstępu i dyskusji. [DOI](https://doi.org/10.1016/j.buildenv.2022.108767)
4. James, G., Witten, D., Hastie, T., Tibshirani, R., & Taylor, J. (2023). *An Introduction to Statistical Learning: With Applications in Python*. Springer. Rozdziały 4 i 8 książki przydadzą się do wyjaśnienia regresji logistycznej i drzew decyzyjnych. [DOI](https://doi.org/10.1007/978-3-031-38747-0)
5. Breiman, L. (2001). Random forests. *Machine Learning, 45*(1), 5–32. Źródło do opisu losowości i łączenia predykcji drzew w metodyce. [DOI](https://doi.org/10.1023/A:1010933404324)
6. Tashman, L. J. (2000). Out-of-sample tests of forecasting accuracy: An analysis and review. *International Journal of Forecasting, 16*(4), 437–450. Uzasadnienie, dlaczego dane do uczenia powinny poprzedzać dane do oceny w walidacji czasowej. [DOI](https://doi.org/10.1016/S0169-2070%2800%2900065-0)
7. Sokolova, M., & Lapalme, G. (2009). A systematic analysis of performance measures for classification tasks. *Information Processing & Management, 45*(4), 427–437. Źródło do wyjaśnienia macierzy pomyłek, precyzji, czułości i F1. [DOI](https://doi.org/10.1016/j.ipm.2009.03.002)
8. Fisher, A., Rudin, C., & Dominici, F. (2019). All models are wrong, but many are useful: Learning a variable’s importance by studying an entire class of prediction models simultaneously. *Journal of Machine Learning Research, 20*(177), 1–81. Źródło do wyjaśnienia ważności permutacyjnej i interpretacji roli światła. [Artykuł](https://www.jmlr.org/papers/v20/18-760.html)

Przy zbiorze UCI podaj datę pobrania, jeśli jest znana. Liczby uzyskane w projekcie powiąż z własnymi tabelami i wykresami. Literaturę wykorzystaj do uzasadnienia metod i omówienia wyników.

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


## Odtwarzanie

Instrukcja uruchomienia jest w [README](../README.md). Wykonanie notebooków
w osobnych sesjach dokumentuje `outputs/tables/notebook_execution.json`.
W [raporcie powtórzenia](../outputs/tables/full_reproduction.json) są wyniki porównania tabel i grafik.
Polecenie `src.reproduce` wykonuje obliczenia bez wcześniejszych wyników i sprawdza testy funkcji.
Oba testy były już znane przed audytem. Zmiana modelu na podstawie tych wyników
wymagałaby oceny na nowym, wcześniej niewidzianym okresie.

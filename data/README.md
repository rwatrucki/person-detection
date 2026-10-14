# Dane

Źródło: Occupancy Detection, UCI Machine Learning Repository, ID 357.
https://archive.ics.uci.edu/dataset/357/occupancy+detection

Autor: Luis Candanedo. Licencja: CC BY 4.0.
DOI zbioru: https://doi.org/10.24432/C5X01N

Oryginalne pliki umieszczamy bez zmian w `raw/`:
- `datatraining.txt` — zbiór treningowy;
- `datatest.txt` i `datatest2.txt` — dwa zbiory testowe.

Na stronie UCI wybierz Download, rozpakuj archiwum i skopiuj trzy pliki
do `data/raw/`. Automatyczne pobieranie przygotujemy w notebooku
`00_pozyskanie_danych.ipynb`.

Zachowujemy oryginalny podział. Nie łączymy plików w celu losowego podziału.
Modele, parametry, zestawy czujników i progi dobieramy na danych treningowych.

Pliki przetworzone zapisujemy w `processed/`. Danych nie dodajemy do Git.
Po pobraniu zapiszemy datę pobrania i sumy kontrolne plików.

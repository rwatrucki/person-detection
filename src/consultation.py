"""Proste podsumowania wyliczane z tabel, bez ręcznego przepisywania liczb."""

import pandas as pd

from src.plotting import MODEL_LABELS


def research_answers(selected, results, summary=None):
    if summary is None:
        from src.reporting import read_table
        summary = read_table("model_summary")
    overall = summary.loc[summary.model.ne("dummy")].sort_values(
        ["mean_f1", "std_f1", "candidate"], ascending=[False, True, True]).iloc[0]
    full = selected.loc[selected.best_full].iloc[0]
    minimal = selected.loc[selected.solution.eq("minimal")].iloc[0]
    minimal_tests = results.loc[results.solution.eq("minimal")].set_index("test_set")
    full_tests = results.loc[results.solution.eq(full.solution)].set_index("test_set")
    test_note = ("Ten wariant jest na liście testowej." if overall.candidate in selected.candidate.values
                 else "Tego wariantu nie ma na liście pięciu rozwiązań testowych.")
    return pd.DataFrame([
        {"pytanie": "Który model najlepiej wykrywa obecność?",
         "odpowiedz": f"W walidacji najwyższe średnie F1 uzyskał model {MODEL_LABELS[overall.model].lower()}, "
                      f"{overall.variant}, F1 = {overall.mean_f1:.4f}. {test_note} "
                      f"Przy czterech pomiarach wygrywa {MODEL_LABELS[full.model].lower()}. "
                      f"Średnie F1 w walidacji: {full.mean_f1:.4f}. "
                      f"F1 na test_1: {full_tests.loc['test_1', 'f1']:.4f}, na test_2: {full_tests.loc['test_2', 'f1']:.4f}. "
                      "Listę rozwiązań ustaliłem na podstawie walidacji.",
         "dowod": "model_summary.csv, selected_solutions.csv, test_results.csv"},
        {"pytanie": "Jaki najmniejszy zestaw zachowuje przyjętą jakość?",
         "odpowiedz": f"Wybrany wariant to {minimal.variant}. Liczba rodzajów pomiaru wynosi {minimal.n_sensors}. "
                      f"Model to {MODEL_LABELS[minimal.model].lower()}. "
                      f"Średnie F1: {minimal.mean_f1:.4f}, wymagane co najmniej {minimal.required_f1:.4f}. "
                      "Jest to najmniejszy zestaw wśród zbadanych wariantów i według przyjętej reguły. "
                      "Kalendarz zakłada dostęp do zegara. Liczba rodzajów pomiaru jest tylko przybliżeniem kosztu.",
         "dowod": "model_summary.csv, selected_solutions.csv, importance_validation.csv"},
        {"pytanie": "Czy jakość jest podobna na dwóch testach?",
         "odpowiedz": f"Dla mniejszego zestawu F1: test_1 = {minimal_tests.loc['test_1', 'f1']:.4f}, "
                      f"test_2 = {minimal_tests.loc['test_2', 'f1']:.4f}. "
                      f"Różnica wynosi {abs(minimal_tests.loc['test_1', 'f1'] - minimal_tests.loc['test_2', 'f1']):.4f}. "
                      "To opis różnicy w tych dwóch okresach, bez dowodu równej jakości w innych warunkach.",
         "dowod": "test_results.csv, test_error_summary.csv"},
    ])


def sensor_quality_summary(summary):
    """Najlepszy zbadany kandydat dla każdej liczby czujników."""
    proper = summary.loc[summary.model.ne("dummy")].sort_values(
        ["mean_f1", "std_f1", "candidate"], ascending=[False, True, True])
    return proper.drop_duplicates("n_sensors").sort_values("n_sensors")


def error_observations(errors, results, solution="minimal"):
    paragraphs = []
    for split in ["test_1", "test_2"]:
        score = results.loc[results.solution.eq(solution) & results.test_set.eq(split)].iloc[0]
        groups = errors.loc[errors.solution.eq(solution) & errors.test_set.eq(split)].set_index("near_transition")
        near, far = groups.loc[True], groups.loc[False]
        paragraphs.append(
            f"**{split}**. Liczba pomiarów z fałszywym alarmem wyniosła {int(score.fp)}, a z pominięciem {int(score.fn)}. "
            f"W okolicy zmiany stanu błędne było {near.udzial_bledow:.2%} pomiarów "
            f"({int(near.bledy)} z {int(near.liczba)}), a poza nią {far.udzial_bledow:.2%} "
            f"({int(far.bledy)} z {int(far.liczba)}). Dotyczy to minut, a nie liczby oddzielnych zdarzeń.")
    return paragraphs


def calendar_observation(summary, selected):
    minimal = selected.loc[selected.solution.eq("minimal")].iloc[0]
    if not minimal.calendar:
        return "Wybrany wariant nie korzysta z kalendarza."
    without = minimal.variant.replace("__calendar", "")
    before = summary.loc[summary.model.eq(minimal.model) & summary.variant.eq(without)
                         & summary.parameters.eq(minimal.parameters)].iloc[0]
    return (f"**Przykład dla wybranego mniejszego zestawu:** przy tych samych parametrach "
            f"{without} bez kalendarza dało F1 = {before.mean_f1:.4f}, "
            f"a z kalendarzem F1 = {minimal.mean_f1:.4f}. "
            f"Zmiana wynosi {minimal.mean_f1 - before.mean_f1:+.4f}. "
            f"Wariant bez kalendarza {'osiąga' if before.mean_f1 >= minimal.required_f1 else 'nie osiąga'} "
            f"minimum F1 = {minimal.required_f1:.4f} w walidacji.")

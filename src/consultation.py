"""Proste podsumowania wyliczane z tabel, bez ręcznego przepisywania liczb."""

import pandas as pd

from src.plotting import MODEL_LABELS


def research_answers(selected, results, summary=None):
    if summary is None:
        from src.reporting import read_table
        summary = read_table("model_summary")
    overall = summary.loc[summary.model.ne("dummy")].iloc[0]
    full = selected.loc[selected.best_full].iloc[0]
    minimal = selected.loc[selected.solution.eq("minimal")].iloc[0]
    minimal_tests = results.loc[results.solution.eq("minimal")].set_index("test_set")
    full_tests = results.loc[results.solution.eq(full.solution)].set_index("test_set")
    return pd.DataFrame([
        {"pytanie": "Który model najlepiej wykrywa obecność?",
         "odpowiedz": f"Najwyższe średnie F1 w całym porównaniu: {MODEL_LABELS[overall.model]}, "
                      f"{overall.variant}, F1 = {overall.mean_f1:.4f}. "
                      f"Spośród wariantów z czterema czujnikami wybrano: {MODEL_LABELS[full.model]}. "
                      f"Średnie F1 w walidacji: {full.mean_f1:.4f}. "
                      f"F1 na test_1: {full_tests.loc['test_1', 'f1']:.4f}, na test_2: {full_tests.loc['test_2', 'f1']:.4f}. "
                      "Wybór pochodzi z walidacji; po testach nie wybierano nowego modelu.",
         "dowod": "selected_solutions.csv, test_results.csv"},
        {"pytanie": "Jaki najmniejszy zestaw zachowuje przyjętą jakość?",
         "odpowiedz": f"{minimal.variant}; {minimal.n_sensors} czujnik. Model: {MODEL_LABELS[minimal.model]}. "
                      f"Średnie F1: {minimal.mean_f1:.4f}, wymagane co najmniej {minimal.required_f1:.4f}. "
                      "Jest to najmniejszy zestaw wśród zbadanych wariantów i według przyjętej reguły. "
                      "Kalendarz zakłada dostęp do zegara. Liczba czujników upraszcza koszt; nie podano cen urządzeń.",
         "dowod": "model_summary.csv, selected_solutions.csv, importance_validation.csv"},
        {"pytanie": "Czy jakość jest podobna na dwóch testach?",
         "odpowiedz": f"Dla mniejszego zestawu F1: test_1 = {minimal_tests.loc['test_1', 'f1']:.4f}, "
                      f"test_2 = {minimal_tests.loc['test_2', 'f1']:.4f}; "
                      f"różnica = {abs(minimal_tests.loc['test_1', 'f1'] - minimal_tests.loc['test_2', 'f1']):.4f}. "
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
            f"**{split}, mniejszy zestaw:** {int(score.fp)} fałszywych alarmów i {int(score.fn)} pominiętych obecności. "
            f"W okolicy zmiany stanu błędne było {near.udzial_bledow:.2%} pomiarów "
            f"({int(near.bledy)} z {int(near.liczba)}), a poza nią {far.udzial_bledow:.2%} "
            f"({int(far.bledy)} z {int(far.liczba)}). Dotyczy to minut, a nie liczby oddzielnych zdarzeń.")
    return paragraphs


def calendar_observation(summary, selected):
    minimal = selected.loc[selected.solution.eq("minimal")].iloc[0]
    without = minimal.variant.replace("__calendar", "")
    before = summary.loc[summary.model.eq(minimal.model) & summary.variant.eq(without)
                         & summary.parameters.eq(minimal.parameters)].iloc[0]
    return (f"**Przykład dla wybranego mniejszego zestawu:** przy tych samych parametrach "
            f"{without} bez kalendarza dało F1 = {before.mean_f1:.4f}, "
            f"a z kalendarzem F1 = {minimal.mean_f1:.4f}. "
            f"Zmiana wynosi {minimal.mean_f1 - before.mean_f1:+.4f}. "
            f"Wariant bez kalendarza {'spełnia' if before.mean_f1 >= minimal.required_f1 else 'nie spełnia'} "
            f"przyjętą granicę {minimal.required_f1:.4f}. To porównanie walidacyjne, bez dobierania cech na testach.")

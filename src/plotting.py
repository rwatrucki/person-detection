"""Wspólne wykresy. Funkcje zwracają rysunek; zapis wykonuje reporting.py."""

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from sklearn.metrics import ConfusionMatrixDisplay
from sklearn.tree import plot_tree

from src.analysis import STATE_LABELS
from src.data import MEASUREMENTS

COLORS = {"Brak osób": "#2878a0", "Obecność": "#cf7b28"}
UNITS = {"Temperature": "Temperatura [°C]", "Humidity": "Wilgotność [%]",
         "Light": "Światło [lx]", "CO2": "CO₂ [ppm]", "HumidityRatio": "HumidityRatio [kg/kg]"}
MODEL_LABELS = {"dummy": "Stała odpowiedź: brak osób", "logistic_regression": "Regresja logistyczna",
                "decision_tree": "Drzewo decyzyjne", "random_forest": "Las losowy"}
SOLUTION_LABELS = {**{k + "_full": v for k, v in MODEL_LABELS.items()}, "minimal": "Wybrany mniejszy zestaw"}
FEATURE_LABELS = {"Light": "Światło", "CO2": "CO₂", "Humidity": "Wilgotność", "Temperature": "Temperatura",
                  "is_weekend": "Czy weekend", "hour_sin": "Godzina: sinus", "hour_cos": "Godzina: cosinus",
                  "weekday_sin": "Dzień tygodnia: sinus", "weekday_cos": "Dzień tygodnia: cosinus"}


def plot_classes(classes):
    fig, ax = plt.subplots(figsize=(7, 4))
    bars = ax.bar(classes.index, classes.liczba, color=list(COLORS.values()))
    ax.bar_label(bars, labels=[f"{n} ({share:.1f}%)" for n, share in
                              zip(classes.liczba, classes.udzial_pct)], padding=3)
    ax.set(ylabel="Liczba pomiarów", title="Obecność i brak osób — trening")
    ax.margins(y=0.15)
    fig.tight_layout()
    return fig


def plot_measurements(frame):
    fig, axes = plt.subplots(6, 1, figsize=(13, 12), sharex=True)
    for ax, column in zip(axes, MEASUREMENTS):
        ax.plot(frame.date, frame[column], lw=0.7, color=COLORS["Brak osób"])
        ax.set_ylabel(UNITS[column])
    axes[-1].step(frame.date, frame.Occupancy, where="post", color=COLORS["Obecność"], lw=0.8)
    axes[-1].set(ylabel="Obecność", yticks=[0, 1], xlabel="Data pomiaru")
    axes[-1].xaxis.set_major_formatter(mdates.DateFormatter("%d.%m\n%H:%M"))
    fig.suptitle("Pomiary i obecność w czasie — trening")
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    return fig


def plot_distributions(frame):
    data = frame.assign(Stan=frame.Occupancy.map(STATE_LABELS))
    fig, axes = plt.subplots(5, 2, figsize=(13, 16))
    for i, column in enumerate(MEASUREMENTS):
        sns.histplot(data=data, x=column, hue="Stan", hue_order=list(COLORS), palette=COLORS,
                     stat="density", common_norm=False, bins=35, element="step", ax=axes[i, 0])
        axes[i, 0].set(xlabel=UNITS[column], ylabel="Gęstość")
        sns.boxplot(data=data, x="Stan", y=column, hue="Stan", order=list(COLORS),
                    palette=COLORS, legend=False, fliersize=2, ax=axes[i, 1])
        axes[i, 1].set(xlabel="", ylabel=UNITS[column])
    fig.suptitle("Rozkłady w obu klasach — trening")
    fig.tight_layout(rect=(0, 0, 1, 0.98))
    return fig


def plot_correlations(frame):
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    for ax, method in zip(axes, ["pearson", "spearman"]):
        corr = frame[[*MEASUREMENTS, "Occupancy"]].corr(method=method)
        sns.heatmap(corr, annot=True, fmt=".2f", vmin=-1, vmax=1, cmap="vlag",
                    square=True, ax=ax, cbar=method == "spearman")
        ax.set_title(method.capitalize())
    fig.tight_layout()
    return fig


def plot_light_co2(frame):
    fig, ax = plt.subplots(figsize=(8, 5))
    for state, group in frame.groupby("Occupancy"):
        label = STATE_LABELS[state]
        ax.scatter(group.Light, group.CO2, s=8, alpha=0.25, label=label, color=COLORS[label], rasterized=True)
    ax.set(xlabel=UNITS["Light"], ylabel=UNITS["CO2"], title="Światło i CO₂ — trening")
    ax.legend()
    fig.tight_layout()
    return fig


def plot_time_dependence(hourly, autocorr):
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    axes[0].bar(hourly.index, hourly.udzial_obecnosci * 100, color=COLORS["Brak osób"])
    axes[0].set(xlabel="Godzina", ylabel="Obecność [% pomiarów]", ylim=(0, 100),
                xticks=range(0, 24, 2), title="Obecność według godziny")
    sns.heatmap(autocorr, annot=True, fmt=".2f", cmap="vlag", vmin=-1, vmax=1, ax=axes[1])
    axes[1].set_title("Autokorelacja")
    axes[1].set_xticklabels([label.split("_")[-1] for label in autocorr.columns], rotation=0)
    axes[1].set_xlabel("Odstęp w liczbie pomiarów")
    fig.tight_layout()
    return fig


def plot_cyclic_hour():
    hours = np.arange(24)
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.plot(np.sin(2 * np.pi * hours / 24), np.cos(2 * np.pi * hours / 24), "o-")
    offsets = {0: (8, 14), 6: (-44, 10), 12: (8, -18), 18: (8, 10), 23: (-45, 10)}
    for hour, offset in offsets.items():
        ax.annotate(f"{hour}:00", (np.sin(2 * np.pi * hour / 24), np.cos(2 * np.pi * hour / 24)),
                    xytext=offset, textcoords="offset points")
    ax.set(xlabel="hour_sin", ylabel="hour_cos", title="Godzina zapisana jako punkt na okręgu",
           xlim=(-1.25, 1.25), ylim=(-1.25, 1.25), aspect="equal")
    fig.tight_layout()
    return fig


def plot_validation(train, splits):
    fig, ax = plt.subplots(figsize=(12, 4))
    for number, (fit, check) in enumerate(splits, 1):
        ax.plot(train.iloc[fit].date, np.full(len(fit), number), lw=14, color="#2878a0",
                label="Uczenie" if number == 1 else None, solid_capstyle="butt")
        ax.plot(train.iloc[check].date, np.full(len(check), number), lw=14, color="#cf7b28",
                label="Sprawdzanie" if number == 1 else None, solid_capstyle="butt")
    ax.set(yticks=range(1, len(splits) + 1), ylabel="Numer podziału", xlabel="Data pomiaru",
           title="Wcześniejsze dane uczą model, późniejsze sprawdzają wynik", ylim=(0.5, len(splits) + 0.5))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d.%m\n%H:%M"))
    ax.legend(loc="upper left", bbox_to_anchor=(1, 1))
    fig.tight_layout()
    return fig


def plot_process():
    fig, ax = plt.subplots(figsize=(15, 4))
    ax.set(xlim=(-0.7, 5.7), ylim=(-1.5, 0.9))
    ax.axis("off")
    stages = ["Trening", "Analiza danych", "Czyszczenie\ni cechy", "Porównanie modeli\ni czujników",
              "Ustalenie\nrozwiązań", "Dwa testy\ni wnioski"]
    for i, label in enumerate(stages):
        ax.text(i, 0, label, ha="center", va="center", fontsize=10,
                bbox={"boxstyle": "round,pad=0.6", "facecolor": "#d8edf5", "edgecolor": "#52616b"})
        if i < 5:
            ax.annotate("", xy=(i + 0.62, 0), xytext=(i + 0.39, 0), arrowprops={"arrowstyle": "->", "color": "#28485e", "lw": 1.6})
    ax.text(0, -1.05, "Dwa oryginalne testy\nodłożone przed modelowaniem", ha="center", va="center",
            bbox={"boxstyle": "round,pad=0.5", "facecolor": "#fff0d6", "edgecolor": "#9b6829"})
    ax.annotate("", xy=(5, -0.3), xytext=(0.65, -1.05),
                arrowprops={"arrowstyle": "->", "color": "#28485e", "lw": 1.6, "connectionstyle": "angle,angleA=0,angleB=-90,rad=12"})
    ax.set_title("Przebieg analizy: wybór rozwiązania poprzedza ocenę testową")
    fig.tight_layout()
    return fig


def plot_model_comparison(baseline, selected):
    fig, ax = plt.subplots(figsize=(10, 5))
    full = selected.loc[selected.solution.ne("minimal")]
    positions = np.arange(len(full))
    labels = [MODEL_LABELS[m] for m in full.model]
    original = baseline.set_index("model").loc[full.model]
    ax.bar(positions - 0.19, original.mean_f1, width=0.36, label="Ustawienia początkowe", color="#a6cde0")
    ax.bar(positions + 0.19, full.mean_f1, width=0.36, label="Po doborze parametrów i cech", color="#2878a0")
    ax.errorbar(positions + 0.19, full.mean_f1, yerr=full.std_f1, fmt="none", color="black", capsize=4)
    ax.set(xticks=positions, xticklabels=labels, ylabel="Średnie F1 obecności", ylim=(0, 1.05),
           title="Porównanie modeli z czterema czujnikami — walidacja")
    ax.legend(loc="upper left", bbox_to_anchor=(0, -0.10), ncol=2)
    fig.tight_layout()
    return fig


def plot_sensor_quality(summary, selected):
    proper = summary.loc[summary.model.ne("dummy")]
    best = proper.sort_values("mean_f1", ascending=False).drop_duplicates("variant")
    fig, ax = plt.subplots(figsize=(10, 5))
    for i, row in enumerate(best.itertuples()):
        shift = ((i % 7) - 3) * 0.035
        ax.scatter(row.n_sensors + shift, row.mean_f1, color="#5995b5", s=24, alpha=0.8,
                   label="Najlepszy wynik wariantu cech" if i == 0 else None)
    minimum = selected.loc[selected.solution.eq("minimal")].iloc[0]
    reference = selected.loc[selected.best_full].iloc[0]
    ax.scatter(minimum.n_sensors, minimum.mean_f1, marker="*", s=240, color="#cf7b28", label="Wybrany mniejszy zestaw", zorder=5)
    ax.scatter(4, reference.mean_f1, marker="D", s=70, color="#2878a0", label="Najlepszy pełny zestaw", zorder=5)
    ax.axhline(minimum.required_f1, ls="--", color="#9b6829", label="Granica dopuszczalnego spadku F1")
    ax.set(xticks=[1, 2, 3, 4], xlabel="Liczba rodzajów pomiaru", ylabel="Średnie F1 obecności",
           title="Liczba czujników a jakość — walidacja", ylim=(0, 1.03))
    ax.legend(loc="lower right")
    fig.tight_layout()
    return fig


def plot_importance(importance, solutions):
    fig, axes = plt.subplots(1, len(solutions), figsize=(7 * len(solutions), 6), squeeze=False)
    for ax, solution in zip(axes[0], solutions):
        data = importance.loc[importance.solution.eq(solution)]
        summary = data.groupby("cecha_lub_grupa").sredni_spadek_f1.agg(["mean", "min", "max"]).sort_values("mean")
        summary.index = summary.index.map(lambda label: FEATURE_LABELS.get(label, label))
        ax.barh(summary.index, summary["mean"], color="#2878a0")
        ax.errorbar(summary["mean"], summary.index,
                    xerr=np.vstack([summary["mean"] - summary["min"], summary["max"] - summary["mean"]]),
                    fmt="none", color="black", capsize=3)
        ax.axvline(0, color="gray", lw=0.7)
        ax.set(xlabel="Spadek F1 po przemieszaniu", title=SOLUTION_LABELS[solution] + "\nKreski: zakres dwóch przedziałów")
    fig.tight_layout()
    return fig


def plot_confusion_matrices(results, solutions):
    fig, axes = plt.subplots(len(solutions), 2, figsize=(11, 4 * len(solutions)), squeeze=False)
    for row_index, solution in enumerate(solutions):
        for column_index, split in enumerate(["test_1", "test_2"]):
            row = results.loc[results.solution.eq(solution) & results.test_set.eq(split)].iloc[0]
            matrix = np.array([[row.tn, row.fp], [row.fn, row.tp]], dtype=int)
            ax = axes[row_index, column_index]
            ConfusionMatrixDisplay(matrix, display_labels=["Brak osób", "Obecność"]).plot(
                ax=ax, colorbar=False, cmap="Blues", values_format="d")
            ax.grid(False)
            ax.set(title=f"{SOLUTION_LABELS[solution]} — {split}", xlabel="Odpowiedź modelu", ylabel="Stan rzeczywisty")
    fig.tight_layout()
    return fig


def plot_test_metrics(results):
    fig, axes = plt.subplots(1, 2, figsize=(14, 5), sharey=True)
    for ax, split in zip(axes, ["test_1", "test_2"]):
        data = results.loc[results.test_set.eq(split)]
        positions = np.arange(len(data))
        for offset, metric, label in [(-0.25, "f1", "F1"), (0, "precision", "Precyzja"), (0.25, "recall", "Czułość")]:
            ax.bar(positions + offset, data[metric], width=0.24, label=label)
        ax.set(xticks=positions, xticklabels=[SOLUTION_LABELS[s] for s in data.solution],
               ylim=(0, 1.05), title=split, ylabel="Wynik (0–1)")
        ax.tick_params(axis="x", labelrotation=25)
        for label in ax.get_xticklabels():
            label.set_ha("right")
    axes[1].legend(loc="upper left", bbox_to_anchor=(1, 1))
    fig.suptitle("Końcowa ocena rozwiązań ustalonych przed testami")
    fig.tight_layout()
    return fig


def plot_errors_in_time(predictions, solutions):
    fig, axes = plt.subplots(len(solutions), 2, figsize=(15, 3.2 * len(solutions)), squeeze=False)
    for i, solution in enumerate(solutions):
        for j, split in enumerate(["test_1", "test_2"]):
            data = predictions.loc[predictions.solution.eq(solution) & predictions.test_set.eq(split)]
            ax = axes[i, j]
            ax.step(data.date, data.actual, where="post", lw=0.8, color="#2878a0", label="Stan rzeczywisty")
            ax.step(data.date, data.prediction, where="post", lw=0.6, color="gray", alpha=0.6, label="Odpowiedź modelu")
            for kind, color, label in [("FP", "#cf7b28", "Fałszywy alarm"), ("FN", "#b12d35", "Pominięta obecność")]:
                subset = data.loc[data.error.eq(kind)]
                ax.scatter(subset.date, subset.prediction, s=12, color=color, label=label, zorder=5)
            ax.set(yticks=[0, 1], ylim=(-0.15, 1.2), title=f"{SOLUTION_LABELS[solution]} — {split}")
            ax.xaxis.set_major_formatter(mdates.DateFormatter("%d.%m\n%H:%M"))
    axes[0, 1].legend(loc="upper left", bbox_to_anchor=(1, 1))
    fig.tight_layout()
    return fig


def plot_small_tree(pipeline, columns):
    fig, ax = plt.subplots(figsize=(20, 8))
    plot_tree(pipeline.named_steps["model"], feature_names=[UNITS.get(c, c) for c in columns],
              class_names=["Brak osób", "Obecność"], max_depth=2, filled=True,
              rounded=True, proportion=True, impurity=False, precision=2, fontsize=9, ax=ax)
    for label in ax.texts:
        text = label.get_text().replace("samples = ", "Pomiary: ")
        text = text.replace("value = ", "Udziały [brak, obecność]: ").replace("class = ", "Odpowiedź: ")
        label.set_text(text.replace("True", "Tak").replace("False", "Nie"))
    ax.set_title("Początek wybranego drzewa — dalsze gałęzie zaznaczono wielokropkiem")
    fig.tight_layout()
    return fig

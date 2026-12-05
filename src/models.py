"""Przygotowanie walidacji i niedopasowanych potoków. Moduł nie uczy modeli."""

from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_selection import VarianceThreshold
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import TimeSeriesSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

from src.data import load_config


def make_time_cv() -> TimeSeriesSplit:
    """Te same granice czasowe dla wszystkich modeli i zestawów cech."""
    config = load_config()["validation"]
    return TimeSeriesSplit(n_splits=config["n_splits"],
                           test_size=config["test_size"], gap=config["gap"])


def make_preprocessor(scale: bool = True) -> Pipeline:
    """Nowy potok imputacji i skalowania; fit tylko na treningu danego folda."""
    steps = [("imputer", SimpleImputer(strategy="median", keep_empty_features=True))]
    if scale:
        steps.append(("scaler", StandardScaler()))
    return Pipeline(steps).set_output(transform="pandas")


def make_model_pipeline(columns, model, scale=True, remove_constant=False) -> Pipeline:
    """ColumnTransformer → opcjonalna selekcja → model. Bez wywołania fit.

    Selekcja stałych cech jest domyślnie wyłączona, bo krótki trening może nie
    zawierać np. weekendu. Ewentualna selekcja musi uczyć się wewnątrz folda.
    """
    forbidden = {"Occupancy", "date", "row_id"}.intersection(columns)
    if forbidden:
        raise ValueError(f"Niedozwolone cechy modelu: {sorted(forbidden)}")
    transformer = ColumnTransformer(
        [("numeric", make_preprocessor(scale), list(columns))],
        remainder="drop", verbose_feature_names_out=False,
    ).set_output(transform="pandas")
    selector = VarianceThreshold() if remove_constant else "passthrough"
    return Pipeline([("preparation", transformer), ("selection", selector),
                     ("model", clone(model))])


def model_templates(columns) -> dict[str, Pipeline]:
    """Cztery kandydatury ze wspólnym seedem. Samo utworzenie niczego nie trenuje."""
    seed = int(load_config()["random_seed"])
    estimators = {
        "dummy": (DummyClassifier(strategy="most_frequent", random_state=seed), False),
        "logistic_regression": (LogisticRegression(max_iter=1000, random_state=seed), True),
        "decision_tree": (DecisionTreeClassifier(random_state=seed), False),
        "random_forest": (RandomForestClassifier(n_estimators=100, random_state=seed, n_jobs=1), False),
    }
    return {name: make_model_pipeline(columns, model, scale=scale)
            for name, (model, scale) in estimators.items()}

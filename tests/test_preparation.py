"""Kontrole odczytu, zależności czujników i ochrony przed wyciekiem."""
from pathlib import Path
from hashlib import sha256
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from src.data import MEASUREMENTS, load_config, load_dataset, load_training_data, set_seed
from src.features import CALENDAR_FEATURES, clean_data, feature_sets, make_features
from src.models import make_model_pipeline, make_preprocessor, make_time_cv


class PreparationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.train = load_training_data()

    def test_seed_has_one_source(self):
        self.assertEqual(set_seed(), load_config()["random_seed"])
        first = np.random.random(5)
        set_seed()
        np.testing.assert_array_equal(first, np.random.random(5))

    def test_cleaning_preserves_current_data(self):
        pd.testing.assert_frame_equal(clean_data(self.train), self.train)

    def test_invalid_physical_measurement_is_rejected(self):
        altered = self.train.head().copy()
        altered.loc[altered.index[0], "Humidity"] = 101
        with self.assertRaises(ValueError):
            clean_data(altered)

    def test_features_do_not_use_target_or_future_rows(self):
        expected = make_features(self.train)
        pd.testing.assert_frame_equal(expected, make_features(self.train.drop(columns="Occupancy")))
        pd.testing.assert_frame_equal(expected.iloc[:5], make_features(self.train.iloc[:5]))
        self.assertFalse({"date", "row_id", "Occupancy"}.intersection(expected.columns))

    def test_cyclic_hour_is_continuous_across_midnight(self):
        sample = self.train.head(2).copy()
        sample["date"] = pd.to_datetime(["2026-12-04 23:59:00", "2026-12-05 00:01:00"])
        encoded = make_features(sample)[["hour_sin", "hour_cos"]].to_numpy()
        self.assertLess(np.linalg.norm(encoded[0] - encoded[1]), 0.01)

    def test_variant_needs_only_its_measurements_and_optional_clock(self):
        sample = self.train.head()
        all_features = make_features(sample)
        for name, spec in feature_sets().items():
            inputs = list(spec["sensors"])
            if spec["humidity_ratio"]:
                inputs.append("HumidityRatio")
            if spec["calendar"]:
                inputs.append("date")
            pd.testing.assert_frame_equal(make_features(sample[inputs], name),
                                          all_features[spec["columns"]])

    def test_sensor_dependencies_and_all_subsets(self):
        variants = feature_sets()
        self.assertEqual(len(variants), 38)
        self.assertEqual(len({tuple(v["sensors"]) for v in variants.values()}), 15)
        for variant in variants.values():
            self.assertEqual(variant["n_sensors"], len(variant["sensors"]))
            if variant["humidity_ratio"]:
                self.assertTrue({"Temperature", "Humidity"}.issubset(variant["sensors"]))
            if variant["calendar"]:
                self.assertTrue(set(CALENDAR_FEATURES).issubset(variant["columns"]))

    def test_temporal_folds_have_gap_and_both_classes(self):
        for fit_idx, val_idx in make_time_cv().split(self.train):
            self.assertLess(self.train.iloc[fit_idx].date.max(), self.train.iloc[val_idx].date.min())
            self.assertEqual(val_idx[0] - fit_idx[-1] - 1, load_config()["validation"]["gap"])
            self.assertEqual(self.train.iloc[fit_idx].Occupancy.nunique(), 2)
            self.assertEqual(self.train.iloc[val_idx].Occupancy.nunique(), 2)

    def test_preprocessor_does_not_fit_on_validation(self):
        fit_idx, val_idx = next(make_time_cv().split(self.train))
        fit = self.train.iloc[fit_idx][MEASUREMENTS]
        val = self.train.iloc[val_idx][MEASUREMENTS].copy()
        val.iloc[0, 0] = np.nan
        prep = make_preprocessor()
        prep.fit(fit)
        mean_before = prep.named_steps["scaler"].mean_.copy()
        transformed = prep.transform(val)
        np.testing.assert_array_equal(mean_before, prep.named_steps["scaler"].mean_)
        np.testing.assert_allclose(mean_before, fit.mean().to_numpy())
        self.assertFalse(transformed.isna().any().any())

    def test_model_template_is_unfitted_and_drops_other_columns(self):
        pipeline = make_model_pipeline(["Light"], LogisticRegression(random_state=set_seed()))
        self.assertFalse(hasattr(pipeline.named_steps["model"], "classes_"))
        self.assertEqual(pipeline.named_steps["preparation"].remainder, "drop")
        with self.assertRaises(ValueError):
            make_model_pipeline(["Occupancy"], LogisticRegression())

    def test_loader_rejects_bad_schema_target_and_time(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            source = self.train.head(5).copy()
            for kind in ["schema", "target", "time", "infinity"]:
                altered = source.copy()
                if kind == "schema":
                    altered = altered.drop(columns="Light")
                elif kind == "target":
                    altered.iloc[0, altered.columns.get_loc("Occupancy")] = 2
                elif kind == "time":
                    altered = altered.iloc[::-1]
                else:
                    altered.iloc[0, altered.columns.get_loc("CO2")] = np.inf
                altered.to_csv(folder / "datatraining.txt")
                with patch("src.data.ensure_dataset", return_value=folder):
                    with self.assertRaises(ValueError, msg=kind):
                        load_dataset("train")

    def test_extraction_ignores_stale_marker_and_zip_paths(self):
        from src.data import ensure_dataset
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            raw, extracted = root / "raw", root / "extracted"
            raw.mkdir()
            extracted.mkdir()
            (extracted / ".complete").touch()
            files = ["datatraining.txt", "datatest.txt", "datatest2.txt"]
            with ZipFile(raw / "occupancy+detection.zip", "w") as archive:
                for name in files:
                    archive.writestr("../../" + name, "example")
            config = {"paths": {"raw_data": "raw", "extracted_data": "extracted"},
                      "dataset": {"training_file": files[0], "test_files": files[1:],
                                  "sha256": {name: sha256(b"example").hexdigest() for name in files}}}
            with patch("src.data.PROJECT_ROOT", root), patch("src.data.load_config", return_value=config):
                self.assertEqual(ensure_dataset(), extracted)
                self.assertTrue(all((extracted / name).is_file() for name in files))
                self.assertFalse((root / "datatraining.txt").exists())
                (extracted / files[0]).write_bytes(b"inna wersja")
                with self.assertRaisesRegex(ValueError, "SHA-256"):
                    ensure_dataset()


if __name__ == "__main__":
    unittest.main()

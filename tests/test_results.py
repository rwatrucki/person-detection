"""Kontrole liczenia wyników i wyboru zestawu przed oceną testową."""

import json
import unittest

import numpy as np
import pandas as pd

from src.evaluation import (choose_solutions, classification_scores, feature_effects,
                            prediction_table, summarize_validation)
from src.experiments import candidate_specs


class ResultTests(unittest.TestCase):
    def test_metrics_and_confusion_counts(self):
        scores = classification_scores([0, 0, 1, 1, 1], [0, 1, 0, 1, 1])
        self.assertEqual([scores[k] for k in ['tn', 'fp', 'fn', 'tp']], [1, 1, 1, 2])
        self.assertAlmostEqual(scores['f1'], 2 / 3)
        self.assertAlmostEqual(scores['balanced_accuracy'], (1 / 2 + 2 / 3) / 2)
        self.assertEqual(classification_scores([0, 1], [0, 0])['precision'], 0)

    def test_search_is_complete_and_sensor_counts_are_not_feature_counts(self):
        specs = candidate_specs()
        self.assertEqual(len(specs), 495)
        self.assertEqual(len({s['candidate'] for s in specs}), 495)
        for spec in specs:
            self.assertNotIn('selection', json.loads(spec['parameters']))
            if spec['variant'] == 'Light__calendar':
                self.assertEqual(spec['n_sensors'], 1)

    def test_minimum_sensor_rule_is_applied_before_quality_tie_break(self):
        rows = []
        for model in ['dummy', 'logistic_regression', 'decision_tree', 'random_forest']:
            rows.append(dict(candidate=model, model=model, variant='full', parameters='{}',
                             n_sensors=4, mean_f1=0 if model == 'dummy' else 0.95,
                             std_f1=0.01, calendar=False, humidity_ratio=False))
        for sensors, score in [(1, 0.92), (2, 0.94), (3, 0.97)]:
            rows.append(dict(candidate=str(sensors), model='decision_tree', variant=str(sensors),
                             parameters='{}', n_sensors=sensors, mean_f1=score, std_f1=0.01,
                             calendar=False, humidity_ratio=False))
        selected = choose_solutions(pd.DataFrame(rows), max_f1_drop=0.02)
        minimal = selected.loc[selected.solution.eq('minimal')].iloc[0]
        self.assertEqual(minimal.n_sensors, 2)
        self.assertAlmostEqual(minimal.required_f1, 0.93)
        self.assertEqual(len(selected), 5)

    def test_summary_is_mean_of_period_scores_not_score_on_joined_data(self):
        rows = [dict(candidate='a', model='decision_tree', variant='Light', parameters='{}',
                     n_sensors=1, calendar=False, humidity_ratio=False, f1=score,
                     precision=score, recall=score, balanced_accuracy=score) for score in [0.6, 1.0]]
        summary = summarize_validation(pd.DataFrame(rows)).iloc[0]
        self.assertAlmostEqual(summary.mean_f1, 0.8)
        self.assertAlmostEqual(summary.std_f1, np.std([0.6, 1.0], ddof=1))

    def test_feature_comparison_keeps_parameters_fixed(self):
        rows = [dict(model='decision_tree', variant=variant, parameters=params, mean_f1=score)
                for variant, params, score in [('Light','{}',0.8), ('Light__calendar','{}',0.9),
                                              ('Light__calendar','{"model__max_depth": 3}',0.95)]]
        effects = feature_effects(pd.DataFrame(rows))
        self.assertEqual(len(effects), 1)
        self.assertAlmostEqual(effects.iloc[0].zmiana_f1, 0.1)

    def test_error_rows_preserve_source_ids_and_change_at_second_row(self):
        frame = pd.DataFrame({'date': pd.date_range('2026-01-01', periods=3, freq='min'),
                              'Occupancy': [0, 1, 1]}, index=[10, 11, 12])
        result = prediction_table(frame, [1, 0, 1], 'example', 'test_1')
        self.assertEqual(result.row_id.tolist(), [10, 11, 12])
        self.assertEqual(result.error.tolist(), ['FP', 'FN', 'poprawna'])
        self.assertTrue(result.near_transition.all())


if __name__ == '__main__':
    unittest.main()

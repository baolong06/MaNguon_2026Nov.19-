"""Ten negative controls ensure the acceptance checker catches distinct errors."""
from copy import deepcopy
import json
from pathlib import Path
import unittest

from check_acceptance import differences

EXPECTED = json.loads((Path(__file__).resolve().parent / 'expected/observations.json').read_text(encoding='utf-8'))


class AcceptanceCheckerTests(unittest.TestCase):
    def verify_bad(self, mutate):
        candidate = deepcopy(EXPECTED)
        mutate(candidate)
        self.assertTrue(differences(EXPECTED, candidate))

    def test_control_exact_match(self):
        self.assertEqual(differences(EXPECTED, deepcopy(EXPECTED)), [])

    def test_timestamp_seconds(self):
        self.verify_bad(lambda d: d['reader']['data'][0].update(ts=d['reader']['data'][0]['ts'] // 1000))

    def test_reader_drops_promo_code(self):
        self.verify_bad(lambda d: d['reader']['data'].__setitem__(34, dict(d['reader']['data'][34], cat_raw='2')))

    def test_filter_stops_before_stability_pass(self):
        self.verify_bad(lambda d: d['cases']['T1_2']['stages'].pop())

    def test_intermediate_wrong_count(self):
        self.verify_bad(lambda d: d['cases']['T1_2']['stages'][0]['counts'].update(n_events=61))

    def test_manifest_wrong_fold(self):
        self.verify_bad(lambda d: d['cases']['T1_2']['manifest'][0].update(fold='test'))

    def test_natural_item_lost_by_converter(self):
        self.verify_bad(lambda d: d['cases']['T1_2']['cold'].update(natural=[]))

    def test_cascade_misclassified(self):
        self.verify_bad(lambda d: d['cases']['T2_2']['cold'].update(cascade=[]))

    def test_lost_item_missing(self):
        self.verify_bad(lambda d: d['cases']['T1_2']['cold'].update(lost=[]))

    def test_target_leaked_into_prefix(self):
        self.verify_bad(lambda d: d['cases']['T1_2']['instances']['test'][0]['prefix'].append(d['cases']['T1_2']['instances']['test'][0]['target']))

    def test_duplicate_test_instance(self):
        self.verify_bad(lambda d: d['cases']['T1_2']['instances']['test'].append(deepcopy(d['cases']['T1_2']['instances']['test'][0])))


if __name__ == '__main__':
    unittest.main()

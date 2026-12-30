import itertools
import json
import unittest
from check_features import SHARED, SOURCE, parse, report


class FeatureChecks(unittest.TestCase):
    def test_matrix(self):
        doc = parse(SOURCE.read_bytes())
        for pair in itertools.product((True, False), repeat=2):
            for key, value in zip(SHARED, pair):
                doc["features"][key]["enabled"] = value
            self.assertEqual(parse(json.dumps(doc)), doc)

    def test_invalid(self):
        for change in ({"enabled": "true"}, {"enabled": 1}, {"minVersion": "1"},
                       {"allowedPlatforms": ["ios"]}, {"allowedAppTypes": []}):
            doc = parse(SOURCE.read_bytes())
            doc["features"][SHARED[0]].update(change)
            with self.assertRaises(ValueError):
                parse(json.dumps(doc))
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            parse('{"features": {}, "features": {}}')
        with self.assertRaises(ValueError):
            parse('{"features": {}}')

    def test_unrelated_invalid_flag(self):
        doc = parse(SOURCE.read_bytes())
        doc["features"]["other"] = {"enabled": True, "minBuildNumber": 42}
        with self.assertRaises(ValueError):
            parse(json.dumps(doc))

    def test_drift(self):
        expected = parse(SOURCE.read_bytes())
        live = parse(SOURCE.read_bytes())
        flag = live["features"][SHARED[1]]
        flag["enabled"] = not flag["enabled"]
        with self.assertRaisesRegex(ValueError, "differ"):
            report(expected, live)

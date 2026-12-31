"""Offline tests of the API module without loading Home Assistant."""
import json
import sys
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "custom_components"))
# Import only the API and const modules, bypassing the HA config entry.
import types
package = types.ModuleType("meter_under_test")
package.__path__ = [str(Path(sys.path[0]) / "mojelektro")]
sys.modules[package.__name__] = package
from meter_under_test import moj_elektro_api as api


class TestMeter(unittest.TestCase):
    def setUp(self):
        self.meter = api.MojElektroApi("", "dummy", 4, None)

    def test_quarter_hours(self):
        schedules = {
            "2026-12-31": "333333211111112211112233",
            "2026-12-26": "444444322222223322223344",
            "2026-06-01": "444444322222223322223344",
            "2026-06-07": "555555433333334433334455",
            "2027-01-04": "333333111111222221112233",
            "2027-01-01": "444444333333444443333344",
            "2027-06-01": "555555333333444443333355",
            "2027-06-05": "555555444444555554444455",
            "2027-03-29": "555555444444555554444455",  # Easter Monday
        }
        for day, expected in schedules.items():
            midnight = datetime.fromisoformat(day).replace(tzinfo=api.SLOVENIA)
            for quarter in range(96):
                end = midnight + timedelta(minutes=15 * (quarter + 1))
                with self.subTest(end=end):
                    self.assertEqual(self.meter.calculate_tariff(end.isoformat()),
                                     int(expected[quarter // 4]))

    def test_utc_and_boundaries(self):
        for end, block in [
            ("2027-01-04T05:00:00Z", 3),
            ("2027-01-04T05:15:00Z", 1),
            ("2027-01-04T11:00:00Z", 1),
            ("2027-01-04T11:15:00Z", 2),
            ("2027-06-01T04:15:00Z", 3),
        ]:
            self.assertEqual(self.meter.calculate_tariff(end), block)

    def test_agreed_power(self):
        periods = [
            dict(datumOd=f"{year}-01-01T00:00:00Z", datumDo=f"{year}-12-31T00:00:00Z",
                 veljavnost=valid, casovniBlok1=value)
            for year, valid, value in [(2026, False, 9), (2026, True, 4), (2027, True, 5)]
        ]
        for instant, expected in [("2026-12-31T23:59", 4), ("2027-01-01T00:00", 5),
                                  ("2028-01-01T00:00", None)]:
            with patch.object(api, "datetime", wraps=datetime) as clock:
                clock.now.return_value = datetime.fromisoformat(instant)
                result = self.meter._extract_casovni_bloki(periods)
                self.assertEqual(result.get("casovni_blok_1"), expected)

    def test_daily_totals(self):
        readings = [{"timestamp": (datetime(2027, 1, 4) + timedelta(minutes=15*i)).isoformat(),
                     "value": "0.25"} for i in range(1, 97)]
        data = [{"readingType": json.loads(api.READING_TYPE_ARRAY)[0]["readingType"],
                 "intervalReadings": readings}]
        result = self.meter.consumption_by_block(data, json.loads(api.SETUP_TAG_BLOCKS_ARRAY))
        self.assertEqual(list(result.values()), [9, 7, 8, 0, 0])

    def test_incomplete_response(self):
        self.meter.validateData({"15": [], "meter": []})
        self.assertFalse(self.meter.cacheOK)
        self.assertEqual(self.meter.sensors_output([], []), {})
        self.assertEqual(self.meter.consumption_by_block([], []), {})
        self.assertEqual(self.meter.sensors_output([{"readingType": "extra"}], []), {})

    def test_cache_on_clock_changes(self):
        codes = {entry["oznaka"]: entry["readingType"]
                 for entry in json.loads(api.READING_TYPE_ARRAY)}
        for day, count in [("2027-03-28", 92), ("2027-10-31", 100), ("2027-01-01", 96)]:
            start = datetime.fromisoformat(day).replace(tzinfo=api.SLOVENIA)
            intervals = [
                {"timestamp": datetime.fromtimestamp(start.timestamp() + i * 900,
                                                      api.SLOVENIA).isoformat(),
                 "value": "0.25"} for i in range(1, count + 1)
            ]
            data = {
                "15": [{"readingType": codes["A+"], "intervalReadings": intervals}],
                "meter": [{"readingType": codes["A+_T0"],
                           "intervalReadings": [{"value": 10}, {"value": 10 + count / 4}]}],
            }
            with patch.object(api, "datetime", wraps=datetime) as clock:
                clock.min = datetime.min
                clock.now.return_value = start + timedelta(days=1)
                self.meter.validateData(data)
                self.assertTrue(self.meter.cacheOK)
                intervals.pop()
                self.meter.validateData(data)
                self.assertFalse(self.meter.cacheOK)
            output = self.meter.sensors_output(data["meter"], json.loads(api.SETUP_TAG_ARRAY))
            self.assertEqual(float(output["daily_input"]), count / 4)
            self.assertEqual(float(output["monthly_input"]), count / 4)

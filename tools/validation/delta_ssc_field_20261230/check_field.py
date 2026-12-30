"""Fast, offline regression checks for the field audits."""
from datetime import datetime, timedelta
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

import field
import quality
import score


class ObservationTests(unittest.TestCase):
    def test_record_time_uses_printed_zone(self):
        row = dict(Activity_StartDate="2024-07-01", Activity_StartTime="09:00:00")
        self.assertEqual(field.record_time(dict(row, Activity_StartTimeZone="PST")).hour, 17)
        self.assertEqual(field.record_time(dict(row, Activity_StartTimeZone="PDT")).hour, 16)
        with self.assertRaises(KeyError):
            field.record_time(dict(row, Activity_StartTimeZone=""))

    def test_exclude_intermediate_and_impossible_depths(self):
        self.assertEqual(field.level(field.BEN, 62), "lower")
        self.assertEqual(field.level(field.MAL, 5), "upper")
        self.assertIsNone(field.level(field.BEN, 25))
        self.assertIsNone(field.level(field.MAL, 11))
        self.assertIsNone(field.level("11313315", -1))

    def test_reject_surrogates_and_qualifiers(self):
        sample = dict(Org_Identifier="USGS", USGSpcode="80154",
                      Result_Characteristic="Suspended Sediment Concentration (SSC)", Result_MeasureUnit="mg/L",
                      Result_SampleFraction="Unfiltered", Result_MeasureType="Actual", Activity_Media="Water",
                      Activity_TypeCode="Sample-Routine", Result_MeasureStatusIdentifier="Accepted",
                      SampleCollectionMethod_Name="Point sample", SampleCollectionMethod_EquipmentName="Van Dorn sampler",
                      LabInfo_Name="Laboratory", ResultAnalyticalMethod_Identifier="SED10", Activity_Comment="",
                      Result_MeasureQualifierCode="", Result_ResultDetectionCondition="", DataQuality_ResultComment="",
                      Result_Measure="4", DetectionLimit_MeasureB="1", Activity_DepthHeightMeasureUnit="ft",
                      Activity_DepthHeightMeasure="6")
        self.assertIsNone(field.rejection(sample))
        for item in (dict(USGSpcode="80300"), dict(Result_MeasureType="Estimated"), dict(LabInfo_Name=""),
                     dict(Result_MeasureQualifierCode="<"), dict(Result_MeasureStatusIdentifier="Provisional"),
                     dict(Activity_Comment="Broken filter"), dict(Result_Measure="0.2")):
            self.assertIsNotNone(field.rejection({**sample, **item}))

    def test_only_exact_unique_optical_match(self):
        t = datetime.fromisoformat("2025-04-16T19:00:00+00:00")
        row = dict(stationId="OH4", SENSOR_NUM=221, durCode="E", units="FNU", date="2025-4-16 11:00",
                   value=7, dataFlag=" ")
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "read-OH4-2025-04-16.json"

            def lookup(*records):
                source.write_text(json.dumps(records), encoding="utf-8")
                return field.optical_cdec(Path(temp), "OH4", t)[0]

            self.assertEqual(lookup(row), 7)
            self.assertEqual(lookup(row, row), "")
            self.assertEqual(lookup(dict(row, date="2025-4-16 11:15")), "")
            self.assertEqual(lookup(dict(row, dataFlag="X")), "")
            with self.assertRaises(ValueError):
                lookup(dict(row, units="NTU"))

    def test_depth_pairs_require_both_levels_within_half_hour(self):
        t = datetime(2018, 2, 2, 11)
        u = dict(day="2018-02-02", lower=False, time=t)
        d = dict(u, lower=True, time=t + timedelta(minutes=15))
        self.assertEqual(list(score.pairs([d, u])), [(u, d)])
        self.assertFalse(list(score.pairs([u, u])))
        self.assertFalse(list(score.pairs([u, d, d])))
        self.assertFalse(list(score.pairs([u, dict(d, time=t + timedelta(minutes=45))])))


class ScoringTests(unittest.TestCase):
    def test_duplicate_day_rejected(self):
        rows = [dict(day="2019-01-01", cdec=2.5, lower=False)] * 2
        with self.assertRaises(ValueError):
            score.california(rows, "OH4", (1., 0.))

    def test_known_log_depth_model(self):
        train = [dict(lower=v, ssc=t ** 1.5 * (1 + v), usgs_fnu=t) for t in (2, 3, 7) for v in (False, True)]
        p = score.fit(train, "usgs_fnu", True)
        self.assertAlmostEqual(p["lower"], np.log10(2))
        self.assertAlmostEqual(p["smear"], 1.)
        np.testing.assert_allclose(score.predict(train, "usgs_fnu", p), score.column(train, "ssc"))

    def test_maturity_delay_and_lookback(self):
        early = dict(day="2023-03-01", analyzed="2023-12-01")
        self.assertEqual(quality.eligible_before([early], "2023-12-01"), [])
        self.assertEqual(quality.eligible_before([early], "2023-12-02"), [early])
        self.assertEqual(quality.eligible_before([early], "2024-01-01", True), [])
        self.assertEqual(quality.eligible_before([early], "2024-04-01", True), [early])
        self.assertEqual(quality.eligible_before([early], "2027-04-01", True), [])

    def test_freeze_uses_first_test_date(self):
        train = [dict(day=f"2022-01-{n:02}", analyzed="2023-02-01", ssc=6., cdec=3.) for n in range(1, 11)]
        test = [dict(day="2023-01-01", ssc=6., cdec=3.), dict(day="2023-05-01", ssc=6., cdec=3.)]
        self.assertEqual(quality.delayed(train, test, (1., 0.), False), {"days": 0})

    def test_published_support_and_reference(self):
        actual = score.run()
        self.assertEqual(actual["usgs"]["training_days"], 32)
        self.assertEqual(actual["paired_lab"][field.BEN]["days"], 47)
        self.assertEqual(sum(x["test"]["days"] for x in actual["cdec"].values()), 93)
        self.assertAlmostEqual(actual["cdec"]["HOL"]["test"]["regional"]["rmse"], 8.05320084)
        self.assertGreater(actual["cdec"]["TRN"]["test"]["scaled"]["rmse"],
                           actual["cdec"]["TRN"]["test"]["regional"]["rmse"])


if __name__ == "__main__":
    unittest.main()

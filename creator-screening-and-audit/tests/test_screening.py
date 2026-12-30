"""Run from the repository root with unittest discover."""
import csv
import itertools
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from evaluate_creators import backtest, capped_mean, evaluate_row, reach_stats

CSV = ROOT / "examples/creator_shortlist.csv"
with CSV.open(encoding="utf8") as f:
    SAMPLE = list(csv.DictReader(f))


def row(values, **fields):
    return {**SAMPLE[0], "recent_views_pipe": "|".join(map(str, values)),
            "boosted_flags_pipe": "|".join("0" for _ in values), **fields}


def replay(rows, order="oldest-first"):
    return backtest(rows, order, minimum=5, skew_threshold=2.5, floor=12000)


class ScreeningTests(unittest.TestCase):
    def test_one_view_no_cliff(self):
        for v in (84999, 85000, 85001, 420000):
            result = evaluate_row(row([10000]*4 + [v]))
            self.assertEqual(result["organic_baseline_views"], 10000)
            self.assertEqual(result["max_organic_views"], v)
            self.assertEqual(result["decision"], "LICENSE_SINGLE_CLIP_ONLY")

    def test_bounds_match_brute_force(self):
        for n in range(2, 9):
            for a in itertools.combinations_with_replacement([0, 1, 12000, 50000], n):
                estimates = [capped_mean(a[:i] + a[i+1:]) for i in range(n)]
                self.assertEqual(reach_stats(a)[1], (min(estimates), max(estimates)))

    def test_paid_posts_cannot_move_baseline(self):
        v = evaluate_row(row([999999]+[19000]*5, boosted_flags_pipe="1|0|0|0|0|0"))
        self.assertEqual(v["max_organic_views"], 19000)
        self.assertEqual(v["leave_one_out_views"], [19000, 19000])

    def test_cpm_sensitivity_only_blocks_strict_cap(self):
        x = row([18000,19000,20000,21000,22000], quote_usd="800")
        self.assertEqual(evaluate_row(x)["decision"], "PRIORITY_SIGN_NEGOTIABLE")
        review = evaluate_row(dict(x, audience_fit="0.51"))
        self.assertEqual(review["decision"], "REVIEW_UNSTABLE")
        self.assertIn("CPM_CAP_SENSITIVE", review["risk_flags"])

    def test_fee_sensitivity(self):
        v = evaluate_row(row([9000,10000,13000,14000,15000]), max_organic_cpm=38)
        self.assertEqual(v["sensitivity_fee_range_usd"], [427.5, 484.5])
        self.assertIsNone(evaluate_row(row([80000]))["sensitivity_fee_range_usd"])

    def test_real_floor_crossing(self):
        v = evaluate_row(row([9000,10000,13000,14000,15000]))
        self.assertEqual(v["decision"], "REVIEW_UNSTABLE")
        self.assertEqual(v["leave_one_out_views"], [11250, 12750])

    def test_invalid_data(self):
        for field, value in [("boosted_flags_pipe", "0|0|0|0|2"),
                             ("historical_organic_hit_views", "inf"),
                             ("quote_usd", "NaN"), ("recent_views_pipe", "5||2|4|1")]:
            with self.assertRaises(ValueError):
                evaluate_row(row([1]*5, **{field: value}))

    def test_small_samples(self):
        self.assertEqual(evaluate_row(row([90000]))["decision"], "REQUEST_MORE_ORGANIC_POSTS")
        self.assertIsNone(evaluate_row(row([90000]))["leave_one_out_views"])
        self.assertEqual(evaluate_row(row([20000]*5), min_organic_posts=6)["decision"],
                         "REQUEST_MORE_ORGANIC_POSTS")

    def test_holdouts_never_used_in_training(self):
        r = replay([row([10000]*4+[85000,990000,13000], boosted_flags_pipe="0|0|0|0|0|1|0")])
        self.assertEqual(r["holdouts"], 1)
        self.assertEqual(r["forecasts"][0]["actual"], 13000)
        self.assertEqual(r["forecasts"][0]["legacy"], 25000)
        self.assertEqual(r["metrics"]["capped"]["mae"], 3000)
        self.assertEqual(r["metrics"]["capped"]["false_below_floor"], 1)
        self.assertEqual(r["metrics"]["legacy"]["mae"], 12000)

    def test_time_order(self):
        x = [4,5,6,8,9,100,150]
        a = replay([row(x)])
        b = replay([row(x[::-1])], "newest-first")
        self.assertEqual(a["forecasts"], b["forecasts"])
        self.assertEqual(a["holdouts"], 2)

    def test_no_holdouts(self):
        with self.assertRaises(ValueError):
            replay([row([20000]*5)])
        self.assertEqual(replay([row([1]), row([2]*6)])["skipped"], ["CREATOR-01"])

    def test_json_cli(self):
        for args, key, n in [([], "creators", 8), (["--backtest","oldest-first"], "forecasts", 35)]:
            data = subprocess.check_output([sys.executable, ROOT / "scripts/evaluate_creators.py",
                                            CSV, "--format", "json", *args])
            self.assertEqual(len(json.loads(data)[key]), n)


if __name__ == "__main__":
    unittest.main()

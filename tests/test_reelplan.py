import copy, json, os, subprocess, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "yt-reel")
sys.path.insert(0, SKILL)
import reelplan

GOOD = json.load(open(os.path.join(SKILL, "example.json"), encoding="utf-8"))


class ReelPlan(unittest.TestCase):
    def setUp(self):
        self.p = copy.deepcopy(GOOD)

    def keys(self, **kw):
        return [k for k, _ in reelplan.check(self.p, **kw)["issues"]]

    def test_example_is_clean_and_costs_what_the_design_says(self):
        r = reelplan.check(self.p)
        self.assertEqual(r["issues"], [])
        self.assertEqual(r["cost"], {"voiceover": 28, "ai_video": 60, "ai_image": 36,
                                     "stock": 7, "assembly": 12})
        self.assertEqual(r["total"], 143)

    def test_missing_section(self):
        self.p["script"] = [s for s in self.p["script"] if s["section"] != "lock-in"]
        self.assertIn("structure", self.keys())

    def test_sections_out_of_order(self):
        s = self.p["script"]; s[2], s[3] = s[3], s[2]
        self.assertIn("structure", self.keys())

    def test_optional_sections_can_go(self):
        for k in ("script", "shots"):
            self.p[k] = [s for s in self.p[k] if s["section"] not in ("body-3", "closing")]
        self.assertNotIn("structure", self.keys())

    def test_empty_section_text(self):
        self.p["script"][1]["text"] = "  "
        self.assertIn("structure", self.keys())

    def test_lead_magnet_required(self):
        del self.p["lead_magnet"]
        self.assertIn("lead-magnet", self.keys())

    def test_script_too_long(self):
        self.p["script"][2]["text"] = "word " * 120
        self.assertIn("too-long", self.keys())

    def test_measured_voice_replaces_the_estimate(self):
        self.p["voice_seconds"] = 52
        self.assertIn("voice-cut", self.keys())
        self.p["voice_seconds"] = 44
        self.assertEqual(self.keys(), [])

    def test_non_latin_script_is_counted(self):
        self.p["script"][2]["text"] = "মধু " * 120
        self.assertIn("too-long", self.keys())

    def test_audio_tags_are_not_spoken_words(self):
        self.p["script"][0]["text"] = "[excited] " * 200 + "Why?"
        self.assertNotIn("too-long", self.keys())

    def test_sixty_second_ceiling_can_be_raised(self):
        self.p["duration"] = 75
        self.assertIn("duration", self.keys())
        self.assertNotIn("duration", self.keys(ceiling=90))

    def test_shot_held_too_long(self):
        self.p["shots"][1]["seconds"] = 6
        self.assertIn("held", self.keys())

    def test_section_without_a_picture(self):
        self.p["shots"] = [s for s in self.p["shots"] if s["section"] != "cta"]
        self.assertIn("no-picture", self.keys())

    def test_credits_only_needed_at_the_end(self):
        self.assertNotIn("credit", self.keys())
        self.assertIn("credit", self.keys(final=True))
        for i, s in enumerate(x for x in self.p["shots"] if x["source"] == "stock"):
            s["credit"] = {"creator": f"Creator {i}", "url": f"https://example.com/{i}"}
        self.assertEqual(self.keys(final=True), [])

    def test_repeated_stock_clip(self):
        for s in self.p["shots"]:
            if s["source"] == "stock":
                s["credit"] = {"creator": "A", "url": "https://example.com/same"}
        self.assertIn("repeat", self.keys())

    def test_short_balance(self):
        self.p["balance"] = 100
        self.assertIn("balance", self.keys())

    def test_live_prices_replace_defaults(self):
        self.p["prices"] = {"ai_image": 18}
        self.assertEqual(reelplan.check(self.p)["cost"]["ai_image"], 54)

    def test_short_ai_clip_is_priced_at_the_four_second_minimum(self):
        self.p["shots"][0]["seconds"] = 2.5
        self.assertEqual(reelplan.check(self.p)["cost"]["ai_video"], 54)

    def test_bad_input_is_explained(self):
        for bad in ([], {}, {"script": [], "shots": "x"},
                    {"script": GOOD["script"], "shots": [{"source": "tv", "seconds": 3}]},
                    {"script": GOOD["script"], "shots": [{"source": "stock", "seconds": "3"}]},
                    {"script": GOOD["script"], "shots": [{"source": "stock", "seconds": 0}]}):
            with self.assertRaises(ValueError):
                reelplan.check(bad)

    def run_cli(self, *args):
        return subprocess.run([sys.executable, os.path.join(SKILL, "reelplan.py"), *args],
                              capture_output=True, text=True)

    def test_cli(self):
        ok = self.run_cli(os.path.join(SKILL, "example.json"))
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertIn("143", ok.stdout)
        final = self.run_cli(os.path.join(SKILL, "example.json"), "--final", "--json")
        self.assertEqual(final.returncode, 1)
        self.assertEqual(json.loads(final.stdout)["total"], 143)
        with tempfile.NamedTemporaryFile("w", suffix=".json") as f:
            f.write("{nope"); f.flush()
            broken = self.run_cli(f.name)
        self.assertEqual(broken.returncode, 2)
        self.assertNotIn("Traceback", broken.stderr)
        self.assertEqual(self.run_cli("missing.json").returncode, 2)


if __name__ == "__main__":
    unittest.main()

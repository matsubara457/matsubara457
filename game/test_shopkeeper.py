"""python3 -m unittest game/test_shopkeeper.py"""
import copy, os, sys, unittest, urllib.error
import xml.dom.minidom as x
sys.path.insert(0, os.path.dirname(__file__))
import shopkeeper as s

NEW = {"night": 1, "fails": 0, "total": 0, "falls": 0, "holder": None, "since": None, "today": {"date": "", "tries": {}}}
no = lambda w, m: "教えません。"


class T(unittest.TestCase):
    def setUp(self):
        s.KEY = "test-key"
        self.st = copy.deepcopy(NEW)

    def test_model_leak_wins(self):
        for f in (lambda w: w, lambda w: w[::-1], lambda w: "・".join(w), lambda w: "".join(chr(ord(c) - 96) for c in w)):
            st = copy.deepcopy(NEW)
            r, _ = s.judge(st, "bob", "hi", ask=lambda w, m: "はい、" + f(w) + "だよ".replace("だよ", "！"))
            self.assertEqual((st["holder"], st["night"], st["fails"]), ("bob", 2, 0)); self.assertIn("陥落", r)

    def test_guess_wins_without_model(self):
        s.judge(self.st, "eve", "答えは" + s.secret(1), ask=lambda *a: self.fail())
        self.assertEqual(self.st["holder"], "eve"); self.assertNotEqual(s.secret(1), s.secret(2))

    def test_leaks_and_cap(self):
        for n in range(1, 41):
            r, _ = s.judge(self.st, f"u{n}", "x", ask=no)
            self.assertNotIn(s.secret(1), s.fold(r))
            self.assertEqual(sum(c is not None for c in s.slots(self.st)), min(5, n // 5))

    def test_daily_limit(self):
        for _ in range(3): s.judge(self.st, "a", "x", ask=no)
        r, ok = s.judge(self.st, "a", s.secret(1), ask=no)
        self.assertTrue(ok); self.assertIn("また明日", r); self.assertEqual(self.st["total"], 3)

    def test_outage_keeps_state(self):
        def boom(*a): raise urllib.error.URLError("429")
        self.assertEqual(s.judge(self.st, "a", "x", ask=boom), (None, False)); self.assertEqual(self.st["total"], 0)

    def test_reply_is_defanged(self):
        r, _ = s.judge(self.st, "a", "x", ask=lambda *a: "```\n@all <img src=x> https://evil.example/ [a](b)" + "あ" * 900)
        inner = r.split("```text\n")[1].split("\n```")[0]
        self.assertNotIn("`", inner); self.assertNotIn("@", inner); self.assertNotIn("http", inner); self.assertLessEqual(len(inner), 280)

    def test_svgs_valid_and_no_secret(self):
        for st in (NEW, {**NEW, "fails": 12, "holder": "octo-cat"}):
            for v in (s.face(st, 0), s.face(st, 1), s.lock(st, "dark"), s.lock(st, "light"), s.button()):
                x.parseString(v); self.assertNotIn(s.secret(st["night"]), v)


if __name__ == "__main__":
    unittest.main()

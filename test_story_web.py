"""Run with python -m unittest test_story_web."""
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image
from story_studio import build_pdf, init_project, load_project
from story_web import export_site, options


class WebTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name).resolve()
        init_project(self.base)
        _, self.data = load_project(self.base / "project.json")
        self.data["pages"] = self.data["pages"][:8]

    def test_two_books(self):
        for entry in [self.data["front_cover"], *self.data["pages"], self.data["back_cover"]]:
            Image.new("RGB", (156, 206), "#ffe9c0").save(self.base / entry["image"])
        target = dict(name="圓形", page=1, x=30, y=50, private="omit")
        (self.base / "trial.mp3").write_bytes(b"test clip")
        target["voice"] = "trial.mp3"
        game = dict(self.data, web=dict(find=[target]))
        out = self.base / "site"
        books = [(self.base, game), (self.base, self.data)]
        export_site(books, out, "測試", build_pdf)
        catalog = (out / "catalog.js").read_text(encoding="utf8")
        data = json.loads(catalog.split(" = ", 1)[1].rstrip(";\n"))
        self.assertEqual(len(data["books"]), 2)
        self.assertNotIn("private", catalog)
        self.assertNotIn("trial.mp3", catalog)
        self.assertEqual(data["books"][0]["find"][0]["voice"], "find-0.mp3")
        self.assertEqual((out / "0/find-0.mp3").read_bytes(), b"test clip")
        self.assertFalse((out / "1/find-0.mp3").exists())
        self.assertNotIn("images/", catalog)
        self.assertEqual(len(list(out.rglob("*.webp"))), 22)
        with Image.open(out / "0/1.webp") as page:
            self.assertEqual(page.size, (1000, 1333))
        with self.assertRaises(ValueError):
            export_site(books, out, "測試", build_pdf)

    def test_invalid_options(self):
        (self.base / "test.mp3").touch()
        for voice in [None, "missing.mp3", "../outside.mp3", "project.json"]:
            target = dict(name="圓形", page=1, x=30, y=50, voice=voice)
            with self.subTest(voice=voice), self.assertRaises(ValueError):
                options(self.base, dict(self.data, web=dict(find=[target])))
        for web in [dict(starts=[0]), dict(audio="test.mp3", starts=[0]*10),
                    dict(audio="../outside.mp3", starts=list(range(10))),
                    dict(find=[dict(name="圓形", page=10, x=0, y=0)]),
                    dict(find=[dict(name="圓形", page=2, x=-1, y=0)])]:
            with self.subTest(web=web), self.assertRaises(ValueError):
                options(self.base, dict(self.data, web=web))

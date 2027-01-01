import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"gangan-progress"/"scripts"))
import chapters
from placement import layout


class WorkflowTests(unittest.TestCase):
    def test_timed_steps(self):
        rows = [(0, 2, "大家好。"), (3.12, 5, "第一步，选择素材。"),
                (10.41, 12, "第二步，剪辑。"), (16, 20, "最后，导出视频。")]
        captions = chapters.parse_srt(chapters.write_srt(rows), 20)
        self.assertEqual(rows, captions)
        plan = chapters.suggest(captions, 20)
        self.assertEqual([i["start"] for i in plan], [0, 3.12, 10.41, 16])
        self.assertEqual([i["title"] for i in plan], ["开场", "选择素材", "剪辑", "导出视频"])
        self.assertEqual(len(chapters.suggest(captions, 20, 2)), 2)

    def test_clock_and_silence(self):
        self.assertEqual(chapters.sentences([(0, .1, "讲解。")], 5, .7), [(.7,.8,"讲解。")])
        self.assertEqual(chapters.suggest([], 30), [{"start": 0, "title": "进度"}])

    def test_short_speech(self):
        rows = [(0, 1.1, "确定选题。"), (1.3, 2.6, "录制画面。")]
        self.assertEqual(chapters.suggest(rows, 3)[1]["start"], 1.3)
        self.assertEqual(chapters.suggest(rows[:1], 3)[1]["start"], .55)
        self.assertEqual(len(chapters.suggest(rows, 3, limit=1)), 1)

    def test_bad_times(self):
        for times in [[1], [0, 0], [0, 5, 3], [0, 10], [0, float("nan")]]:
            with self.assertRaises(ValueError):
                chapters.validate([dict(start=t, title="标题") for t in times], 10)

    def test_safety(self):
        face = {"kind":"face","rect":[.4,.04,.6,.28]}
        text = {"kind":"text","rect":[.1,.8,.9,.96]}
        def choose(frames):
            return layout(720, 1280, "A01", "auto", frames)["position"]
        self.assertEqual(choose([[text]]), "top")
        self.assertEqual(choose([[face]]), "bottom")
        self.assertEqual(choose([[face], [text]]), "band")
        self.assertEqual(choose([]), "band")

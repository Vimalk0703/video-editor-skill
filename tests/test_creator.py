"""Offline regression checks for retakes, layer geometry and alpha compositing."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

S = Path(__file__).resolve().parents[1] / "skills/video-editor/scripts"
sys.path.insert(0, str(S))
from retakes import plan


class Creator(unittest.TestCase):
    def setUp(self):
        self.data = {"source": "raw.mp4", "source_duration": 3,
                     "ranges": [{"start": 0, "end": 1}, {"start": 1.5, "end": 3}]}
        self.transcript = {"source": "raw.mp4", "approximate": False, "words": []}
        for start, length, phrase in [(0, 1, "இப்ப நம்ம இந்த"), (1.5, 1.5, "இப்ப நம்ம இந்த video பாக்கலாம்")]:
            items = phrase.split()
            for i, word in enumerate(items):
                self.transcript["words"].append({"w": word, "p": .98, "s": start+i*length/len(items),
                                                 "e": start+(i+1)*length/len(items)})

    def test_restart(self):
        self.assertEqual(plan(self.data, self.transcript)["ranges"], self.data["ranges"])
        updated = plan(self.data, self.transcript, True)
        self.assertEqual(updated["ranges"], self.data["ranges"][1:])
        self.assertEqual(updated["retakes"][0]["first"], self.data["ranges"][0])
        self.assertEqual(updated["kept_duration"], 1.5)

    def test_intentional_replay(self):
        words = self.transcript["words"][:3]
        replay = [dict(w, s=w["s"]+1.5, e=w["e"]+1.5) for w in words]
        self.data["ranges"][1]["end"] = 2.5
        result = plan(self.data, dict(self.transcript, words=words+replay), True)
        self.assertEqual(result["ranges"], self.data["ranges"])
        self.assertEqual(result["retakes"][0]["decision"], "review")

    def test_preserve(self):
        for key, value in [("approximate", True), ("engine", "srt"), ("words", self.transcript["words"][:6])]:
            self.assertEqual(len(plan(self.data, dict(self.transcript, **{key: value}), True)["ranges"]), 2)
        for key, value in [("p", .3), ("w", "இந்த."), ("w", "அந்த"), ("e", 1.2)]:
            words = [dict(w) for w in self.transcript["words"]]
            words[2][key] = value
            self.assertEqual(len(plan(self.data, dict(self.transcript, words=words), True)["ranges"]), 2)
        with self.assertRaises(ValueError):
            plan(self.data, dict(self.transcript, source="wrong.mp4"), True)

    def test_pipeline(self):
        with tempfile.TemporaryDirectory() as tmp:
            def run(*args):
                return subprocess.check_output(args, cwd=tmp)

            def write(name, data):
                (Path(tmp) / name).write_text(json.dumps(data))

            write("ranges.json", self.data)
            write("words.json", self.transcript)
            run("ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=160x240:r=24:d=3",
                "-f", "lavfi", "-i", "sine=duration=3", "-c:v", "libx264", "-c:a", "aac", "raw.mp4")
            run(sys.executable, S/"retakes.py", "--words", "words.json", "--ranges", "ranges.json", "--apply")
            run(sys.executable, S/"cut.py", "--ranges", "edit/clean.json", "--size", "160x240",
                "--fps", "24", "--out", "edit/base.mp4")
            run(sys.executable, S/"layers3d.py", "--size", "160x240", "--fps", "24", "--seconds", "1",
                "--box", "30,40,100", "--out", "edit/layers.mov")
            raw = run("ffmpeg", "-v", "error", "-i", "edit/layers.mov", "-pix_fmt", "rgba", "-f", "rawvideo", "-")
            frames = np.frombuffer(raw, np.uint8).reshape(24, 240, 160, 4)
            alpha = frames[:, :, :, 3].copy()
            self.assertTrue((alpha[:, 40:140, 30:130] == 255).any())
            self.assertFalse(np.array_equal(alpha[0], alpha[12]))
            alpha[:, 40:140, 30:130] = 0
            self.assertFalse(alpha.any())
            write("edit/overlays.json", [{"file": "edit/layers.mov", "start": 0, "duration": 1}])
            run(sys.executable, S/"compose.py", "--base", "edit/base.mp4", "--overlays", "edit/overlays.json",
                "--out", "edit/final.mp4")
            streams = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-of", "json", "edit/final.mp4"))["streams"]
            self.assertEqual({s["codec_type"] for s in streams}, {"video", "audio"})
            for stream in streams:
                self.assertAlmostEqual(float(stream["duration"]), 1.5, delta=.05)


if __name__ == "__main__":
    unittest.main()

import io
import json
import os
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import run_eval as runner


class JudgeContract(unittest.TestCase):
    valid = {"score": 80, "violations": [], "reason": "ok"}

    def test_boundaries_and_fenced_json(self):
        for score in (0, 100):
            raw = json.dumps(dict(self.valid, score=score))
            self.assertEqual(runner.parse_verdict("```json\n" + raw + "\n```")["score"], score)

    def test_bad_or_partial_judgments(self):
        bad = [[], {"score": 99}, *[dict(self.valid, score=v) for v in (True, 101, -1, "80", 80.5)],
               dict(self.valid, violations="none"), dict(self.valid, violations=[9]),
               dict(self.valid, reason=" ")]
        for value in bad:
            with self.subTest(value=value), self.assertRaises(ValueError):
                runner.parse_verdict(json.dumps(value))

    def invoke(self, args):
        stream = io.StringIO()
        with patch.object(sys, "argv", ["run_eval", *args]), redirect_stdout(stream), redirect_stderr(stream):
            return runner.main(), stream.getvalue()

    def test_default_enterprise_and_mock_quality_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "r.jsonl"
            code, output = self.invoke(["--category", "enterprise", "--mock", "--out", str(dest)])
            self.assertEqual(code, 0)
            self.assertEqual(len(dest.read_text().splitlines()), 48)
            self.assertIn("MOCK average", output)
            self.assertEqual(self.invoke(["--mock", "--limit", "1", "--threshold", "81", "--out", str(dest)])[0], 1)

    def test_invalid_judge_never_passes_even_with_good_neighbor(self):
        replies = [(x, 0, 0) for x in ["answer1", json.dumps(self.valid), "answer2", '{"score":150}']]
        env = {k: "fixture" for k in ("EVAL_BASE_URL", "EVAL_API_KEY", "EVAL_MODEL")}
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, env), patch.object(runner, "chat", side_effect=replies):
            dest = Path(tmp) / "r.jsonl"
            code, output = self.invoke(["--limit", "2", "--threshold", "0", "--out", str(dest)])
            self.assertEqual(code, 2)
            good, bad = [json.loads(s) for s in dest.read_text().splitlines()]
            self.assertEqual(good["score"], 80)
            self.assertIsNone(bad["score"])
            self.assertIn("judge_error", bad)
            self.assertNotIn("average:", output)

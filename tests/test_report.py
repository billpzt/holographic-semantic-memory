"""Exercise provenance export through a restricted Windows-style stdout encoding."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from _memory._tools.instances import save_instance


class ReportTests(unittest.TestCase):
    def test_portable_evidence_and_private_snapshot(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            base = Path(__file__).resolve().parents[1]
            shutil.copytree(base / "_memory/_system", root / "_memory/_system")
            source = "observa\u00e7\u00e3o \U0001f438"
            for location in ("pond", "lake", "forest"):
                save_instance("mem_" + location, "pt_event_01", {
                    "subject": "tk_frog", "action": "tk_sitting", "location": "tk_" + location
                }, root, {"source": source})
            args = [sys.executable, "-B", "-m", "_memory", "--root", temp, "abstract",
                    "--token", "tk_frog"]
            env = {**os.environ, "PYTHONIOENCODING": "cp1252"}
            result = subprocess.run(args, cwd=base, capture_output=True, env=env, check=True)
            rule, = json.loads(result.stdout)
            self.assertEqual(rule["support"], 2)
            self.assertEqual(rule["observed"], 3)
            self.assertTrue(all(e["source"] == source for e in rule["evidence"]))
            self.assertEqual(rule["evidence"][0]["status"], "other")
            path = root / "audit.json"
            args += ["--output", str(path)]
            subprocess.run(args, cwd=base, capture_output=True, check=True)
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), [rule])
            self.assertNotEqual(subprocess.run(args, cwd=base, capture_output=True).returncode, 0)

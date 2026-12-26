import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from _memory._engine.fourier import Field, phase
from _memory._tools.instances import save_instance
from _memory._tools.visualize import export_html


class VisualizeExportTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        source = Path(__file__).resolve().parents[1]
        shutil.copytree(source / "_memory/_system", self.root / "_memory/_system")
    def test_exports_full_precision_vectors_and_cues(self):
        save_instance("mem_one", "pt_event_01", {
            "subject": "tk_frog", "action": "tk_sitting", "location": "tk_pond",
        }, self.root)
        output = self.root / "preview.html"
        result = export_html(output, self.root, dimensions=4)
        self.assertEqual(result, output)
        html = output.read_text(encoding="utf-8")
        start = html.index('type="application/json">') + len('type="application/json">')
        end = html.index("</script>", start)
        payload = json.loads(html[start:end])
        self.assertEqual(set(payload), {"dimensions", "demo", "records", "cues", "abstractions", "concepts"})
        self.assertFalse(payload["demo"])
        row, = payload["records"]
        self.assertEqual(row["text"], "The FROG was SITTING in the POND.")
        self.assertEqual(row["vector"], [float(x) for z in phase("event:mem_one", 4) for x in (z.real, z.imag)])
        for label, vector in payload["cues"].items():
            self.assertEqual(vector, [float(x) for z in phase(label, 4) for x in (z.real, z.imag)])
        self.assertLess(html.index("function computeField"), html.index("const data = JSON.parse"))
        with self.assertRaises(FileExistsError):
            export_html(output, self.root, dimensions=4)

    def test_empty_catalog_fails_without_creating_output(self):
        output = self.root / "empty.html"
        with self.assertRaisesRegex(ValueError, "No memory instances"):
            export_html(output, self.root, dimensions=2)
        self.assertFalse(output.exists())

    def test_demo_reconstructs_nine_distinct_records_without_persisting_them(self):
        output = self.root / "demo.html"
        override = self.root / "_memory/_agent/patterns/pt_event_01.md"
        override.parent.mkdir(parents=True)
        override.write_text("private invalid override", encoding="utf-8")
        export_html(output, self.root, dimensions=2, demo=True)
        html = output.read_text(encoding="utf-8")
        start = html.index('type="application/json">') + len('type="application/json">')
        end = html.index("</script>", start)
        payload = json.loads(html[start:end])
        self.assertTrue(payload["demo"])
        rule, = [a for a in payload["abstractions"] if a["context_token"] == "tk_frog"]
        proposal, = [c for c in payload["concepts"] if c["member_role"] == "subject" and c["context_role"] == "action"]
        self.assertEqual(proposal["members"], ["tk_duck", "tk_frog"])
        self.assertEqual((rule["support"], rule["observed"], rule["category"]), (3, 4, "tk_water_body"))
        self.assertEqual({e["id"] for e in rule["evidence"] if e["status"] == "other"}, {"mem_demo_forest"})
        self.assertEqual(len(payload["records"]), 9)
        self.assertEqual(len({row["text"] for row in payload["records"]}), 9)
        self.assertIn("FROG", payload["records"][0]["text"])
        self.assertIn("Because", payload["records"][1]["text"])
        self.assertFalse((self.root / "_memory/_agent/instances").exists())


    @unittest.skipUnless(shutil.which("node"), "Node required for browser-engine parity")
    def test_scores_match_python_with_one_memory_disabled(self):
        output = export_html(self.root / "demo.html", self.root, dimensions=64, demo=True)
        html = output.read_text(encoding="utf-8")
        data = json.loads(html.split('type="application/json">', 1)[1].split("</script>", 1)[0])
        js = Path(__file__).resolve().parents[1] / "_memory/_viewer/field.js"
        check = """
        require(process.argv[1]);
        const data = JSON.parse(require('fs').readFileSync(0,'utf8'));
        const simulate = require(process.argv[2]);
        const ids = new Set(data.records.slice(0,-1).map(r => r.id));
        const boosts = [{id:data.records[0].id,day:12}];
        const {weights} = simulate(data, ids, 30, boosts, true);
        const result = computeField(data, ids, 'token:tk_water', 17, weights);
        if (result.wave.slice(34).some(Boolean)) throw Error('Truncated bins must be zero');
        console.log(JSON.stringify(result.scores));
        """
        output = subprocess.run(["node", "-e", check, str(js), str(js.with_name("dynamics.js"))], check=True,
                                input=json.dumps(data), capture_output=True, text=True)
        field = Field(64)
        for i, row in enumerate(data["records"][:-1]):
            half = row["life"]["halfLife"]
            weight = 2 ** (-30 / half)
            if i == 0:
                weight += 0.5 * 2 ** (-18 / half)
            if row["pattern"] == "pt_event_01" and row["slots"]["action"] == "tk_sitting" and row["slots"]["subject"] == "tk_frog":
                weight *= 1.25
            field.add(row["id"], {k: v * weight for k, v in row["features"].items()})
        expected = field.search({"token:tk_water": 1}, bins=17)
        actual = json.loads(output.stdout)
        self.assertEqual([r["id"] for r in actual], [key for key, _ in expected])
        for row, (_, score) in zip(actual, expected):
            self.assertAlmostEqual(row["score"], score, places=12)


if __name__ == "__main__":
    unittest.main()

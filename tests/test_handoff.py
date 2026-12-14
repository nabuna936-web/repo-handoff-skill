import json
from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
from handoff import scan, add_evidence, write_report
from report_view import render


class HandoffTests(unittest.TestCase):
    def test_secrets_are_reported_without_values_and_private_files_omitted(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            key="ghp_"+"a"*36
            (root/"app.py").write_text('TOKEN="'+key+'"\n')
            (root/".env").write_text("private=value")
            (root/"node_modules").mkdir()
            (root/"node_modules"/"vendor.js").write_text(key)
            result=scan(root)
            self.assertEqual(len(result["findings"]),1)
            self.assertNotIn(key,json.dumps(result))
            self.assertEqual([f["path"] for f in result["files"]],["app.py"])
            self.assertEqual(result["omitted"][0]["reason"],"potential private data")

    def test_inventory_never_executes_package_commands_or_passes_tests(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            (root/"README.md").write_text("Run instructions")
            (root/"package.json").write_text('{"scripts":{"test":"destroy-everything"}}')
            result=scan(root,root/"report")
            self.assertEqual(result["commands"]["test"],"npm run test")
            self.assertEqual(next(c for c in result["checklist"] if c["name"]=="运行测试")["status"],"unverified")
            evidence=root/"evidence.json"
            evidence.write_text('[{"name":"sample test","status":"passed","source":"user note"}]')
            add_evidence(result,evidence)
            self.assertIn("user-supplied",result["evidence"][0]["provenance"])
            write_report(result,root/"report")
            self.assertTrue((root/"report"/"SHA256SUMS.txt").exists())
            self.assertEqual(len(scan(root,root/"report")["files"]),3)

    def test_report_escapes_untrusted_values(self):
        html=render("<script>x</script>",[("a","<img>")],["x"],[["</td><script>evil()</script>"]])
        self.assertNotIn("<script>evil()",html)
        self.assertIn("&lt;script&gt;",html)

if __name__=="__main__":
    unittest.main()


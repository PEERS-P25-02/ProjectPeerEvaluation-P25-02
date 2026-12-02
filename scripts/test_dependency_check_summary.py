import json
import os
from pathlib import Path
import subprocess
import tempfile
import textwrap
import unittest


class DependencyCheckSummaryTest(unittest.TestCase):
    def test_findings_and_gate(self):
        workflow = (Path(__file__).resolve().parents[1] / ".github/workflows/ci.yml").read_text()
        step = workflow.split("Summarize Dependency-Check result and enforce security gate", 1)[1]
        script = textwrap.dedent(step.split("<<'PY'\n", 1)[1].split("\n          PY", 1)[0])
        dependency = {
            "packages": [{"id": "pkg:npm/example@1.0.0"}],
            "filePath": "/src/src/backend/package-lock.json?example",
            "vulnerabilities": [
                {"name": "scored", "cvssv3": {"baseScore": 7.4}},
                {"name": "string-score", "cvssv2": {"score": "7.0"}},
                {"name": "GHSA-ghv9-86vm-4v8m", "severity": "critical", "unscored": "true"},
                {"name": "below-threshold", "severity": "HIGH", "cvssv4": {"baseScore": 6.9}},
            ],
        }
        with tempfile.TemporaryDirectory() as directory:
            report, summary = (Path(directory) / name for name in ("report.json", "summary.md"))
            report.write_text(json.dumps({"dependencies": [dependency]}))
            inputs = dict(os.environ, DATABASE_OUTCOME="success", SCAN_OUTCOME="success",
                          SCAN_EXIT_CODE="0", REPORT_OUTCOME="success", UPLOAD_OUTCOME="success",
                          REPORT_JSON=str(report), GITHUB_STEP_SUMMARY=str(summary),
                          JOB_LOG_URL="https://example.com/actions/runs/1/job/2",
                          ARTIFACT_URL="https://example.com/actions/runs/1/artifacts/3")
            for overrides, status, expected in [
                ({}, 0, "PASSED"),
                ({"SCAN_OUTCOME": "failure", "SCAN_EXIT_CODE": "15"}, 1, "scanner exit code 15"),
                ({"SCAN_OUTCOME": "failure", "SCAN_EXIT_CODE": "15", "REPORT_JSON": str(report) + ".missing"},
                 1, "No CVSS 7+ or unscored HIGH/CRITICAL findings"),
                ({"REPORT_OUTCOME": "failure", "UPLOAD_OUTCOME": "failure", "ARTIFACT_URL": ""}, 1,
                 "artifact upload failed"),
                ({"DATABASE_OUTCOME": "failure"}, 1, "database validation failed"),
            ]:
                with self.subTest(overrides=overrides):
                    summary.write_text("")
                    run = subprocess.run(["python3", "-c", script], env=inputs | overrides,
                                         capture_output=True, text=True)
                    self.assertEqual(run.returncode, status, run.stdout + run.stderr)
                    output = summary.read_text()
                    self.assertIn(expected, output)
                    self.assertIn(inputs["JOB_LOG_URL"], output)
                    self.assertNotIn("below-threshold", output)
                    if "REPORT_JSON" in overrides:
                        self.assertIn("could not be read", output)
                        self.assertNotIn("see the findings", output)
                    if not overrides or expected == "scanner exit code 15":
                        self.assertIn("pkg:npm/example@1.0.0 in src/backend/package-lock.json", output)
                        self.assertIn("scored (CVSS 7.4)", output)
                        self.assertIn("string-score (CVSS 7)", output)
                        self.assertIn("GHSA-ghv9-86vm-4v8m (CRITICAL, unscored)", output)
                        self.assertIn(inputs["ARTIFACT_URL"], output)
                    if overrides.get("ARTIFACT_URL") == "":
                        self.assertNotIn("Download Dependency-Check reports", output)


if __name__ == "__main__":
    unittest.main()

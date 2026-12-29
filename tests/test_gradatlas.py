import copy
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "graduate-admissions"
SCRIPT = SKILL / "scripts" / "gradatlas.py"
FIXTURES = ROOT / "evals" / "fixtures"
spec = importlib.util.spec_from_file_location("gradatlas", SCRIPT)
cli = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cli)


class GradAtlasTests(unittest.TestCase):
    def fixture(self, kind):
        return cli.read_json(FIXTURES / f"{kind}.json")

    def test_valid_fixtures(self):
        for kind in cli.KINDS:
            with self.subTest(kind=kind):
                self.assertEqual(cli.validate(kind, self.fixture(kind)), [])

    def test_conflict_and_confirmed_zero(self):
        data = self.fixture("program")
        self.assertIsNone(data["claims"]["application_cutoff"]["value"])
        self.assertEqual(data["claims"]["application_fee"]["value"], 0)
        data["claims"]["application_fee"]["evidence_ids"] = []
        self.assertIn("requires evidence", " ".join(cli.validate("program", data)))

    def test_wrong_evidence_scope(self):
        data = self.fixture("program")
        data["evidence"][0]["scope"]["intake"] = "2028 Fall"
        self.assertIn("scope differs", " ".join(cli.validate("program", data)))

    def test_bad_evidence_ids(self):
        data = self.fixture("program")
        data["claims"]["application_fee"]["evidence_ids"] = ["imaginary"]
        self.assertIn("unknown evidence IDs", " ".join(cli.validate("program", data)))

    def test_audit_keeps_distinct_states_and_rechecks(self):
        data = self.fixture("program")
        earlier = cli.audit(data, "2027-05-31")
        self.assertNotIn("fee-schedule", earlier)
        self.assertEqual(earlier["program-cutoff"]["state"], "conflicting_official")
        self.assertEqual(earlier["funding-round"]["state"], "not_yet_announced")
        self.assertEqual(earlier["prior-fees"]["state"], "historical")
        self.assertTrue(cli.audit(data, "2027-06-01")["fee-schedule"]["recheck_due"])

    def test_missing_expense_keeps_net_unknown(self):
        result = cli.cost(self.fixture("cost"))
        self.assertEqual(result["known_expenses"], "31350.00")
        self.assertIsNone(result["gross_cost"])
        self.assertIsNone(result["net_cost"])
        self.assertEqual(result["missing"]["expense"], ["housing"])
        self.assertEqual(result["competitive_excluded"], ["contest"])

    def test_confirmed_cost_and_funding(self):
        data = self.fixture("cost")
        data["items"][2]["amount"] = 500
        result = cli.cost(data)
        self.assertEqual(result["gross_cost"], "43350.00")
        self.assertEqual(result["net_cost"], "33350.00")

    def test_missing_rate(self):
        data = self.fixture("cost")
        data["rates"] = {}
        self.assertIn("travel", cli.cost(data)["missing"]["expense"])

    def test_sensitivity_and_noncomparable_cases(self):
        result = cli.compare(self.fixture("comparison"))
        self.assertEqual([row["id"] for row in result["weighted"]["ranking"]], ["harbor", "bay"])
        self.assertEqual(result["scenarios"]["cost_priority"]["ranking"][0]["id"], "bay")
        self.assertEqual(result["weighted"]["missing_criteria"], {"partial": ["cost"]})
        self.assertEqual(result["failed_constraints"]["excluded"], {"failed": ["intake"], "unknown": ["budget"]})
        self.assertEqual(result["pending_constraints"], {"pending": ["budget"]})
        self.assertEqual(result["lexicographic"], ["harbor", "bay"])
        self.assertEqual(result["pareto_among_complete"], ["bay", "harbor"])

    def test_pareto_ties_and_dominance(self):
        data = self.fixture("comparison")
        tied = copy.deepcopy(data["candidates"][0])
        tied["id"] = "harbor-copy"
        data["candidates"].append(tied)
        data["candidates"][1]["scores"]["cost"] = 59
        self.assertEqual(cli.compare(data)["pareto_among_complete"], ["harbor", "harbor-copy"])

    def test_payment_does_not_prove_submission(self):
        data = self.fixture("tracker")
        app = data["applications"][0]
        app["status"] = "submitted"
        self.assertIn("submission evidence", " ".join(cli.validate("tracker", data)))
        app["submission"] = {"kind": "self_reported", "detail": "Applicant says they clicked submit.", "date": "2027-10-06"}
        self.assertEqual(cli.validate("tracker", data), [])

    def test_invalid_deadline_dependency_and_offset(self):
        data = self.fixture("tracker")
        rows = data["applications"][0]["deadlines"]
        rows[0]["depends_on"] = ["form"]
        rows[1]["utc_offset"] = "-00:00"
        errors = " ".join(cli.validate("tracker", data))
        self.assertIn("cyclic", errors)
        self.assertIn("offset", errors)

    def test_unknown_date_conflicts_with_fixed_timing(self):
        data = self.fixture("tracker")
        data["applications"][0]["deadlines"][0]["timing"] = "unannounced"
        self.assertIn("fixed timing", " ".join(cli.validate("tracker", data)))

    def test_schedule_export(self):
        data = self.fixture("tracker")
        rows = data["applications"][0]["deadlines"]
        rows[1]["title"] = "Form, upload;\n" + chr(233) * 65
        result, skipped = cli.calendar(data, "20270101T000000Z")
        self.assertIn("DTSTART:20271011T000000Z\r\n", result)
        self.assertIn("SUMMARY:Form\\, upload\\;\\n", result)
        self.assertEqual(skipped, ["app-01/reference", "app-01/funding"])
        self.assertTrue(all(len(line.encode("utf-8")) <= 75 for line in result.split("\r\n")))

    def test_cli_installed_without_repository(self):
        with tempfile.TemporaryDirectory() as directory:
            dest = Path(directory)
            installed = shutil.copytree(SKILL, dest / SKILL.name)
            script = str(installed / "scripts" / "gradatlas.py")
            program = dest / "program.json"
            shutil.copyfile(FIXTURES / "program.json", program)
            command = subprocess.run([sys.executable, script, "validate", "program", str(program)],
                                     capture_output=True, text=True, cwd=dest, check=True)
            self.assertTrue(json.loads(command.stdout)["valid"])

    def test_cli_never_overwrites_calendar(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "calendar.ics"
            command = [sys.executable, str(SCRIPT), "calendar", str(FIXTURES / "tracker.json"),
                       "--output", str(output)]
            subprocess.run(command, capture_output=True, text=True, check=True)
            original = output.read_bytes()
            repeated = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(repeated.returncode, 2)
            self.assertEqual(output.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()

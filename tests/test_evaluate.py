import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "evaluate.py"
SPEC = importlib.util.spec_from_file_location("jiminy", SCRIPT)
JIMINY = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(JIMINY)


def request(state="pending", identity="task/job/progress-1", seen=(), **details):
    return {
        "version": 1,
        "observed": {
            "id": identity,
            "state": state,
            "evidence": ["native/job/receipt"],
            **details,
        },
        "seen": list(seen),
    }


def gap(**details):
    return {
        "question": "Which field selects the loader?",
        "evidence_needed": "The active loader source.",
        "stop_when": "Cite its active selection check.",
        **details,
    }


class JiminyTests(unittest.TestCase):
    def test_unchanged_wait_is_quiet_and_changed_progress_yields_one_proposal(self):
        first = JIMINY.evaluate(request())
        self.assertEqual(first["action"], "wait")
        replay = request(seen=[first["key"]])
        replay["observed"]["evidence"] = ["native/wait/new-timestamp"]
        self.assertIsNone(JIMINY.evaluate(replay))
        changed = JIMINY.evaluate(
            request(identity="task/job/progress-2", seen=[first["key"]])
        )
        self.assertEqual(changed["action"], "wait")
        self.assertNotEqual(first["key"], changed["key"])

    def test_native_terminal_receipt_is_distinct_from_pending(self):
        pending = JIMINY.evaluate(request())
        for outcome in ("succeeded", "failed", "cancelled"):
            terminal = request("terminal", seen=[pending["key"]], outcome=outcome)
            advice = JIMINY.evaluate(terminal)
            self.assertEqual((advice["action"], advice["outcome"]), ("reconcile", outcome))
            terminal["seen"].append(advice["key"])
            self.assertIsNone(JIMINY.evaluate(terminal))
        with self.assertRaises(ValueError):
            JIMINY.evaluate(request("terminal", outcome="timeout"))

    def test_context_routes_acs_first_then_one_bounded_research_question(self):
        acs = JIMINY.evaluate(
            request("context_missing", gap=gap(kind="repository", acs="untried"))
        )
        self.assertEqual(acs["action"], "inspect_acs")
        residual = gap(kind="repository", acs="exhausted")
        research = JIMINY.evaluate(
            request("context_missing", seen=[acs["key"]], gap=residual)
        )
        self.assertEqual((research["action"], research["gap"]), ("research", residual))
        self.assertIsNone(JIMINY.evaluate(
            request("context_missing", seen=[research["key"]], gap=residual)
        ))
        self.assertEqual(JIMINY.evaluate(
            request("context_missing", gap=gap(kind="evidence"))
        )["action"], "research")

    def test_blocker_does_not_claim_terminal_and_plan_is_advisory(self):
        blocker = "Need the recorded grant receipt for the active owner."
        advice = JIMINY.evaluate(request("blocked", blocker=blocker))
        self.assertEqual((advice["action"], advice["blocker"]), ("surface_blocker", blocker))
        self.assertNotIn("outcome", advice)
        plan = {
            "proposed_outcome": "Prepare the smallest isolated fix.",
            "uncertainty": "Whether the SDK build is active.",
            "next_decision": "Check which build the receipt proves.",
        }
        advice = JIMINY.evaluate(request("plan_change", plan=plan))
        self.assertEqual((advice["action"], advice["plan"]), ("handoff_wsnh", plan))

    def test_invalid_requests_raise(self):
        no_evidence = request()
        no_evidence["observed"]["evidence"] = []
        invalid_cases = [
            no_evidence,
            request("pending", unexpected="field"),
            request("blocked", blocker=" "),
            request("context_missing", gap=gap(kind="repository")),
            request("context_missing", gap=gap(kind="evidence", acs="untried")),
            request("context_missing", gap={"kind": "evidence", "question": "Unbounded?"}),
            request("plan_change", plan={"proposed_outcome": "Missing uncertainty"}),
            request(seen=["fake-key"]),
            dict(request(), version=True),
        ]
        for invalid in invalid_cases:
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                JIMINY.evaluate(invalid)

    def test_cli_one_line_quiet_output_and_invalid_exit(self):
        command = [sys.executable, "-I", "-B", str(SCRIPT)]
        first = subprocess.run(
            command, input=json.dumps(request()), capture_output=True, text=True, check=True
        )
        self.assertEqual(len(first.stdout.splitlines()), 1)
        self.assertEqual(first.stderr, "")
        reply = json.loads(first.stdout)
        repeated = subprocess.run(
            command,
            input=json.dumps(request(seen=[reply["key"]])),
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual((repeated.stdout, repeated.stderr), ("", ""))
        invalid = subprocess.run(
            command, input='{"version":1,"version":1}', capture_output=True, text=True
        )
        self.assertEqual((invalid.returncode, invalid.stdout), (2, ""))
        self.assertIn("duplicate JSON member version", invalid.stderr)


if __name__ == "__main__":
    unittest.main()

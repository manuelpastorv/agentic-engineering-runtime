import copy
import json
import tempfile
import unittest
from pathlib import Path

from demo.runtime import Runtime, ReferenceWorker, policy_gate, EvidenceVerifier

ROOT = Path(__file__).parents[1] / "demo"
CONTRACT = json.loads((ROOT / "task_contract.json").read_text())
RECORDS = json.loads((ROOT / "sample_input.json").read_text())["records"]


class ConstantWorker:
    def __init__(self, artifact):
        self.artifact = artifact
    def propose(self, contract, records, feedback):
        return self.artifact


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "checkpoint.json"
        self.runtime = Runtime(CONTRACT, RECORDS, self.path)

    def test_full_recovery(self):
        state = self.runtime.run()
        self.assertEqual(state["status"], "ACCEPTED")
        self.assertEqual([e["status"] for e in state["events"]],
                         ["PROPOSED", "REJECTED", "PROPOSED", "VERIFIED", "ACCEPTED"])
        self.assertIn("operational_status", state["events"][1]["feedback"][0])
        self.assertEqual(state["attempt"], 2)

    def test_resume_initial_checkpoint(self):
        self.runtime._save({"input_digest": self.runtime.input_digest, "status": "READY",
                            "attempt": 0, "feedback": [], "artifact": None, "events": []})
        self.assertEqual(self.runtime.run(resume=True)["status"], "ACCEPTED")

    def test_restart_from_checkpoint(self):
        state = self.runtime.run(pause_after_reject=True)
        self.assertEqual(state["status"], "REJECTED")
        resumed = Runtime(CONTRACT, RECORDS, self.path).run(resume=True)
        self.assertEqual(resumed["status"], "ACCEPTED")
        self.assertEqual(resumed["attempt"], 2)

    def test_attempt_budget(self):
        bad = {"operation": "delete_database", "claims": []}
        state = Runtime(CONTRACT, RECORDS, self.path, ConstantWorker(bad)).run()
        self.assertEqual(state["status"], "FAILED")
        self.assertEqual(state["attempt"], 2)
        self.assertNotIn("ACCEPTED", [e["status"] for e in state["events"]])

    def test_empty_claims(self):
        self.assertTrue(policy_gate(CONTRACT, {"operation": "publish_summary", "claims": []}))

    def test_wrong_count(self):
        artifact = {"operation": "publish_summary", "claims":
                    [{"field": "id", "operator": "count", "value": 99}]}
        self.assertEqual(policy_gate(CONTRACT, artifact), [])
        self.assertTrue(EvidenceVerifier().verify(artifact, RECORDS))
        self.assertEqual(Runtime(CONTRACT, RECORDS, self.path,
                                 ConstantWorker(artifact)).run()["status"], "FAILED")

    def test_malformed_claims(self):
        for claims in [None, [None], [{"field": [], "operator": "count", "value": 2}],
                       [{"field": "id", "operator": [], "value": 2}]]:
            self.assertTrue(policy_gate(CONTRACT, {"operation": "publish_summary", "claims": claims}))

    def test_required_claim(self):
        self.assertTrue(policy_gate(CONTRACT, {"operation": "publish_summary", "claims":
                        [{"field": "district", "operator": "all_equal", "value": "Example District"}]}))

    def test_boolean_count(self):
        self.assertTrue(policy_gate(CONTRACT, {"operation": "publish_summary", "claims":
                        [{"field": "id", "operator": "count", "value": True}]}))

    def test_changed_input_blocks_resume(self):
        self.runtime.run(pause_after_reject=True)
        with self.assertRaises(ValueError):
            Runtime(CONTRACT, RECORDS[:1], self.path).run(resume=True)

    def test_tampered_accepted_artifact(self):
        state = self.runtime.run()
        state["artifact"]["claims"][0]["value"] = 99
        self.path.write_text(json.dumps(state))
        with self.assertRaises(ValueError):
            self.runtime.run(resume=True)

    def test_illegal_transition(self):
        state = self.runtime.run()
        with self.assertRaises(ValueError):
            self.runtime._transition(state, "PROPOSED")

    def test_tampered_trace(self):
        state = self.runtime.run()
        state["events"].pop(0)
        self.path.write_text(json.dumps(state))
        with self.assertRaises(ValueError):
            self.runtime.run(resume=True)

    def test_existing_checkpoint_requires_resume(self):
        self.runtime.run()
        with self.assertRaises(ValueError):
            self.runtime.run()

    def test_worker_cannot_mutate_evidence(self):
        class MutatingWorker:
            def propose(self, contract, records, feedback):
                records.append({"id": "FAKE"})
                return {"operation": "publish_summary", "claims":
                        [{"field": "id", "operator": "count", "value": len(records)}]}
        records = copy.deepcopy(RECORDS)
        state = Runtime(CONTRACT, records, self.path, MutatingWorker()).run()
        self.assertEqual(state["status"], "FAILED")
        self.assertEqual(records, RECORDS)

    def test_empty_source_rejected(self):
        with self.assertRaises(ValueError):
            Runtime(CONTRACT, [], self.path)


if __name__ == "__main__":
    unittest.main()

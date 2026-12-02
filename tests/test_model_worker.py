import io
import json
import tempfile
import unittest
from pathlib import Path

from demo.model_worker import ModelWorker
from demo.runtime import Runtime


ROOT = Path(__file__).parents[1] / "demo"
CONTRACT = json.loads((ROOT / "task_contract.json").read_text())
RECORDS = json.loads((ROOT / "sample_input.json").read_text())["records"]


class ModelAdapterTests(unittest.TestCase):
    def test_model_output_has_no_authority_and_receives_feedback(self):
        calls = []

        def transport(request, timeout):
            payload = json.loads(request.data)
            calls.append(json.loads(payload["messages"][1]["content"]))
            self.assertEqual(request.full_url, "https://api.openai.com/v1/chat/completions")
            self.assertEqual(timeout, 30)
            self.assertNotIn("tools", payload)
            artifact = {"operation": "delete_database" if len(calls) == 1 else "publish_summary",
                        "claims": [{"field": "id", "operator": "count", "value": len(RECORDS)}]}
            return io.BytesIO(json.dumps({"choices": [{"message": {
                "content": json.dumps(artifact)}}]}).encode())

        worker = ModelWorker("synthetic-model", "synthetic-test-key", transport)
        with tempfile.TemporaryDirectory() as tmp:
            state = Runtime(CONTRACT, RECORDS, Path(tmp) / "state.json", worker).run()
        self.assertEqual(state["status"], "ACCEPTED")
        self.assertEqual(len(calls), 2)
        self.assertIn("operation not authorized", calls[1]["feedback"])
        self.assertEqual(calls[0]["records"], RECORDS)

    def test_transport_failure_cannot_accept(self):
        def transport(request, timeout):
            raise OSError("unavailable")

        worker = ModelWorker("synthetic-model", "synthetic-test-key", transport)
        with tempfile.TemporaryDirectory() as tmp:
            state = Runtime(CONTRACT, RECORDS, Path(tmp) / "state.json", worker).run()
        self.assertEqual(state["status"], "FAILED")
        self.assertEqual(state["feedback"], ["worker failed"])


if __name__ == "__main__":
    unittest.main()

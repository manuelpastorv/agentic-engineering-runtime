"""Optional OpenAI-compatible proposal worker; the runtime retains acceptance."""
import json
import os
from urllib.request import Request, urlopen


class ModelWorker:
    def __init__(self, model=None, api_key=None, transport=urlopen):
        self.model = model or os.environ.get("DEMO_MODEL")
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        self.transport = transport
        if not self.model or not self.api_key:
            raise ValueError("Set DEMO_MODEL and OPENAI_API_KEY for the optional live worker.")

    def propose(self, contract, records, feedback):
        prompt = (
            "Return exactly one JSON object with operation and claims. Each claim "
            "has field, operator and value. Follow the supplied contract, use only "
            "the supplied records, include required fields, and resolve any feedback. "
            "Do not invent unavailable evidence. You propose; a separate runtime verifies."
        )
        body = {"model": self.model, "messages": [
            {"role": "system", "content": prompt},
            {"role": "user", "content": json.dumps(
                {"contract": contract, "records": records, "feedback": feedback})}
        ], "response_format": {"type": "json_object"}, "max_completion_tokens": 512}
        request = Request("https://api.openai.com/v1/chat/completions",
                          data=json.dumps(body).encode(),
                          headers={"Content-Type": "application/json",
                                   "Authorization": "Bearer " + self.api_key},
                          method="POST")
        with self.transport(request, timeout=30) as response:
            result = json.loads(response.read(1_000_001))
        return json.loads(result["choices"][0]["message"]["content"])

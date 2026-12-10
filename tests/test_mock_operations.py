import json
from pathlib import Path
import re
import unittest

from openapi_schema_validator import OAS30Validator
import yaml

from scripts.validate_policies import parse_nonempty_policy


ROOT = Path(__file__).resolve().parents[1]


class MockOperationsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spec = yaml.safe_load((ROOT / "apis" / "anaplan-api.yml").read_text())
        cls.mocks = json.loads((ROOT / "policies" / "mock-operations.json").read_text())

    def test_requested_operations_have_examples_and_policies(self):
        expected = {
            ("get", "/investors"),
            ("get", "/investors/{investorId}"),
            ("get", "/funds"),
            ("get", "/funds/{fundId}"),
            ("get", "/entities"),
            ("get", "/entities/{entityId}"),
            ("get", "/counterparties"),
            ("get", "/capital"),
            ("get", "/capital-calls"),
            ("get", "/distributions"),
            ("get", "/fund-transactions"),
            ("get", "/investment-transactions"),
            ("get", "/valuations"),
            ("post", "/anaplan/imports"),
            ("post", "/anaplan/process"),
            ("post", "/anaplan/processes/waterfall/run"),
            ("get", "/anaplan/jobs/{jobId}"),
            ("get", "/anaplan/jobs/{jobId}/results"),
            ("get", "/carry-results"),
            ("get", "/waterfall-results"),
            ("get", "/investor-allocations"),
            ("get", "/fund-performance"),
        }
        operation_ids = set()
        for method, path in expected:
            with self.subTest(method=method, path=path):
                operation = self.spec["paths"][path][method]
                operation_id = operation["operationId"]
                self.assertNotIn(operation_id, operation_ids)
                operation_ids.add(operation_id)
                generated_id = re.sub(r"[^a-z0-9]+", "-", f"{method}-{path}".lower()).strip("-")
                self.assertEqual(operation_id, generated_id)
                status = 202 if method == "post" else 200
                self.assertEqual(self.mocks[operation_id], status)
                response = operation["responses"][str(status)]["content"]["application/json"]
                self.assertTrue(response["example"])
                self.assertEqual(response["schema"]["type"], "array" if isinstance(response["example"], list) else "object")
                OAS30Validator(response["schema"]).validate(response["example"])
        self.assertEqual(operation_ids, set(self.mocks))

    def test_filters_are_optional_and_declared(self):
        for path, name in [
            ("/capital-calls", "lastModified"),
            ("/fund-transactions", "lastModified"),
            ("/valuations", "period"),
            ("/carry-results", "fundId"),
        ]:
            with self.subTest(path=path):
                parameters = self.spec["paths"][path]["get"]["parameters"]
                parameter = next(p for p in parameters if p["name"] == name)
                self.assertEqual(parameter["in"], "query")
                self.assertFalse(parameter["required"])

    def test_mock_policies_use_matching_status_and_inherit(self):
        for status in set(self.mocks.values()):
            with self.subTest(status=status):
                policy = parse_nonempty_policy(ROOT / "policies" / f"mock-{status}.xml")
                if policy is None:
                    continue
                inbound = policy.find("inbound")
                self.assertEqual([element.tag for element in inbound], ["base", "mock-response"])
                self.assertEqual(
                    inbound.find("mock-response").attrib,
                    {"status-code": str(status), "content-type": "application/json"},
                )
                for section in ("backend", "outbound", "on-error"):
                    self.assertIsNotNone(policy.find(f"{section}/base"))


if __name__ == "__main__":
    unittest.main()

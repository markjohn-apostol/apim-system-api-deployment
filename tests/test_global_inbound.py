from pathlib import Path
import unittest

from scripts.validate_policies import parse_nonempty_policy


ROOT = Path(__file__).resolve().parents[1]


class GlobalInboundPolicyTest(unittest.TestCase):
    def test_requested_cors_configuration(self):
        inbound = parse_nonempty_policy(ROOT / "policies" / "inbound.xml")
        if inbound is None:
            self.skipTest("Empty policy files are ignored")
        self.assertEqual(inbound.tag, "inbound")
        cors = inbound.find("cors")
        self.assertIsNotNone(cors)
        self.assertEqual(cors.attrib, {
            "allow-credentials": "true",
            "terminate-unmatched-request": "false",
        })
        self.assertEqual(cors.findtext("allowed-origins/origin"), "null")
        self.assertEqual(cors.find("allowed-methods").get("preflight-result-max-age"), "300")
        for path in ("allowed-methods/method", "allowed-headers/header", "expose-headers/header"):
            self.assertEqual(cors.findtext(path), "*")


if __name__ == "__main__":
    unittest.main()

from pathlib import Path
import tempfile
import unittest

from scripts.validate_policies import validate_policies


class ValidatePoliciesTest(unittest.TestCase):
    def test_empty_files_are_skipped_and_nonempty_files_are_checked(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            directory = Path(temporary_directory)
            (directory / "empty.xml").write_bytes(b"")
            (directory / "whitespace.xml").write_bytes(b" \t\r\n")
            (directory / "valid.xml").write_text("<policies><inbound /></policies>")
            nested = directory / "nested"
            nested.mkdir()
            invalid = nested / "invalid.xml"
            invalid.write_text("<policies><inbound></policies>")

            errors = validate_policies(directory)

            self.assertEqual([path for path, _ in errors], [invalid])
            self.assertTrue(str(errors[0][1]))

    def test_missing_directory_fails(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            with self.assertRaises(NotADirectoryError):
                validate_policies(Path(temporary_directory) / "missing")


if __name__ == "__main__":
    unittest.main()

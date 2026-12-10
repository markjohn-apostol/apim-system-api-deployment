from pathlib import Path
import sys
import xml.etree.ElementTree as ET


def parse_nonempty_policy(path):
    content = path.read_bytes()
    if not content.strip():
        return None
    return ET.fromstring(content)


def validate_policies(directory):
    if not directory.is_dir():
        raise NotADirectoryError(f"Policy directory not found: {directory}")

    errors = []
    for path in sorted(directory.rglob("*.xml")):
        try:
            parse_nonempty_policy(path)
        except ET.ParseError as error:
            errors.append((path, error))
    return errors


def main():
    directory = Path(__file__).resolve().parents[1] / "policies"
    errors = validate_policies(directory)
    for path, error in errors:
        print(f"{path}: {error}", file=sys.stderr)
    if errors:
        return 1
    print("Non-empty policy XML files are well-formed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

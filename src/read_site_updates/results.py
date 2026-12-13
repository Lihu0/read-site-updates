import json
import sys
from pathlib import Path

from deepdiff import DeepDiff

if "__compiled__" in globals():
    BASE_DIR = Path(sys.argv[0]).resolve().parent
else:
    BASE_DIR = Path.cwd()

STATE_FILE = BASE_DIR / Path("data.json")


def diff_and_save(new_data: dict) -> dict:
    try:
        old_data = json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except FileNotFoundError:
        STATE_FILE.write_text(json.dumps(new_data, indent=2), encoding="utf-8")
        print("Initial data saved.")
        return {}

    diff = DeepDiff(old_data, new_data, ignore_order=True)

    if diff:
        print("Changes detected!")
        print(diff.to_json(indent=2))
        STATE_FILE.write_text(json.dumps(new_data, indent=2), encoding="utf-8")
    else:
        print("No changes detected.")

    return diff.to_dict()

import json

from deepdiff import DeepDiff

from .paths import BASE_DIR

STATE_FILE = BASE_DIR / "data.json"


def diff_and_save(new_data: dict) -> dict:
    try:
        old_data = json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except FileNotFoundError:
        STATE_FILE.write_text(json.dumps(new_data, indent=2), encoding="utf-8")
        return {}

    diff = DeepDiff(old_data, new_data, ignore_order=True)

    if diff:
        STATE_FILE.write_text(json.dumps(new_data, indent=2), encoding="utf-8")

    return diff.to_dict()

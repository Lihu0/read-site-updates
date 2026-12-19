import hashlib
import json
from pathlib import Path

from deepdiff import DeepDiff

from .paths import BASE_DIR

DATA_DIR = BASE_DIR / "data"


def state_file_for_url(url: str) -> Path:
    url_hash = hashlib.sha256(url.encode("utf-8")).hexdigest()
    return DATA_DIR / f"{url_hash}.json"


def diff_and_save(new_data: dict[str, dict]) -> dict[str, dict]:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    result: dict[str, dict] = {}

    for url, new_url_data in new_data.items():
        state_file = state_file_for_url(url)

        try:
            old_url_data = json.loads(state_file.read_text(encoding="utf-8"))
        except FileNotFoundError:
            state_file.write_text(
                json.dumps(new_url_data, indent=2),
                encoding="utf-8",
            )
            continue

        diff = DeepDiff(
            old_url_data,
            new_url_data,
            view="tree",
            verbose_level=2,
            ignore_order=True,
        )

        if diff:
            state_file.write_text(
                json.dumps(new_url_data, indent=2),
                encoding="utf-8",
            )
            result[url] = diff

    return result

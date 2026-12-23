import hashlib
import json
from pathlib import Path

from deepdiff import DeepDiff

from .paths import BASE_DIR

DATA_DIR = BASE_DIR / "data"


def _state_file_for_url(url: str) -> Path:
    url_hash = hashlib.sha256(url.encode("utf-8")).hexdigest()
    return DATA_DIR / f"{url_hash}.json"


def diff_data(new_data: dict[str, dict]) -> dict[str, DeepDiff]:
    result = {}

    for url, new_url_data in new_data.items():
        state_file = _state_file_for_url(url)

        try:
            old_url_data = json.loads(state_file.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, FileNotFoundError):
            continue

        diff = DeepDiff(
            old_url_data,
            new_url_data,
            view="tree",
            verbose_level=2,
            ignore_order=True,
        )

        if diff:
            result[url] = diff

    return result


def save_data(new_data: dict[str, dict]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    for url, url_data in new_data.items():
        state_file = _state_file_for_url(url)

        state_file.write_text(
            json.dumps(url_data, indent=2),
            encoding="utf-8",
        )

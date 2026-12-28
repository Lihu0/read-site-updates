import hashlib
import json
import logging

from deepdiff import DeepDiff

from read_site_updates import results


def test_state_file_for_url():
    url = "https://example.com"

    expected_hash = hashlib.sha256(url.encode("utf-8")).hexdigest()
    expected_path = results.DATA_DIR / f"{expected_hash}.json"

    assert results._state_file_for_url(url) == expected_path


def test_diff_data_detects_changes(tmp_path, monkeypatch):
    monkeypatch.setattr(results, "DATA_DIR", tmp_path)

    url = "https://example.com"
    old_data = {"title": "Old title"}
    new_data = {"title": "New title"}

    state_file = results._state_file_for_url(url)
    state_file.write_text(
        json.dumps(old_data, indent=2),
        encoding="utf-8",
    )

    diff = results.diff_data({url: new_data})

    assert url in diff
    assert isinstance(diff[url], DeepDiff)
    assert diff[url].to_dict() == {
        "values_changed": {
            "root['title']": {"new_value": "New title", "old_value": "Old title"}
        }
    }


def test_diff_data_returns_empty_when_no_changes(tmp_path, monkeypatch):
    monkeypatch.setattr(results, "DATA_DIR", tmp_path)

    url = "https://example.com"
    data = {"title": "Same title"}

    state_file = results._state_file_for_url(url)
    state_file.write_text(
        json.dumps(data, indent=2),
        encoding="utf-8",
    )

    diff = results.diff_data({url: data})

    assert url not in diff


def test_diff_data_skips_invalid_json(tmp_path, monkeypatch):
    monkeypatch.setattr(results, "DATA_DIR", tmp_path)

    url = "https://example.com"
    invalid_json = "{invalid json"

    state_file = results._state_file_for_url(url)
    state_file.write_text(invalid_json, encoding="utf-8")

    new_data = {"title": "New title"}
    diff = results.diff_data({url: new_data})

    assert url not in diff


def test_diff_data_logs_invalid_json_with_file(tmp_path, monkeypatch, caplog):
    monkeypatch.setattr(results, "DATA_DIR", tmp_path)

    url = "https://example.com"
    state_file = results._state_file_for_url(url)
    state_file.write_text("{invalid json", encoding="utf-8")

    with caplog.at_level(logging.WARNING):
        diff = results.diff_data({url: {"title": "New title"}})

    assert url not in diff
    assert str(state_file) in caplog.text


def test_save_data_creates_files(tmp_path, monkeypatch):
    monkeypatch.setattr(results, "DATA_DIR", tmp_path)

    url = "https://example.com"
    data = {"title": "Some title"}

    results.save_data({url: data})

    state_file = results._state_file_for_url(url)
    assert state_file.exists()

    saved_data = json.loads(state_file.read_text(encoding="utf-8"))
    assert saved_data == data

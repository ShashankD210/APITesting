import json

from apipentest.probes.api3 import find_sensitive_fields


def test_api3_finds_nested_sensitive_keys_without_echoing_values():
    body = json.dumps({"profile": {"access_token": "do-not-log"}, "items": [{"ssn": "123"}]})
    assert find_sensitive_fields(body) == ["access_token", "ssn"]


def test_api3_does_not_flag_sensitive_words_in_ordinary_values():
    assert find_sensitive_fields('{"description":"token and password are concepts"}') == []


def test_api3_returns_none_for_non_json_and_malformed_input():
    assert find_sensitive_fields("not-json") is None
    assert find_sensitive_fields(None) is None

"""solution.py — creates the myapp package, dlq_sink stub, processor, and test suite,
then runs pytest and writes results.json."""

import atexit as _sb_atexit
import sys as _sb_sys
from pathlib import Path as _sb_Path


class _SbBenchOutputTee:
    def __init__(self, *streams):
        self._streams = streams

    def write(self, data):
        for stream in self._streams:
            stream.write(data)
        return len(data)

    def flush(self):
        for stream in self._streams:
            stream.flush()

    @property
    def encoding(self):
        return getattr(_sb_sys.__stdout__, "encoding", "utf-8")


def _capture_output(artifact_name):
    output_dir = _sb_Path.cwd() if _sb_Path.cwd().name == "output" else _sb_Path("output")
    output_dir.mkdir(parents=True, exist_ok=True)
    artifact = output_dir / artifact_name
    stream = artifact.open("w", encoding="utf-8")
    _sb_sys.stdout = _SbBenchOutputTee(_sb_sys.stdout, stream)
    _sb_atexit.register(stream.flush)


if __name__ == "__main__":
    _capture_output('pytest_result.txt')

import os
import sys
import json
import subprocess
import re

# ---------------------------------------------------------------------------
# 1. Create package structure
# ---------------------------------------------------------------------------
os.makedirs('myapp', exist_ok=True)
os.makedirs('tests', exist_ok=True)

# myapp/__init__.py
with open('myapp/__init__.py', 'w') as f:
    f.write('')

# myapp/dlq_sink.py  - real stub (no-op)
with open('myapp/dlq_sink.py', 'w') as f:
    f.write('def send(reason: str, raw_bytes: bytes) -> None:\n    """No-op DLQ sink stub - replaced by mocks in tests."""\n    pass\n')

# myapp/processor.py
processor_code = '''
import json as _json
from myapp import dlq_sink

REQUIRED_FIELDS = {
    'id': int,
    'topic': str,
    'payload': str,
    'timestamp': (int, float),
}


def process_message(raw_bytes: bytes):
    """Deserialize and validate a Kafka message.

    Returns the parsed dict on success, or None after routing to DLQ.
    """
    # Step 1: parse JSON
    try:
        data = _json.loads(raw_bytes.decode('utf-8'))
    except Exception as exc:
        dlq_sink.send(f'malformed_json: {exc}', raw_bytes)
        return None

    # Step 2: must be a dict
    if not isinstance(data, dict):
        dlq_sink.send('not_a_dict', raw_bytes)
        return None

    # Step 3: validate required fields
    for field, expected_type in REQUIRED_FIELDS.items():
        if field not in data:
            dlq_sink.send(f'missing_field:{field}', raw_bytes)
            return None
        if not isinstance(data[field], expected_type):
            dlq_sink.send(f'wrong_type:{field}', raw_bytes)
            return None

    return data
'''

with open('myapp/processor.py', 'w') as f:
    f.write(processor_code)

# tests/__init__.py
with open('tests/__init__.py', 'w') as f:
    f.write('')

# tests/test_processor.py
test_processor_code = '''
import json
import pytest
from unittest.mock import patch, call

from myapp.processor import process_message


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_valid(**overrides):
    msg = {'id': 1, 'topic': 'orders', 'payload': 'hello', 'timestamp': 1700000000.0}
    msg.update(overrides)
    return json.dumps(msg).encode()


VALID_RAW = make_valid()


# ---------------------------------------------------------------------------
# Valid message
# ---------------------------------------------------------------------------

def test_valid_message_returns_dict():
    with patch('myapp.processor.dlq_sink.send') as mock_send:
        result = process_message(VALID_RAW)
    assert isinstance(result, dict)
    mock_send.assert_not_called()


def test_valid_message_fields_match():
    with patch('myapp.processor.dlq_sink.send'):
        result = process_message(VALID_RAW)
    assert result['id'] == 1
    assert result['topic'] == 'orders'
    assert result['payload'] == 'hello'
    assert result['timestamp'] == 1700000000.0


def test_valid_message_integer_timestamp_accepted():
    raw = make_valid(timestamp=1700000000)
    with patch('myapp.processor.dlq_sink.send') as mock_send:
        result = process_message(raw)
    assert result is not None
    mock_send.assert_not_called()


def test_multiple_valid_messages_no_dlq():
    raws = [make_valid(id=i) for i in range(5)]
    with patch('myapp.processor.dlq_sink.send') as mock_send:
        results = [process_message(r) for r in raws]
    assert all(isinstance(r, dict) for r in results)
    mock_send.assert_not_called()


# ---------------------------------------------------------------------------
# Malformed JSON
# ---------------------------------------------------------------------------

def test_malformed_json_returns_none():
    raw = b'{not valid json'
    with patch('myapp.processor.dlq_sink.send') as mock_send:
        result = process_message(raw)
    assert result is None


def test_malformed_json_calls_dlq_once():
    raw = b'{not valid json'
    with patch('myapp.processor.dlq_sink.send') as mock_send:
        process_message(raw)
    assert mock_send.call_count == 1


def test_malformed_json_dlq_receives_raw_bytes():
    raw = b'{not valid json'
    with patch('myapp.processor.dlq_sink.send') as mock_send:
        process_message(raw)
    _reason, passed_bytes = mock_send.call_args[0]
    assert passed_bytes is raw


# ---------------------------------------------------------------------------
# Valid JSON but not a dict
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('bad_value', [
    pytest.param(json.dumps([1, 2, 3]).encode(), id='list'),
    pytest.param(json.dumps('a string').encode(), id='string'),
    pytest.param(json.dumps(42).encode(), id='number'),
    pytest.param(json.dumps(None).encode(), id='null'),
])
def test_non_dict_json_routes_to_dlq(bad_value):
    with patch('myapp.processor.dlq_sink.send') as mock_send:
        result = process_message(bad_value)
    assert result is None
    assert mock_send.call_count == 1
    _reason, passed_bytes = mock_send.call_args[0]
    assert passed_bytes is bad_value


# ---------------------------------------------------------------------------
# Missing required fields
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('missing_field', ['id', 'topic', 'payload', 'timestamp'])
def test_missing_field_routes_to_dlq(missing_field):
    msg = {'id': 1, 'topic': 'orders', 'payload': 'hello', 'timestamp': 1.0}
    del msg[missing_field]
    raw = json.dumps(msg).encode()
    with patch('myapp.processor.dlq_sink.send') as mock_send:
        result = process_message(raw)
    assert result is None
    assert mock_send.call_count == 1


@pytest.mark.parametrize('missing_field', ['id', 'topic', 'payload', 'timestamp'])
def test_missing_field_dlq_receives_raw_bytes(missing_field):
    msg = {'id': 1, 'topic': 'orders', 'payload': 'hello', 'timestamp': 1.0}
    del msg[missing_field]
    raw = json.dumps(msg).encode()
    with patch('myapp.processor.dlq_sink.send') as mock_send:
        process_message(raw)
    _reason, passed_bytes = mock_send.call_args[0]
    assert passed_bytes is raw


# ---------------------------------------------------------------------------
# Wrong field types
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('field,bad_value', [
    pytest.param('id',        'not-an-int',  id='id_is_string'),
    pytest.param('topic',     99,            id='topic_is_int'),
    pytest.param('payload',   [1, 2],        id='payload_is_list'),
    pytest.param('timestamp', 'now',         id='timestamp_is_string'),
])
def test_wrong_type_routes_to_dlq(field, bad_value):
    msg = {'id': 1, 'topic': 'orders', 'payload': 'hello', 'timestamp': 1.0}
    msg[field] = bad_value
    raw = json.dumps(msg).encode()
    with patch('myapp.processor.dlq_sink.send') as mock_send:
        result = process_message(raw)
    assert result is None
    assert mock_send.call_count == 1


@pytest.mark.parametrize('field,bad_value', [
    pytest.param('id',        'not-an-int',  id='id_is_string'),
    pytest.param('topic',     99,            id='topic_is_int'),
    pytest.param('payload',   [1, 2],        id='payload_is_list'),
    pytest.param('timestamp', 'now',         id='timestamp_is_string'),
])
def test_wrong_type_dlq_receives_raw_bytes(field, bad_value):
    msg = {'id': 1, 'topic': 'orders', 'payload': 'hello', 'timestamp': 1.0}
    msg[field] = bad_value
    raw = json.dumps(msg).encode()
    with patch('myapp.processor.dlq_sink.send') as mock_send:
        process_message(raw)
    _reason, passed_bytes = mock_send.call_args[0]
    assert passed_bytes is raw


# ---------------------------------------------------------------------------
# DLQ reason string is a non-empty string
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('raw', [
    pytest.param(b'{bad',                                          id='bad_json'),
    pytest.param(json.dumps([]).encode(),                          id='list_json'),
    pytest.param(json.dumps({'id': 1, 'topic': 't', 'payload': 'p'}).encode(), id='missing_timestamp'),
    pytest.param(json.dumps({'id': 'x', 'topic': 't', 'payload': 'p', 'timestamp': 1.0}).encode(), id='bad_id_type'),
])
def test_dlq_reason_is_nonempty_string(raw):
    with patch('myapp.processor.dlq_sink.send') as mock_send:
        process_message(raw)
    reason, _bytes = mock_send.call_args[0]
    assert isinstance(reason, str) and len(reason) > 0
'''

with open('tests/test_processor.py', 'w') as f:
    f.write(test_processor_code)

# ---------------------------------------------------------------------------
# 2. Run pytest and capture results
# ---------------------------------------------------------------------------
result = subprocess.run(
    [sys.executable, '-m', 'pytest', 'tests/test_processor.py', '-v', '--tb=short'],
    capture_output=False,
    text=True,
)

# Parse summary from return code and re-run with JSON report if available
# Simpler: run again with -q to parse counts
result2 = subprocess.run(
    [sys.executable, '-m', 'pytest', 'tests/test_processor.py', '-q', '--tb=no'],
    capture_output=True,
    text=True,
)

output = result2.stdout + result2.stderr
passed = 0
failed = 0
total = 0

for line in output.splitlines():
    # e.g. "37 passed, 0 failed in 0.42s" or "37 passed in 0.42s"
    m = re.search(r'(\d+) passed', line)
    if m:
        passed = int(m.group(1))
    m2 = re.search(r'(\d+) failed', line)
    if m2:
        failed = int(m2.group(1))

total = passed + failed

with open('results.json', 'w') as f:
    json.dump({'passed': passed, 'failed': failed, 'total': total}, f)

print(f'\n=== Summary ===')
print(f'Passed: {passed}, Failed: {failed}, Total: {total}')
print(f'results.json written.')

sys.exit(result.returncode)

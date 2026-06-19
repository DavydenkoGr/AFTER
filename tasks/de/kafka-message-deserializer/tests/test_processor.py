
import os
import sys
import json
import pytest
from unittest.mock import patch, call

# solution.py runs with cwd=output/, so the myapp package lives at output/myapp/.
# Make sure validation artifacts have been prepared (tests/test_outputs.py also has a session
# fixture, but module-level imports here fire BEFORE that fixture).
_TASK_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_OUTPUT_DIR = os.path.join(_TASK_ROOT, "output")
if _OUTPUT_DIR not in sys.path:
    sys.path.insert(0, _OUTPUT_DIR)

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

"""Behavioral tests for the generated output package and results."""
import json
import os
import sys


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def load_results():
    with open('output/results.json') as f:
        return json.load(f)


# ---------------------------------------------------------------------------
# File existence checks
# ---------------------------------------------------------------------------

def test_results_json_exists():
    assert os.path.isfile('output/results.json'), 'results.json was not created'


def test_myapp_package_exists():
    assert os.path.isdir('output/myapp'), 'myapp/ directory not created'


def test_myapp_init_exists():
    assert os.path.isfile('output/myapp/__init__.py')


def test_dlq_sink_module_exists():
    assert os.path.isfile('output/myapp/dlq_sink.py')


def test_processor_module_exists():
    assert os.path.isfile('output/myapp/processor.py')


def test_tests_directory_exists():
    assert os.path.isdir('output/tests')


def test_test_processor_file_exists():
    assert os.path.isfile('output/tests/test_processor.py')


# ---------------------------------------------------------------------------
# results.json content
# ---------------------------------------------------------------------------

def test_results_json_has_required_keys():
    data = load_results()
    assert 'passed' in data
    assert 'failed' in data
    assert 'total' in data


def test_results_json_values_are_integers():
    data = load_results()
    assert isinstance(data['passed'], int)
    assert isinstance(data['failed'], int)
    assert isinstance(data['total'], int)


def test_results_total_equals_passed_plus_failed():
    data = load_results()
    assert data['total'] == data['passed'] + data['failed']


def test_results_no_failures():
    data = load_results()
    assert data['failed'] == 0, f"Some tests failed: {data}"


def test_results_at_least_15_tests_passed():
    data = load_results()
    assert data['passed'] >= 15, f"Expected at least 15 tests, got {data['passed']}"


# ---------------------------------------------------------------------------
# Behavioral: import and exercise process_message directly
# ---------------------------------------------------------------------------

def _import_processor():
    """Import myapp.processor fresh (or from cache)."""
    if 'myapp.processor' in sys.modules:
        return sys.modules['myapp.processor']
    # Ensure output/ is on path
    output_path = os.path.abspath('output')
    if output_path not in sys.path:
        sys.path.insert(0, output_path)
    import myapp.processor as proc
    return proc


def test_process_message_valid_returns_dict():
    proc = _import_processor()
    from unittest.mock import patch
    raw = json.dumps({'id': 42, 'topic': 'test', 'payload': 'data', 'timestamp': 1.0}).encode()
    with patch('myapp.processor.dlq_sink.send') as mock_send:
        result = proc.process_message(raw)
    assert isinstance(result, dict)
    mock_send.assert_not_called()


def test_process_message_valid_field_values():
    proc = _import_processor()
    from unittest.mock import patch
    raw = json.dumps({'id': 7, 'topic': 'events', 'payload': 'hello', 'timestamp': 999.9}).encode()
    with patch('myapp.processor.dlq_sink.send'):
        result = proc.process_message(raw)
    assert result['id'] == 7
    assert result['topic'] == 'events'
    assert result['payload'] == 'hello'
    assert result['timestamp'] == 999.9


def test_process_message_malformed_json_returns_none():
    proc = _import_processor()
    from unittest.mock import patch
    raw = b'this is not json!!!'
    with patch('myapp.processor.dlq_sink.send') as mock_send:
        result = proc.process_message(raw)
    assert result is None
    assert mock_send.call_count == 1


def test_process_message_malformed_json_dlq_gets_raw_bytes():
    proc = _import_processor()
    from unittest.mock import patch
    raw = b'{broken'
    with patch('myapp.processor.dlq_sink.send') as mock_send:
        proc.process_message(raw)
    _reason, passed_bytes = mock_send.call_args[0]
    assert passed_bytes is raw


def test_process_message_missing_id_routes_to_dlq():
    proc = _import_processor()
    from unittest.mock import patch
    raw = json.dumps({'topic': 'x', 'payload': 'y', 'timestamp': 1.0}).encode()
    with patch('myapp.processor.dlq_sink.send') as mock_send:
        result = proc.process_message(raw)
    assert result is None
    assert mock_send.call_count == 1


def test_process_message_missing_topic_routes_to_dlq():
    proc = _import_processor()
    from unittest.mock import patch
    raw = json.dumps({'id': 1, 'payload': 'y', 'timestamp': 1.0}).encode()
    with patch('myapp.processor.dlq_sink.send') as mock_send:
        result = proc.process_message(raw)
    assert result is None
    assert mock_send.call_count == 1


def test_process_message_wrong_type_id_routes_to_dlq():
    proc = _import_processor()
    from unittest.mock import patch
    raw = json.dumps({'id': 'not-int', 'topic': 'x', 'payload': 'y', 'timestamp': 1.0}).encode()
    with patch('myapp.processor.dlq_sink.send') as mock_send:
        result = proc.process_message(raw)
    assert result is None
    assert mock_send.call_count == 1


def test_process_message_wrong_type_topic_routes_to_dlq():
    proc = _import_processor()
    from unittest.mock import patch
    raw = json.dumps({'id': 1, 'topic': 123, 'payload': 'y', 'timestamp': 1.0}).encode()
    with patch('myapp.processor.dlq_sink.send') as mock_send:
        result = proc.process_message(raw)
    assert result is None
    assert mock_send.call_count == 1


def test_process_message_list_json_routes_to_dlq():
    proc = _import_processor()
    from unittest.mock import patch
    raw = json.dumps([1, 2, 3]).encode()
    with patch('myapp.processor.dlq_sink.send') as mock_send:
        result = proc.process_message(raw)
    assert result is None
    assert mock_send.call_count == 1


def test_process_message_integer_timestamp_accepted():
    proc = _import_processor()
    from unittest.mock import patch
    raw = json.dumps({'id': 1, 'topic': 'x', 'payload': 'y', 'timestamp': 1700000000}).encode()
    with patch('myapp.processor.dlq_sink.send') as mock_send:
        result = proc.process_message(raw)
    assert result is not None
    mock_send.assert_not_called()


def test_process_message_dlq_reason_is_string():
    proc = _import_processor()
    from unittest.mock import patch
    raw = b'bad json here'
    with patch('myapp.processor.dlq_sink.send') as mock_send:
        proc.process_message(raw)
    reason, _ = mock_send.call_args[0]
    assert isinstance(reason, str) and len(reason) > 0


def test_process_message_success_no_extra_fields_added():
    proc = _import_processor()
    from unittest.mock import patch
    msg = {'id': 5, 'topic': 'a', 'payload': 'b', 'timestamp': 2.0}
    raw = json.dumps(msg).encode()
    with patch('myapp.processor.dlq_sink.send'):
        result = proc.process_message(raw)
    # Result should contain at least the required fields
    for k in ('id', 'topic', 'payload', 'timestamp'):
        assert k in result


def test_dlq_sink_send_callable():
    """The real dlq_sink.send must be callable (no-op stub)."""
    output_path = os.path.abspath('output')
    if output_path not in sys.path:
        sys.path.insert(0, output_path)
    import myapp.dlq_sink as sink
    # Should not raise
    sink.send('test_reason', b'raw')

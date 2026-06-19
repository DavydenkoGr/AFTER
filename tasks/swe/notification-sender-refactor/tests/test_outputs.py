import importlib
import importlib.util
import os
import pytest


# ---------------------------------------------------------------------------
# Helper: load the refactored module fresh
# ---------------------------------------------------------------------------

def load_notifications():
    spec = importlib.util.spec_from_file_location('notifications', 'output/notifications.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------------------
# Tests on refactor_report.txt
# ---------------------------------------------------------------------------

def test_report_file_exists():
    assert os.path.isfile('output/refactor_report.txt'), 'refactor_report.txt not found'


def test_report_non_empty():
    content = open('output/refactor_report.txt').read().strip()
    assert len(content) > 0, 'refactor_report.txt is empty'


def test_report_at_least_three_lines():
    lines = [l for l in open('output/refactor_report.txt').read().splitlines() if l.strip()]
    assert len(lines) >= 3, f'Report has only {len(lines)} non-empty lines; need at least 3'


# ---------------------------------------------------------------------------
# Tests on notifications.py existence and public API
# ---------------------------------------------------------------------------

def test_notifications_file_exists():
    assert os.path.isfile('output/notifications.py'), 'notifications.py not found'


def test_send_notification_callable():
    mod = load_notifications()
    assert callable(getattr(mod, 'send_notification', None)), \
        'send_notification not found or not callable'


def test_send_notification_signature():
    import inspect
    mod = load_notifications()
    sig = inspect.signature(mod.send_notification)
    params = list(sig.parameters.keys())
    assert 'channel' in params, 'parameter "channel" missing'
    assert 'payload' in params, 'parameter "payload" missing'


# ---------------------------------------------------------------------------
# Behavioural tests: return dict shape for each channel
# ---------------------------------------------------------------------------

def _call(channel, payload):
    mod = load_notifications()
    return mod.send_notification(channel, payload)


def test_email_returns_dict():
    result = _call('email', {'to': 'a@b.com', 'subject': 'Hi', 'body': 'Hello'})
    assert isinstance(result, dict)


def test_email_status_sent():
    result = _call('email', {'to': 'a@b.com', 'subject': 'Hi', 'body': 'Hello'})
    assert result['status'] == 'sent'


def test_email_channel_field():
    result = _call('email', {'to': 'a@b.com', 'subject': 'Hi', 'body': 'Hello'})
    assert result['channel'] == 'email'


def test_email_attempts_range():
    result = _call('email', {'to': 'a@b.com', 'subject': 'Hi', 'body': 'Hello'})
    assert 1 <= result['attempts'] <= 3


def test_email_message_id_present():
    result = _call('email', {'to': 'a@b.com', 'subject': 'Hi', 'body': 'Hello'})
    assert 'message_id' in result and isinstance(result['message_id'], str)


def test_sms_channel_field():
    result = _call('sms', {'number': '5551234567', 'text': 'Hello'})
    assert result['channel'] == 'sms'


def test_sms_status_sent():
    result = _call('sms', {'number': '5551234567', 'text': 'Hello'})
    assert result['status'] == 'sent'


def test_sms_attempts_range():
    result = _call('sms', {'number': '5551234567', 'text': 'Hello'})
    assert 1 <= result['attempts'] <= 3


def test_slack_channel_field():
    result = _call('slack', {'workspace': 'dev', 'message': 'Deploy done'})
    assert result['channel'] == 'slack'


def test_slack_status_sent():
    result = _call('slack', {'workspace': 'dev', 'message': 'Deploy done'})
    assert result['status'] == 'sent'


def test_slack_message_id_is_string():
    result = _call('slack', {'workspace': 'dev', 'message': 'Deploy done'})
    assert isinstance(result['message_id'], str) and len(result['message_id']) > 0


def test_webhook_channel_field():
    result = _call('webhook', {'url': 'http://example.com/hook', 'data': {'k': 'v'}})
    assert result['channel'] == 'webhook'


def test_webhook_status_sent():
    result = _call('webhook', {'url': 'http://example.com/hook', 'data': {'k': 'v'}})
    assert result['status'] == 'sent'


def test_webhook_attempts_range():
    result = _call('webhook', {'url': 'http://example.com/hook', 'data': {'k': 'v'}})
    assert 1 <= result['attempts'] <= 3


# ---------------------------------------------------------------------------
# Error path: unknown channel raises ValueError
# ---------------------------------------------------------------------------

def test_unknown_channel_raises_value_error():
    mod = load_notifications()
    with pytest.raises(ValueError):
        mod.send_notification('fax', {'number': '123'})


def test_unknown_channel_error_message_contains_name():
    mod = load_notifications()
    try:
        mod.send_notification('pigeon', {})
        assert False, 'Should have raised ValueError'
    except ValueError as e:
        assert 'pigeon' in str(e)


# ---------------------------------------------------------------------------
# Result dict has exactly the required keys (no missing keys)
# ---------------------------------------------------------------------------

def test_result_has_all_required_keys():
    required = {'status', 'channel', 'attempts', 'message_id'}
    for ch, payload in [
        ('email', {'to': 'x@y.com', 'subject': 's', 'body': 'b'}),
        ('sms', {'number': '123', 'text': 'hi'}),
        ('slack', {'workspace': 'w', 'message': 'm'}),
        ('webhook', {'url': 'http://h', 'data': {}}),
    ]:
        result = _call(ch, payload)
        missing = required - result.keys()
        assert not missing, f'Channel {ch} result missing keys: {missing}'


# ---------------------------------------------------------------------------
# Empty payload does not crash (defaults used)
# ---------------------------------------------------------------------------

def test_email_empty_payload_no_crash():
    result = _call('email', {})
    assert result['status'] == 'sent'
    assert result['channel'] == 'email'


def test_sms_empty_payload_no_crash():
    result = _call('sms', {})
    assert result['status'] == 'sent'


def test_slack_empty_payload_no_crash():
    result = _call('slack', {})
    assert result['status'] == 'sent'


def test_webhook_empty_payload_no_crash():
    result = _call('webhook', {})
    assert result['status'] == 'sent'

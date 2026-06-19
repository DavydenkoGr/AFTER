#!/usr/bin/env python3
"""Generate the initial notifications.py with the tangled conditional."""
import os
from pathlib import Path

_TASK_ROOT = Path(__file__).resolve().parent
_ENV_DATA = _TASK_ROOT / "environment" / "data"
_ENV_DATA.mkdir(parents=True, exist_ok=True)

code = '''
import random
import hashlib
import time

# Simulated delivery: succeeds with 80% probability per attempt
def _attempt_delivery(channel, payload):
    seed = hash((channel, str(payload), time.time_ns()))
    rng = random.Random(seed)
    return rng.random() < 0.8


def send_notification(channel: str, payload: dict) -> dict:
    """Send a notification via the specified channel.

    Returns a dict with keys: status, channel, attempts, message_id.
    Raises ValueError for unknown channels.
    """
    if channel == "email":
        # Email-specific formatting
        subject = payload.get("subject", "(no subject)")
        body = payload.get("body", "")
        formatted = f"EMAIL | To: {payload.get(\'to\', \'unknown\')} | Subject: {subject} | Body: {body}"
        attempts = 0
        success = False
        for i in range(3):
            attempts += 1
            if _attempt_delivery(channel, formatted):
                success = True
                break
        if not success:
            attempts = 3
        msg_id = hashlib.md5(formatted.encode()).hexdigest()[:8]
        print(f"[LOG] email attempt={attempts} success={success} id={msg_id}")
        return {"status": "sent", "channel": "email", "attempts": attempts, "message_id": msg_id}

    elif channel == "sms":
        # SMS-specific formatting
        number = payload.get("number", "0000000000")
        text = payload.get("text", "")
        formatted = f"SMS | To: {number} | Text: {text}"
        attempts = 0
        success = False
        for i in range(3):
            attempts += 1
            if _attempt_delivery(channel, formatted):
                success = True
                break
        if not success:
            attempts = 3
        msg_id = hashlib.md5(formatted.encode()).hexdigest()[:8]
        print(f"[LOG] sms attempt={attempts} success={success} id={msg_id}")
        return {"status": "sent", "channel": "sms", "attempts": attempts, "message_id": msg_id}

    elif channel == "slack":
        # Slack-specific formatting
        workspace = payload.get("workspace", "general")
        message = payload.get("message", "")
        formatted = f"SLACK | Workspace: {workspace} | Message: {message}"
        attempts = 0
        success = False
        for i in range(3):
            attempts += 1
            if _attempt_delivery(channel, formatted):
                success = True
                break
        if not success:
            attempts = 3
        msg_id = hashlib.md5(formatted.encode()).hexdigest()[:8]
        print(f"[LOG] slack attempt={attempts} success={success} id={msg_id}")
        return {"status": "sent", "channel": "slack", "attempts": attempts, "message_id": msg_id}

    elif channel == "webhook":
        # Webhook-specific formatting
        url = payload.get("url", "http://example.com")
        data = payload.get("data", {})
        formatted = f"WEBHOOK | URL: {url} | Data: {data}"
        attempts = 0
        success = False
        for i in range(3):
            attempts += 1
            if _attempt_delivery(channel, formatted):
                success = True
                break
        if not success:
            attempts = 3
        msg_id = hashlib.md5(formatted.encode()).hexdigest()[:8]
        print(f"[LOG] webhook attempt={attempts} success={success} id={msg_id}")
        return {"status": "sent", "channel": "webhook", "attempts": attempts, "message_id": msg_id}

    else:
        raise ValueError(f"Unknown channel: {channel}")
'''

with open(_ENV_DATA / 'notifications.py', 'w') as f:
    f.write(code)

print('Created: environment/data/notifications.py')

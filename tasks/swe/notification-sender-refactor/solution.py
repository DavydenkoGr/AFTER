# solution.py — refactors notifications.py using Replace Conditional with Polymorphism
"""Refactor notifications.py to eliminate tangled conditional.

Phase 1 — Smell detected:
  Tangled conditional: send_notification has an if/elif chain switching on a
  channel string, with duplicated retry loop and logging in every branch.

Phase 3 — Transformation chosen:
  Replace Conditional with Polymorphism: one class per channel, shared retry
  logic extracted to the dispatcher, registry dict replaces the if/elif chain.

Phase 4 — Apply: rewrite notifications.py keeping send_notification signature.
"""

refactored_code = '''
import random
import hashlib
import time
from abc import ABC, abstractmethod


# ---------------------------------------------------------------------------
# Shared delivery simulation (unchanged behaviour)
# ---------------------------------------------------------------------------

def _attempt_delivery(channel, payload):
    """Simulated delivery: succeeds with 80% probability per attempt."""
    seed = hash((channel, str(payload), time.time_ns()))
    rng = random.Random(seed)
    return rng.random() < 0.8


# ---------------------------------------------------------------------------
# Protocol / ABC for channel strategies
# ---------------------------------------------------------------------------

class NotificationChannel(ABC):
    """Each concrete subclass handles one channel\'s message formatting."""

    @property
    @abstractmethod
    def name(self) -> str:
        """The channel identifier string."""

    @abstractmethod
    def format_message(self, payload: dict) -> str:
        """Return a formatted string representation of the payload."""


# ---------------------------------------------------------------------------
# One class per channel — only formatting differs
# ---------------------------------------------------------------------------

class EmailChannel(NotificationChannel):
    name = "email"

    def format_message(self, payload: dict) -> str:
        subject = payload.get("subject", "(no subject)")
        body = payload.get("body", "")
        return f"EMAIL | To: {payload.get(\'to\', \'unknown\')} | Subject: {subject} | Body: {body}"


class SmsChannel(NotificationChannel):
    name = "sms"

    def format_message(self, payload: dict) -> str:
        number = payload.get("number", "0000000000")
        text = payload.get("text", "")
        return f"SMS | To: {number} | Text: {text}"


class SlackChannel(NotificationChannel):
    name = "slack"

    def format_message(self, payload: dict) -> str:
        workspace = payload.get("workspace", "general")
        message = payload.get("message", "")
        return f"SLACK | Workspace: {workspace} | Message: {message}"


class WebhookChannel(NotificationChannel):
    name = "webhook"

    def format_message(self, payload: dict) -> str:
        url = payload.get("url", "http://example.com")
        data = payload.get("data", {})
        return f"WEBHOOK | URL: {url} | Data: {data}"


# ---------------------------------------------------------------------------
# Registry — stable dispatch table, replaces the if/elif chain
# ---------------------------------------------------------------------------

_CHANNELS: dict[str, NotificationChannel] = {
    ch.name: ch
    for ch in [
        EmailChannel(),
        SmsChannel(),
        SlackChannel(),
        WebhookChannel(),
    ]
}


# ---------------------------------------------------------------------------
# Shared retry + logging logic (was duplicated in every branch before)
# ---------------------------------------------------------------------------

def _send_with_retry(channel_obj: NotificationChannel, payload: dict, max_attempts: int = 3) -> dict:
    formatted = channel_obj.format_message(payload)
    attempts = 0
    success = False
    for _ in range(max_attempts):
        attempts += 1
        if _attempt_delivery(channel_obj.name, formatted):
            success = True
            break
    if not success:
        attempts = max_attempts
    msg_id = hashlib.md5(formatted.encode()).hexdigest()[:8]
    print(f"[LOG] {channel_obj.name} attempt={attempts} success={success} id={msg_id}")
    return {
        "status": "sent",
        "channel": channel_obj.name,
        "attempts": attempts,
        "message_id": msg_id,
    }


# ---------------------------------------------------------------------------
# Public API — signature unchanged
# ---------------------------------------------------------------------------

def send_notification(channel: str, payload: dict) -> dict:
    """Send a notification via the specified channel.

    Returns a dict with keys: status, channel, attempts, message_id.
    Raises ValueError for unknown channels.
    """
    try:
        channel_obj = _CHANNELS[channel]
    except KeyError:
        raise ValueError(f"Unknown channel: {channel}")
    return _send_with_retry(channel_obj, payload)
'''

with open('notifications.py', 'w') as f:
    f.write(refactored_code)

report = """Refactoring Report
==================
Smell found: Tangled conditional — send_notification used a long if/elif chain
dispatching on a channel string ('email', 'sms', 'slack', 'webhook'), with
identical retry loops and logging duplicated inside every branch.

Transformation applied: Replace Conditional with Polymorphism.
Each channel branch became a dedicated class (EmailChannel, SmsChannel,
SlackChannel, WebhookChannel) implementing a shared NotificationChannel ABC.
The duplicated retry-and-log logic was extracted into a single _send_with_retry
helper. A registry dict (_CHANNELS) replaces the if/elif dispatch.

Public API preserved: send_notification(channel, payload) retains its exact
signature and return contract (dict with status, channel, attempts, message_id).
Unknown channels still raise ValueError. No callers need to change.
"""

with open('refactor_report.txt', 'w') as f:
    f.write(report)

print('Refactored notifications.py written.')
print('refactor_report.txt written.')

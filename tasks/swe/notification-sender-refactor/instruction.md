# Notification Sender Refactoring

You are given a file `environment/data/notifications.py` that contains a `send_notification(channel, payload)` function. This function uses a long `if/elif` chain to dispatch to different notification channels (`'email'`, `'sms'`, `'slack'`, `'webhook'`). Each branch contains duplicated retry logic and logging, making the code hard to extend.

## Your Task

Refactor `environment/data/notifications.py` so that:

1. The public function `send_notification(channel, payload)` **keeps exactly the same signature** and returns the same values as before.
2. The branching logic is replaced with a registry-based dispatch (a dictionary mapping channel names to handler objects).
3. Each channel's behavior lives in its own class with a `send(payload)` method.
4. Retry logic and logging that was duplicated across branches is now shared in one place (not repeated per class).
5. An unknown channel still raises a `ValueError` with the channel name.

## Input

The file `environment/data/notifications.py` is provided. It exports:
- `send_notification(channel: str, payload: dict) -> dict`

The function returns a dict with at least:
- `"status"`: `"sent"` on success
- `"channel"`: the channel name used
- `"attempts"`: number of attempts made (1 on first-try success, up to 3 on retries)
- `"message_id"`: a string identifier for the sent message

The function raises `ValueError` for unknown channels.

## Output

Write the refactored module as `notifications.py`. The module must still export `send_notification` with the same signature and observable return contract described above.

Also write a file `refactor_report.txt` containing a brief description (3–10 lines) of:
- What smell was found
- What transformation was applied
- How the public API was preserved

## Constraints

- `send_notification` must remain the public entry point with signature `(channel: str, payload: dict) -> dict`.
- All four channels (`email`, `sms`, `slack`, `webhook`) must still work correctly.
- Unknown channels must raise `ValueError`.
- Retry behaviour: each channel attempts delivery up to 3 times before giving up; on success the `attempts` count reflects how many tries were needed.
- The `refactor_report.txt` must be non-empty and at least 3 lines long.

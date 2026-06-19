#!/usr/bin/env python3
"""v3 data generator.

If this task ships real input fixtures, they are written below before the
guard block. Self-generating tasks have no LLM body — the guard then
writes a sentinel marker so environment/data/ is non-empty for
validate_task.sh.
"""

import json
from pathlib import Path

# Create the data directory using absolute path
data_dir = Path(__file__).resolve().parent / 'environment' / 'data'
data_dir.mkdir(parents=True, exist_ok=True)

# Generate test JSONL file with mixed valid and invalid records
test_messages = [
    {"role": "user", "content": "Hello, how are you?", "id": 1},
    {"role": "assistant", "content": "I'm doing well, thank you!", "id": 2},
    {"role": "system", "content": "You are a helpful assistant.", "id": 3},
    {"role": "user", "content": "What is 2+2?"},
    {"role": "assistant", "content": "2+2 equals 4."},
    # Invalid: role not in enum
    {"role": "moderator", "content": "This is invalid", "id": 6},
    # Invalid: missing role
    {"content": "No role here", "id": 7},
    # Invalid: empty content
    {"role": "user", "content": "", "id": 8},
    # Invalid: content is not a string
    {"role": "user", "content": 123, "id": 9},
    # Invalid: role is not a string
    {"role": ["user"], "content": "Bad role type", "id": 10},
    # Invalid: missing content
    {"role": "assistant", "id": 11},
    # Valid: with extra metadata
    {"role": "user", "content": "Extra fields ok", "id": 12, "metadata": {"source": "test"}},
    # Invalid: malformed JSON (will be added as raw string)
]

# Write valid records as JSON lines
with open(data_dir / 'messages.jsonl', 'w') as f:
    for i, msg in enumerate(test_messages):
        if i < len(test_messages) - 1:  # All but last are valid JSON objects
            f.write(json.dumps(msg, ensure_ascii=False) + '\n')
    # Add a malformed JSON line at the end
    f.write('{"role": "user", "content": "unclosed string}\n')

print(f"Created {data_dir / 'messages.jsonl'} with {len(test_messages) + 1} lines (13 total)")


# === v3 guard: ensure environment/data/ is non-empty ===
from pathlib import Path as _SBPath
_sb_data_dir = _SBPath(__file__).parent / "environment" / "data"
_sb_data_dir.mkdir(parents=True, exist_ok=True)
if not any(_sb_data_dir.iterdir()):
    (_sb_data_dir / "_self_generating.md").write_text(
        "# Self-generating task\n\n"
        "solution.py creates inputs at runtime.\n"
    )

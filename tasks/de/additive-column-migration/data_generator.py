#!/usr/bin/env python3
"""Generate events.db with pre-seeded events table."""
import duckdb
import random
from datetime import datetime, timedelta
from pathlib import Path

# Ensure environment/data/ exists
_ENV_DATA = Path("environment/data")
_ENV_DATA.mkdir(parents=True, exist_ok=True)

random.seed(42)

# Write directly to environment/data/events.db
db_path = _ENV_DATA / "events.db"
con = duckdb.connect(str(db_path))

con.execute('DROP TABLE IF EXISTS events')
con.execute('''
    CREATE TABLE events (
        event_id   INTEGER PRIMARY KEY,
        user_id    INTEGER NOT NULL,
        event_type VARCHAR(32) NOT NULL,
        created_at TIMESTAMP NOT NULL
    )
''')

event_types = ['click', 'view', 'purchase', 'signup', 'logout']
base_time = datetime(2024, 1, 1, 0, 0, 0)

rows = []
for i in range(1, 251):
    user_id = random.randint(1, 50)
    event_type = random.choice(event_types)
    created_at = base_time + timedelta(hours=random.randint(0, 8760))
    rows.append((i, user_id, event_type, created_at))

con.executemany('INSERT INTO events VALUES (?, ?, ?, ?)', rows)
con.close()

print(f'Created: {db_path} with 250 rows in events table')

#!/usr/bin/env python3
"""Generate scores.db for the leaderboard query task."""
import sqlite3
import random
from pathlib import Path

random.seed(42)

players = [
    "Alice", "Bob", "Carol", "Dave", "Eve",
    "Frank", "Grace", "Heidi", "Ivan", "Judy",
    "Karl", "Laura", "Mallory", "Niaj", "Olivia"
]

categories = ["Action", "Puzzle", "Sports", "Racing", "RPG"]

rows = []
for category in categories:
    # Generate between 5 and 8 score entries per category
    n_entries = random.randint(5, 8)
    for _ in range(n_entries):
        player = random.choice(players)
        score = random.randint(100, 9999)
        rows.append((player, category, score))

# Add some deliberate ties within a category
rows.append(("Alice", "Action", rows[0][2]))  # tie with first Action score
rows.append(("Bob", "Puzzle", 5000))
rows.append(("Carol", "Puzzle", 5000))  # tie in Puzzle

# Ensure environment/data/ exists
data_dir = Path("environment/data")
data_dir.mkdir(parents=True, exist_ok=True)

db_path = data_dir / "scores.db"
con = sqlite3.connect(str(db_path))
con.execute("DROP TABLE IF EXISTS scores")
con.execute("""
    CREATE TABLE scores (
        id       INTEGER PRIMARY KEY AUTOINCREMENT,
        player   TEXT NOT NULL,
        category TEXT NOT NULL,
        score    INTEGER NOT NULL
    )
""")
con.executemany("INSERT INTO scores (player, category, score) VALUES (?, ?, ?)", rows)
con.commit()
con.close()

print(f"Created scores.db with {len(rows)} rows across {len(categories)} categories")

#!/usr/bin/env python3
import json
import random
from pathlib import Path

random.seed(42)

# Create environment/data/ if missing
data_dir = Path("environment/data")
data_dir.mkdir(parents=True, exist_ok=True)

records = [
    # Valid records
    {"user_id": 101, "age": 25, "role": "admin",     "email": "alice@example.com"},
    {"user_id": 102, "age": 34, "role": "user",      "email": "bob@example.com"},
    {"user_id": 103, "age": 18, "role": "moderator", "email": "carol@example.com"},
    {"user_id": 104, "age": 120,"role": "user",      "email": "dave@example.com"},
    # Age violations
    {"user_id": 105, "age": 17, "role": "user",      "email": "eve@example.com"},
    {"user_id": 106, "age": 121,"role": "admin",     "email": "frank@example.com"},
    # Role violation
    {"user_id": 107, "age": 22, "role": "superuser", "email": "grace@example.com"},
    # Email violation (null)
    {"user_id": 108, "age": 28, "role": "user",      "email": None},
    # user_id not positive
    {"user_id": -1,  "age": 30, "role": "user",      "email": "henry@example.com"},
    # Duplicate user_id (first occurrence is 101)
    {"user_id": 101, "age": 45, "role": "moderator", "email": "ivan@example.com"},
    # Multiple violations: bad age + bad role
    {"user_id": 109, "age": 10, "role": "hacker",    "email": "judy@example.com"},
    # Valid
    {"user_id": 110, "age": 55, "role": "user",      "email": "kate@example.com"},
    # user_id zero (not positive)
    {"user_id": 0,   "age": 40, "role": "admin",     "email": "leo@example.com"},
    # Another duplicate
    {"user_id": 102, "age": 29, "role": "user",      "email": "mia@example.com"},
    # Valid
    {"user_id": 111, "age": 67, "role": "moderator", "email": "ned@example.com"},
]

with open("environment/data/registrations.json", "w") as f:
    json.dump(records, f, indent=2)

print("Created: environment/data/registrations.json")

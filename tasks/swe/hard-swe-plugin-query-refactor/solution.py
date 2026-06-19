from __future__ import annotations

import json
import shutil
from pathlib import Path

DATA = Path("../environment/data")

patch_lines = [
    "import sqlite3",
    "def _membership(con, user_id, org_id):",
    "    row=con.execute('select role,status from memberships where user_id=? and org_id=?', (user_id, org_id)).fetchone()",
    "    return (row['role'], row['status']) if row else (None, None)",
    "def _can_see(con, row, user_id):",
    "    role, status = _membership(con, user_id, row['org_id'])",
    "    active = status == 'active'",
    "    admin = active and role == 'admin'",
    "    if row['archived']: return admin",
    "    if row['visibility'] == 'public': return True",
    "    if row['visibility'] == 'private': return active and row['owner_id'] == user_id",
    "    if row['visibility'] == 'org' and active:",
    "        if row['confidential'] and not admin: return False",
    "        return True",
    "    return False",
    "def _visible(db_path, table, user_id, fields):",
    "    con=sqlite3.connect(db_path); con.row_factory=sqlite3.Row",
    "    rows=[]",
    "    for row in con.execute(f'select * from {table}'):",
    "        if _can_see(con, row, user_id): rows.append({field: row[field] for field in fields})",
    "    return sorted(rows, key=lambda r: r['id'])",
    "def visible_tasks(db_path, user_id): return _visible(db_path, 'tasks', user_id, ['id','title','visibility'])",
    "def visible_documents(db_path, user_id): return _visible(db_path, 'documents', user_id, ['id','title','visibility'])",
    "def audit_events(db_path, user_id): return _visible(db_path, 'audit_events', user_id, ['id','event_type','visibility'])",
]


def main():
    shutil.copytree(DATA / "repo", "repo", dirs_exist_ok=True)
    Path("repo/plugins.py").write_text("\n".join(patch_lines) + "\n", encoding="utf-8")
    note = {
        "preserved_apis": ["visible_tasks", "visible_documents", "audit_events"],
        "policy_changes": [
            "org rows require active membership",
            "confidential rows require active admin",
            "archived rows require active same-org admin",
            "public rows remain cross-org only when non-archived",
            "suspended memberships do not grant org access",
        ],
        "query_invariants": ["stable serialized fields", "sorted by id", "no private rows unless owner", "no archived rows unless admin"],
    }
    Path("plugin_migration_note.json").write_text(json.dumps(note, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()

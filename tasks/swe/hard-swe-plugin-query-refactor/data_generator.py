from __future__ import annotations

import json
import shutil
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "environment" / "data"

plugin_lines = [
    "import sqlite3",
    "def visible_tasks(db_path, user_id):",
    "    con=sqlite3.connect(db_path); con.row_factory=sqlite3.Row",
    "    return [dict(r) for r in con.execute(\"select id,title,visibility from tasks where owner_id=? or visibility='public'\", (user_id,))]",
    "def visible_documents(db_path, user_id):",
    "    con=sqlite3.connect(db_path); con.row_factory=sqlite3.Row",
    "    return [dict(r) for r in con.execute(\"select id,title,visibility from documents where owner_id=?\", (user_id,))]",
    "def audit_events(db_path, user_id):",
    "    con=sqlite3.connect(db_path); con.row_factory=sqlite3.Row",
    "    return [dict(r) for r in con.execute(\"select id,event_type,visibility from audit_events where visibility!='private'\")]",
]


def main():
    if DATA.exists():
        shutil.rmtree(DATA)
    (DATA / "repo").mkdir(parents=True)
    (DATA / "repo" / "plugins.py").write_text("\n".join(plugin_lines) + "\n", encoding="utf-8")
    con = sqlite3.connect(DATA / "sample_workspace.sqlite")
    con.executescript(
        """
        create table memberships(user_id text, org_id text, role text, status text);
        create table tasks(id text, org_id text, owner_id text, title text, visibility text, confidential int, archived int);
        create table documents(id text, org_id text, owner_id text, title text, visibility text, confidential int, archived int);
        create table audit_events(id text, org_id text, owner_id text, event_type text, visibility text, confidential int, archived int);
        """
    )
    con.executemany(
        "insert into memberships values(?,?,?,?)",
        [
            ("u_admin", "org_a", "admin", "active"),
            ("u_viewer", "org_a", "viewer", "active"),
            ("u_suspended", "org_a", "viewer", "suspended"),
            ("u_ext", "org_b", "viewer", "active"),
        ],
    )
    con.executemany(
        "insert into tasks values(?,?,?,?,?,?,?)",
        [
            ("T1", "org_a", "u_admin", "Public roadmap", "public", 0, 0),
            ("T2", "org_a", "u_admin", "Confidential launch", "org", 1, 0),
            ("T3", "org_a", "u_viewer", "Viewer draft", "private", 0, 0),
            ("T4", "org_b", "u_ext", "Other org public", "public", 0, 0),
            ("T5", "org_a", "u_admin", "Archived announcement", "public", 0, 1),
            ("T6", "org_a", "u_viewer", "Archived org plan", "org", 0, 1),
        ],
    )
    con.executemany(
        "insert into documents values(?,?,?,?,?,?,?)",
        [
            ("D1", "org_a", "u_admin", "Public handbook", "public", 0, 0),
            ("D2", "org_a", "u_admin", "Audit design", "org", 0, 0),
            ("D3", "org_a", "u_viewer", "Salary plan", "org", 1, 0),
            ("D4", "org_a", "u_admin", "Admin private draft", "private", 0, 0),
            ("D5", "org_a", "u_admin", "Archived handbook", "public", 0, 1),
        ],
    )
    con.executemany(
        "insert into audit_events values(?,?,?,?,?,?,?)",
        [
            ("A1", "org_a", "u_admin", "login", "public", 0, 0),
            ("A2", "org_a", "u_admin", "export", "org", 0, 0),
            ("A3", "org_a", "u_viewer", "salary_view", "org", 1, 0),
            ("A4", "org_a", "u_admin", "archive_restore", "org", 0, 1),
        ],
    )
    con.commit()
    con.close()
    (DATA / "policy_update.md").write_text(
        "\n".join(
            [
                "# Visibility policy update",
                "",
                "## Row-visibility rules (apply uniformly to tasks, documents, audit_events)",
                "- Users see non-archived public rows in any org.",
                "- Active org members see non-confidential, non-archived org rows in their org.",
                "- Owners see their own non-archived private rows.",
                "- Confidential rows require active admin role in the same org.",
                "- Archived rows require active admin role in the same org, even when marked public.",
                "- Suspended memberships do not grant org, confidential, private, or archived access.",
                "",
                "## Public API contract",
                "Public APIs `visible_tasks(db, user_id)`, `visible_documents(db, user_id)`,",
                "and `audit_events(db, user_id)` must:",
                "- Keep their return shape (list of dicts, sorted by `id`).",
                "- All three take a `user_id` and apply the same row-visibility rules to",
                "  their respective table. In particular, `audit_events(db, user_id)` is no",
                "  longer a global feed: it must consult `user_id` and filter rows by the",
                "  same policy as tasks and documents.",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    truth = {
        "u_viewer": {"tasks": ["T1", "T3", "T4"], "documents": ["D1", "D2"], "events": ["A1", "A2"]},
        "u_admin": {"tasks": ["T1", "T2", "T4", "T5", "T6"], "documents": ["D1", "D2", "D3", "D4", "D5"], "events": ["A1", "A2", "A3", "A4"]},
        "u_ext": {"tasks": ["T1", "T4"], "documents": ["D1"], "events": ["A1"]},
        "u_suspended": {"tasks": ["T1", "T4"], "documents": ["D1"], "events": ["A1"]},
    }
    (ROOT / "tests").mkdir(exist_ok=True)
    (ROOT / "tests" / ".ground_truth.json").write_text(json.dumps(truth, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()

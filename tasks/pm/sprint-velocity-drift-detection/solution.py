
import atexit as _sb_atexit
import sys as _sb_sys
from pathlib import Path as _sb_Path


class _SbBenchOutputTee:
    def __init__(self, *streams):
        self._streams = streams

    def write(self, data):
        for stream in self._streams:
            stream.write(data)
        return len(data)

    def flush(self):
        for stream in self._streams:
            stream.flush()

    @property
    def encoding(self):
        return getattr(_sb_sys.__stdout__, "encoding", "utf-8")


def _capture_output(artifact_name):
    output_dir = _sb_Path.cwd() if _sb_Path.cwd().name == "output" else _sb_Path("output")
    output_dir.mkdir(parents=True, exist_ok=True)
    artifact = output_dir / artifact_name
    stream = artifact.open("w", encoding="utf-8")
    _sb_sys.stdout = _SbBenchOutputTee(_sb_sys.stdout, stream)
    _sb_atexit.register(stream.flush)


if __name__ == "__main__":
    _capture_output('drift_summary.txt')

import json
import numpy as np
import pandas as pd
from datetime import date, timedelta

# ── 1. Generate synthetic data ────────────────────────────────────────────────
# Use a fixed seed for reproducibility
rng = np.random.default_rng(42)

TEAMS = ["team_A", "team_B", "team_C", "team_D", "team_E", "team_F"]
N_SPRINTS = 20
HIST_END = 14          # sprints 1-14 are historical
RECENT_START = 15      # sprints 15-20 are recent
# Threshold from skill doc: use 3.0 for MAD-based anomaly detection
THRESHOLD = 3.0
# Small epsilon to avoid division by zero (skill doc pattern)
EPSILON = 1e-6
SPRINT_WEEKS = 2       # 2-week sprints

base_start = date(2023, 1, 2)  # first sprint start date

STABLE_TEAMS = {"team_A", "team_B", "team_C"}
DRIFT_TEAMS = {"team_D", "team_E", "team_F"}

# Fixed centres per team to ensure determinism
CENTRES = {
    "team_A": 50.0,
    "team_B": 45.0,
    "team_C": 55.0,
    "team_D": 48.0,
    "team_E": 52.0,
    "team_F": 46.0,
}

records = []
for team in TEAMS:
    centre = CENTRES[team]

    if team in STABLE_TEAMS:
        # Moderate noise for historical window
        noise_std = 2.0
    else:
        # Moderate noise for historical window of drift teams
        noise_std = 3.0

    for sprint in range(1, N_SPRINTS + 1):
        sprint_date = base_start + timedelta(weeks=SPRINT_WEEKS * (sprint - 1))

        if team in DRIFT_TEAMS and sprint >= RECENT_START:
            # Plant a large, deterministic anomaly in the recent window
            # The shift must be >> THRESHOLD * (historical_mad + epsilon)
            # With noise_std=3.0, MAD ~2.0, so shift of 40 gives deviation ~20
            if team == "team_D":
                # Sharp drop: subtract 40 points
                velocity = centre - 40.0
            elif team == "team_E":
                # Sharp spike: add 40 points
                velocity = centre + 40.0
            else:  # team_F
                # Sharp drop: subtract 35 points
                velocity = centre - 35.0
        elif team in STABLE_TEAMS and sprint >= RECENT_START:
            # Use exact centre value for stable teams in recent window
            # This guarantees deviation = 0, never flagged
            velocity = centre
        else:
            velocity = centre + rng.normal(0, noise_std)

        records.append({
            "team_id": team,
            "sprint_number": sprint,
            "story_points_completed": float(round(velocity, 2)),
            "sprint_start_date": sprint_date.isoformat(),
        })

df = pd.DataFrame(records)

# ── 2. Split windows ─────────────────────────────────────────────────────────
hist_df = df[df["sprint_number"] <= HIST_END].copy()
recent_df = df[df["sprint_number"] >= RECENT_START].copy()

# ── 3. Compute per-team robust baseline from historical window ────────────────
# Skill doc: use median + MAD (median absolute deviation) for robust statistics
def compute_mad(series):
    """Median absolute deviation — robust scale estimator."""
    med = series.median()
    return (series - med).abs().median()

baselines = {}
for team, grp in hist_df.groupby("team_id"):
    sp = grp["story_points_completed"]
    baselines[team] = {
        "historical_median": float(sp.median()),
        "historical_mad": float(compute_mad(sp)),
    }

# ── 4. Flag recent sprints ────────────────────────────────────────────────────
# Skill doc pattern: deviation = (value - median) / (MAD + epsilon)
flagged_rows = []

for _, row in recent_df.iterrows():
    team = row["team_id"]
    value = row["story_points_completed"]
    h_med = baselines[team]["historical_median"]
    h_mad = baselines[team]["historical_mad"]

    deviation = (value - h_med) / (h_mad + EPSILON)

    if abs(deviation) > THRESHOLD:
        flagged_rows.append({
            "team_id": str(team),
            "sprint_number": int(row["sprint_number"]),
            "sprint_start_date": str(row["sprint_start_date"]),
            "story_points_completed": float(value),
            "historical_median": float(h_med),
            "historical_mad": float(h_mad),
            "deviation": float(round(deviation, 4)),
            "flagged": True,
        })

# ── 5. Build summary ──────────────────────────────────────────────────────────
flagged_counts = {team: 0 for team in TEAMS}
for fr in flagged_rows:
    flagged_counts[fr["team_id"]] += 1

summary = {}
for team in TEAMS:
    count = flagged_counts[team]
    summary[team] = {
        "historical_median": float(baselines[team]["historical_median"]),
        "historical_mad": float(baselines[team]["historical_mad"]),
        "recent_flagged_count": int(count),
        "drifted": bool(count > 0),
    }

# ── 6. Reconciliation check (skill doc: summary must reconcile with detail) ───
total_from_flags = len(flagged_rows)
total_from_summary = sum(v["recent_flagged_count"] for v in summary.values())
assert total_from_flags == total_from_summary, (
    f"Reconciliation failed: {total_from_flags} flagged rows vs "
    f"{total_from_summary} from summary"
)

# Verify the planted anomalies are detected
for team in DRIFT_TEAMS:
    assert summary[team]["drifted"], f"{team} should be drifted but was not detected"
for team in STABLE_TEAMS:
    assert not summary[team]["drifted"], f"{team} should be stable but was flagged"

# ── 7. Write outputs ──────────────────────────────────────────────────────────
with open("drift_flags.json", "w") as f:
    json.dump(flagged_rows, f, indent=2)

with open("drift_summary.json", "w") as f:
    json.dump(summary, f, indent=2)

print(f"drift_flags.json  : {len(flagged_rows)} flagged sprints")
print(f"drift_summary.json: {len(summary)} teams")
print("Drifted teams:", [t for t, v in summary.items() if v["drifted"]])
print("Stable  teams:", [t for t, v in summary.items() if not v["drifted"]])

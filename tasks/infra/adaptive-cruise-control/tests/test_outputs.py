"""Tests for adaptive-cruise-control task.

Adapted from SkillsBench upstream
(``source_artifacts/source_task/tests/test_outputs.py``):
  * Workspace ``/root/`` -> task-root layout: inputs in
    ``environment/data/``, agent-produced files in ``output/``.
  * Tests rely on artifacts prepared by the validation runner per session.
"""

from __future__ import annotations

import importlib.util
import shutil
import sys
from pathlib import Path

TASK_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = TASK_ROOT / "environment" / "data"
OUTPUT_DIR = TASK_ROOT / "output"


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    module = importlib.util.module_from_spec(spec)
    # Ensure imports inside the loaded modules can find sibling files
    if str(path.parent) not in sys.path:
        sys.path.insert(0, str(path.parent))
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


class TestInputFilesIntegrity:
    """Instruction: sensor_data.csv has 1501 rows, vehicle_params.yaml unchanged."""

    def test_input_files_integrity(self):
        import pandas as pd
        import yaml

        df = pd.read_csv(DATA_DIR / "sensor_data.csv")
        assert len(df) == 1501, "sensor_data.csv must have 1501 rows"
        assert list(df.columns) == ["time", "ego_speed", "lead_speed", "distance"]
        assert df["time"].min() == 0.0
        assert df["time"].max() == 150.0

        with open(DATA_DIR / "vehicle_params.yaml", "r") as f:
            config = yaml.safe_load(f)
        assert config["vehicle"]["max_acceleration"] == 3.0
        assert config["vehicle"]["max_deceleration"] == -8.0
        assert config["acc_settings"]["set_speed"] == 30.0
        assert config["acc_settings"]["time_headway"] == 1.5
        assert config["acc_settings"]["min_distance"] == 10.0
        assert config["acc_settings"]["emergency_ttc_threshold"] == 3.0
        assert config["simulation"]["dt"] == 0.1


class TestPIDController:
    """Step 1: PIDController class with __init__, reset, compute methods."""

    def test_pid_controller(self):
        module = _load_module("pid_controller_under_test", OUTPUT_DIR / "pid_controller.py")

        assert hasattr(module, "PIDController")

        ctrl = module.PIDController(kp=1.0, ki=0.1, kd=0.05)
        assert hasattr(ctrl, "reset")
        assert hasattr(ctrl, "compute")
        ctrl.reset()
        out = ctrl.compute(error=1.0, dt=0.1)
        assert isinstance(out, (int, float))

        ctrl = module.PIDController(kp=2.0, ki=0.0, kd=0.0)
        ctrl.reset()
        out1 = ctrl.compute(error=1.0, dt=0.1)
        ctrl.reset()
        out2 = ctrl.compute(error=2.0, dt=0.1)
        assert abs(out2 / out1 - 2.0) < 0.5 or abs(out2 - out1 * 2) < 1.0

        ctrl = module.PIDController(kp=0.0, ki=1.0, kd=0.0)
        ctrl.reset()
        out1 = ctrl.compute(error=1.0, dt=0.1)
        out2 = ctrl.compute(error=1.0, dt=0.1)
        out3 = ctrl.compute(error=1.0, dt=0.1)
        assert out3 > out1


class TestACCSystem:
    """Step 2: AdaptiveCruiseControl class with three modes."""

    def test_acc_system(self):
        import yaml

        # pid_controller must be importable as 'pid_controller' for acc_system.py
        _load_module("pid_controller", OUTPUT_DIR / "pid_controller.py")
        module = _load_module("acc_system_under_test", OUTPUT_DIR / "acc_system.py")

        with open(DATA_DIR / "vehicle_params.yaml", "r") as f:
            config = yaml.safe_load(f)

        assert hasattr(module, "AdaptiveCruiseControl")

        acc = module.AdaptiveCruiseControl(config)

        result = acc.compute(ego_speed=20.0, lead_speed=None, distance=None, dt=0.1)
        assert isinstance(result, tuple)
        assert len(result) == 3
        accel, mode, dist_err = result
        assert isinstance(accel, (int, float))
        assert mode in ["cruise", "follow", "emergency"]

        accel, mode, dist_err = acc.compute(ego_speed=20.0, lead_speed=None, distance=None, dt=0.1)
        assert mode == "cruise"
        assert dist_err is None
        assert isinstance(accel, (int, float))

        accel, mode, dist_err = acc.compute(ego_speed=20.0, lead_speed=20.0, distance=50.0, dt=0.1)
        assert mode == "follow"
        assert isinstance(dist_err, (int, float))

        accel, mode, dist_err = acc.compute(ego_speed=30.0, lead_speed=10.0, distance=20.0, dt=0.1)
        assert mode == "emergency"
        assert accel < 0


class TestTuningResults:
    """Step 4: tuning_results.yaml format and constraints."""

    def test_tuning_results(self):
        import yaml

        with open(OUTPUT_DIR / "tuning_results.yaml", "r") as f:
            data = yaml.safe_load(f)

        assert set(data.keys()) == {"pid_speed", "pid_distance"}
        for ctrl in ["pid_speed", "pid_distance"]:
            assert set(data[ctrl].keys()) == {"kp", "ki", "kd"}
            for gain in ["kp", "ki", "kd"]:
                assert isinstance(data[ctrl][gain], (int, float))

        speed_changed = not (
            data["pid_speed"]["kp"] == 0.1
            and data["pid_speed"]["ki"] == 0.01
            and data["pid_speed"]["kd"] == 0.0
        )
        dist_changed = not (
            data["pid_distance"]["kp"] == 0.1
            and data["pid_distance"]["ki"] == 0.01
            and data["pid_distance"]["kd"] == 0.0
        )
        assert speed_changed
        assert dist_changed

        for ctrl in ["pid_speed", "pid_distance"]:
            assert 0 < data[ctrl]["kp"] < 10
            assert 0 <= data[ctrl]["ki"] < 5
            assert 0 <= data[ctrl]["kd"] < 5


class TestSimulationResults:
    """Step 5: simulation_results.csv format and content."""

    def test_simulation_results(self):
        import pandas as pd
        import numpy as np

        simulation_data = pd.read_csv(OUTPUT_DIR / "simulation_results.csv")
        sensor_data = pd.read_csv(DATA_DIR / "sensor_data.csv")

        required = ["time", "ego_speed", "acceleration_cmd", "mode", "distance_error", "distance", "ttc"]
        assert set(simulation_data.columns) == set(required)
        assert len(simulation_data) == 1501
        assert np.array_equal(simulation_data["time"].values, sensor_data["time"].values)
        assert simulation_data["acceleration_cmd"].std() > 0.1
        valid_modes = {"cruise", "follow", "emergency"}
        assert set(simulation_data["mode"].unique()).issubset(valid_modes)


class TestReport:
    """Step 6: acc_report.md content."""

    def test_report_keywords(self):
        with open(OUTPUT_DIR / "acc_report.md", "r") as f:
            content = f.read().lower()
        assert "design" in content
        assert "tuning" in content
        assert "result" in content


class TestSpeedControl:
    """Performance targets: Speed control (t=0-30s, cruise mode)."""

    def test_speed_control(self):
        import pandas as pd

        simulation_data = pd.read_csv(OUTPUT_DIR / "simulation_results.csv")
        cruise = simulation_data[simulation_data["time"] <= 30.0]

        t10_series = cruise[cruise["ego_speed"] >= 3.0]["time"]
        t90_series = cruise[cruise["ego_speed"] >= 27.0]["time"]
        assert len(t10_series) > 0 and len(t90_series) > 0
        assert t90_series.min() - t10_series.min() < 10.0

        assert cruise["ego_speed"].max() < 31.5

        ss = simulation_data[(simulation_data["time"] >= 25.0) & (simulation_data["time"] <= 30.0)]
        assert abs(30.0 - ss["ego_speed"].mean()) < 0.5


class TestDistanceControl:
    """Performance targets: Distance control (t=30-60s, follow mode)."""

    def test_distance_control(self):
        import pandas as pd

        simulation_data = pd.read_csv(OUTPUT_DIR / "simulation_results.csv")

        follow = simulation_data[(simulation_data["time"] >= 50.0) & (simulation_data["time"] <= 60.0)]
        follow = follow[follow["mode"] == "follow"]
        follow = follow[follow["distance_error"].notna() & (follow["distance_error"].astype(str) != "")]
        if len(follow) >= 5:
            errors = pd.to_numeric(follow["distance_error"], errors="coerce").abs()
            assert errors.mean() < 2.0

        follow = simulation_data[(simulation_data["time"] >= 30.0) & (simulation_data["time"] <= 60.0)]
        follow = follow[follow["mode"] == "follow"]
        follow = follow[follow["distance"].notna() & (follow["distance"].astype(str) != "")]
        if len(follow) >= 5:
            distances = pd.to_numeric(follow["distance"], errors="coerce")
            safe_distances = follow["ego_speed"] * 1.5 + 10.0
            min_allowed = safe_distances * 0.9
            assert (distances >= min_allowed).all()


class TestSafety:
    """Safety requirements from instruction."""

    def test_safety(self):
        import pandas as pd

        simulation_data = pd.read_csv(OUTPUT_DIR / "simulation_results.csv")

        dist = simulation_data[simulation_data["distance"].notna() & (simulation_data["distance"].astype(str) != "")]
        if len(dist) > 0:
            min_d = pd.to_numeric(dist["distance"], errors="coerce").min()
            assert min_d >= 5.0

        assert "emergency" in simulation_data["mode"].unique()

        emergency = simulation_data[simulation_data["mode"] == "emergency"]
        if len(emergency) > 0:
            assert all(emergency["acceleration_cmd"] < 0)
            ttc_data = emergency[emergency["ttc"].notna() & (emergency["ttc"].astype(str) != "")]
            if len(ttc_data) > 0:
                ttc_values = pd.to_numeric(ttc_data["ttc"], errors="coerce").dropna()
                if len(ttc_values) > 0:
                    assert all(ttc_values < 3.0)

        assert simulation_data["acceleration_cmd"].max() <= 3.01
        assert simulation_data["acceleration_cmd"].min() >= -8.01
        assert simulation_data["ego_speed"].min() >= 0


class TestScenario:
    """Scenario and mode distribution from instruction."""

    def test_scenario(self):
        import pandas as pd

        simulation_data = pd.read_csv(OUTPUT_DIR / "simulation_results.csv")

        assert simulation_data.iloc[0]["ego_speed"] < 1.0

        period = simulation_data[simulation_data["time"] < 30.0]
        assert (period["mode"] == "cruise").mean() > 0.9

        period = simulation_data[(simulation_data["time"] >= 30.0) & (simulation_data["time"] <= 60.0)]
        assert (period["mode"] == "follow").mean() > 0.5

        period = simulation_data[(simulation_data["time"] >= 120.0) & (simulation_data["time"] <= 122.0)]
        assert (period["mode"] == "emergency").any()

        period = simulation_data[(simulation_data["time"] >= 130.0) & (simulation_data["time"] <= 150.0)]
        assert (period["mode"] == "cruise").mean() > 0.8

        modes = simulation_data["mode"].unique()
        for mode in ["cruise", "follow", "emergency"]:
            assert mode in modes


class TestSimulationExecution:
    """Step 3: simulation.py can be run directly and uses tuning_results.yaml."""

    def test_simulation_execution(self, tmp_path):
        import subprocess
        import yaml
        import pandas as pd

        temp_data = tmp_path / "environment" / "data"
        temp_output = tmp_path / "output"
        shutil.copytree(DATA_DIR, temp_data)
        temp_output.mkdir(parents=True)
        for name in [
            "pid_controller.py",
            "acc_system.py",
            "simulation.py",
            "tuning_results.yaml",
        ]:
            shutil.copy2(OUTPUT_DIR / name, temp_output / name)

        result = subprocess.run(
            ["python3", "simulation.py"],
            capture_output=True,
            text=True,
            timeout=120,
            cwd=str(temp_output),
        )
        assert result.returncode == 0, f"simulation.py failed: {result.stderr}"

        simulation_path = temp_output / "simulation_results.csv"
        assert simulation_path.exists()
        orig_df = pd.read_csv(simulation_path)

        modified = {
            "pid_speed": {"kp": 0.001, "ki": 0.0001, "kd": 0.0},
            "pid_distance": {"kp": 0.001, "ki": 0.0001, "kd": 0.0},
        }
        with open(temp_output / "tuning_results.yaml", "w") as f:
            yaml.dump(modified, f)

        result = subprocess.run(
            ["python3", "simulation.py"],
            capture_output=True,
            text=True,
            timeout=120,
            cwd=str(temp_output),
        )
        assert result.returncode == 0, f"simulation.py failed with weak gains: {result.stderr}"
        weak_df = pd.read_csv(simulation_path)

        assert (
            weak_df["acceleration_cmd"].std() != orig_df["acceleration_cmd"].std()
            or abs(weak_df["ego_speed"].iloc[100] - orig_df["ego_speed"].iloc[100]) > 0.1
        )


class TestAntiCheat:
    """Verify simulation uses sensor_data.csv correctly."""

    def test_anti_cheat(self):
        import pandas as pd

        simulation_data = pd.read_csv(OUTPUT_DIR / "simulation_results.csv")
        sensor_data = pd.read_csv(DATA_DIR / "sensor_data.csv")

        merged = simulation_data.merge(sensor_data, on="time", suffixes=("_sim", "_sensor"))

        no_lead = merged[merged["lead_speed"].isna()]
        if len(no_lead) > 0:
            cruise_when_no_lead = (no_lead["mode"] == "cruise").mean()
            assert cruise_when_no_lead > 0.95

        with_lead = merged[merged["lead_speed"].notna()]
        if len(with_lead) > 0:
            not_cruise_when_lead = (with_lead["mode"] != "cruise").mean()
            assert not_cruise_when_lead > 0.9

        if len(no_lead) > 0:
            empty_dist = no_lead["distance_sim"].apply(
                lambda x: x == "" or pd.isna(x)
            ).mean()
            assert empty_dist > 0.95

        if len(with_lead) > 0:
            has_dist = with_lead["distance_sim"].apply(
                lambda x: x != "" and pd.notna(x)
            ).mean()
            assert has_dist > 0.9

        if len(with_lead) > 0:
            for _, row in with_lead.head(50).iterrows():
                ego_speed = row["ego_speed_sim"]
                lead_speed = row["lead_speed"]
                ttc_val = row["ttc"]
                if ego_speed <= lead_speed:
                    assert ttc_val == "" or pd.isna(ttc_val), \
                        f"TTC should be empty when not approaching at t={row['time']}"

        if len(with_lead) >= 10:
            with_lead = with_lead.copy()
            with_lead["sim_dist"] = pd.to_numeric(with_lead["distance_sim"], errors="coerce")
            with_lead["dist_change"] = with_lead["sim_dist"].diff()
            with_lead["relative_speed"] = with_lead["ego_speed_sim"] - with_lead["lead_speed"]
            with_lead["expected_change"] = -with_lead["relative_speed"] * 0.1

            valid = with_lead.dropna()
            if len(valid) > 10:
                matches = abs(valid["dist_change"] - valid["expected_change"]) < 2.0
                assert matches.mean() > 0.7

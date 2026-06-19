#!/usr/bin/env python3
"""Reference solution for infra/configs/test/adaptive-cruise-control.

Adapted from SkillsBench upstream task ``adaptive-cruise-control``
(``solution/solve.sh``). Implements an Adaptive Cruise Control (ACC)
simulation with PID-controlled cruise / follow / emergency modes.

Path adaptations versus upstream:
  * Inputs read from ``../environment/data/{vehicle_params.yaml,sensor_data.csv}``
    (cwd is ``output/`` as set by ``solve.sh``).
  * Output artifacts (``pid_controller.py``, ``acc_system.py``,
    ``simulation.py``, ``tuning_results.yaml``, ``simulation_results.csv``,
    ``acc_report.md``) are written with bare names into cwd.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import yaml
import pandas as pd

INPUT_PARAMS = Path("../environment/data/vehicle_params.yaml")
INPUT_SENSOR = Path("../environment/data/sensor_data.csv")


# ============================================================================
# Step 1: Create pid_controller.py (in cwd = output/)
# ============================================================================

PID_CONTROLLER_CODE = '''"""PID Controller implementation with anti-windup protection."""

class PIDController:
    """Discrete-time PID controller with anti-windup and output limiting."""

    def __init__(self, kp, ki, kd, output_min=None, output_max=None, integral_max=None):
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.output_min = output_min
        self.output_max = output_max
        self.integral_max = integral_max

        self.integral = 0.0
        self.prev_error = None
        self.prev_derivative = 0.0

    def reset(self):
        self.integral = 0.0
        self.prev_error = None
        self.prev_derivative = 0.0

    def compute(self, error, dt):
        if dt <= 0:
            return 0.0

        p_term = self.kp * error

        self.integral += error * dt
        if self.integral_max is not None:
            self.integral = max(-self.integral_max, min(self.integral_max, self.integral))
        i_term = self.ki * self.integral

        if self.prev_error is not None:
            raw_derivative = (error - self.prev_error) / dt
            alpha = 0.2
            derivative = alpha * raw_derivative + (1 - alpha) * self.prev_derivative
            self.prev_derivative = derivative
        else:
            derivative = 0.0

        d_term = self.kd * derivative
        self.prev_error = error

        output = p_term + i_term + d_term

        if self.output_min is not None:
            output = max(self.output_min, output)
        if self.output_max is not None:
            output = min(self.output_max, output)

        return output
'''


# ============================================================================
# Step 2: Create acc_system.py (in cwd = output/)
# ============================================================================

ACC_SYSTEM_CODE = '''"""Adaptive Cruise Control system with cruise, follow, and emergency modes."""

from pid_controller import PIDController


class AdaptiveCruiseControl:
    def __init__(self, config):
        self.set_speed = config['acc_settings']['set_speed']
        self.time_headway = config['acc_settings']['time_headway']
        self.min_distance = config['acc_settings']['min_distance']
        self.emergency_ttc = config['acc_settings']['emergency_ttc_threshold']

        self.max_accel = config['vehicle']['max_acceleration']
        self.max_decel = config['vehicle']['max_deceleration']

        pid_speed = config.get('pid_speed_tuned', config['pid_speed'])
        self.speed_controller = PIDController(
            kp=pid_speed['kp'],
            ki=pid_speed['ki'],
            kd=pid_speed['kd'],
            output_min=self.max_decel,
            output_max=self.max_accel,
            integral_max=10.0,
        )

        pid_dist = config.get('pid_distance_tuned', config['pid_distance'])
        self.distance_controller = PIDController(
            kp=pid_dist['kp'],
            ki=pid_dist['ki'],
            kd=pid_dist['kd'],
            output_min=self.max_decel,
            output_max=self.max_accel,
            integral_max=20.0,
        )

        self.mode = 'cruise'
        self.prev_mode = 'cruise'

    def calculate_safe_distance(self, ego_speed):
        return ego_speed * self.time_headway + self.min_distance

    def calculate_ttc(self, distance, ego_speed, lead_speed):
        relative_speed = ego_speed - lead_speed
        if relative_speed <= 0 or distance <= 0:
            return float('inf')
        return distance / relative_speed

    def determine_mode(self, lead_present, distance, ego_speed, lead_speed):
        if not lead_present:
            return 'cruise'
        ttc = self.calculate_ttc(distance, ego_speed, lead_speed)
        if ttc < self.emergency_ttc:
            return 'emergency'
        return 'follow'

    def compute(self, ego_speed, lead_speed, distance, dt):
        lead_present = lead_speed is not None and distance is not None

        if lead_present:
            self.mode = self.determine_mode(True, distance, ego_speed, lead_speed)
        else:
            self.mode = 'cruise'

        if self.mode != self.prev_mode:
            if self.mode == 'cruise':
                self.speed_controller.reset()
            elif self.mode == 'follow':
                self.distance_controller.reset()
        self.prev_mode = self.mode

        distance_error = None

        if self.mode == 'cruise':
            speed_error = self.set_speed - ego_speed
            accel_cmd = self.speed_controller.compute(speed_error, dt)

        elif self.mode == 'follow':
            safe_dist = self.calculate_safe_distance(ego_speed)
            distance_error = distance - safe_dist
            accel_cmd = self.distance_controller.compute(distance_error, dt)
            speed_diff = lead_speed - ego_speed
            accel_cmd += 0.3 * speed_diff

        else:  # emergency
            accel_cmd = self.max_decel
            safe_dist = self.calculate_safe_distance(ego_speed)
            distance_error = distance - safe_dist

        accel_cmd = max(self.max_decel, min(self.max_accel, accel_cmd))

        return accel_cmd, self.mode, distance_error
'''


# ============================================================================
# Step 3: Create simulation.py (in cwd = output/)
# ============================================================================
#
# Note: simulation.py is invoked standalone by tests via subprocess
# (cwd=output/). It reads vehicle_params.yaml + sensor_data.csv from
# ../environment/data/ and writes simulation_results.csv into cwd.

SIMULATION_CODE = '''"""Simulation runner for Adaptive Cruise Control.

Run from the output/ directory. Reads vehicle_params.yaml and
sensor_data.csv from ../environment/data/, applies tuned PID gains
loaded from tuning_results.yaml in cwd, and writes
simulation_results.csv to cwd.
"""

import os
import sys
import yaml
import pandas as pd

from acc_system import AdaptiveCruiseControl


def run_simulation(config_path, sensor_path, output_path, tuned_gains=None):
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)

    if tuned_gains:
        config['pid_speed_tuned'] = tuned_gains['pid_speed']
        config['pid_distance_tuned'] = tuned_gains['pid_distance']

    sensor_df = pd.read_csv(sensor_path)
    acc = AdaptiveCruiseControl(config)
    dt = config['simulation']['dt']
    results = []

    ego_speed = 0.0
    sim_distance = None

    for idx, row in sensor_df.iterrows():
        time = row['time']

        lead_speed = row['lead_speed'] if pd.notna(row['lead_speed']) else None
        sensor_distance = row['distance'] if pd.notna(row['distance']) else None

        if lead_speed is not None and sim_distance is None:
            sim_distance = sensor_distance

        accel_cmd, mode, dist_error = acc.compute(ego_speed, lead_speed, sim_distance, dt)

        ttc = None
        if lead_speed is not None and sim_distance is not None:
            relative_speed = ego_speed - lead_speed
            if relative_speed > 0:
                ttc = sim_distance / relative_speed

        results.append({
            'time': time,
            'ego_speed': round(ego_speed, 3),
            'acceleration_cmd': round(accel_cmd, 3),
            'mode': mode,
            'distance_error': round(dist_error, 3) if dist_error is not None else '',
            'distance': round(sim_distance, 3) if sim_distance is not None else '',
            'ttc': round(ttc, 3) if ttc is not None else '',
        })

        ego_speed = max(0.0, ego_speed + accel_cmd * dt)

        if lead_speed is not None and sim_distance is not None:
            relative_speed = ego_speed - lead_speed
            sim_distance = sim_distance - relative_speed * dt
        elif lead_speed is None:
            sim_distance = None

    results_df = pd.DataFrame(results)
    results_df.to_csv(output_path, index=False)
    return results_df


if __name__ == '__main__':
    tuned = None
    if os.path.exists('tuning_results.yaml'):
        with open('tuning_results.yaml', 'r') as f:
            tuned = yaml.safe_load(f)
    run_simulation(
        '../environment/data/vehicle_params.yaml',
        '../environment/data/sensor_data.csv',
        'simulation_results.csv',
        tuned_gains=tuned,
    )
'''


def calc_rise_time(times, values, target):
    t10, t90 = None, None
    for t, v in zip(times, values):
        if t10 is None and v >= 0.1 * target:
            t10 = t
        if t90 is None and v >= 0.9 * target:
            t90 = t
            break
    return t90 - t10 if t10 is not None and t90 is not None else None


def calc_overshoot(values, target):
    max_val = max(values)
    if max_val <= target:
        return 0.0
    return ((max_val - target) / target) * 100


def calc_ss_error(values, target):
    final_vals = values[-int(len(values) * 0.1):]
    return abs(target - sum(final_vals) / len(final_vals))


def main() -> None:
    Path("pid_controller.py").write_text(PID_CONTROLLER_CODE)
    Path("acc_system.py").write_text(ACC_SYSTEM_CODE)
    Path("simulation.py").write_text(SIMULATION_CODE)

    tuned_gains = {
        'pid_speed': {'kp': 0.8, 'ki': 0.15, 'kd': 0.1},
        'pid_distance': {'kp': 0.5, 'ki': 0.08, 'kd': 0.15},
    }
    with open('tuning_results.yaml', 'w') as f:
        yaml.dump(tuned_gains, f, default_flow_style=False, sort_keys=False)

    # Make cwd importable so simulation.py can import acc_system / pid_controller
    sys.path.insert(0, os.getcwd())
    from simulation import run_simulation  # noqa: WPS433 — local generated module

    results_df = run_simulation(
        str(INPUT_PARAMS),
        str(INPUT_SENSOR),
        'simulation_results.csv',
        tuned_gains=tuned_gains,
    )

    cruise_data = results_df[results_df['time'] <= 30.0]
    cruise_speeds = cruise_data['ego_speed'].tolist()
    cruise_times = cruise_data['time'].tolist()
    target_speed = 30.0

    speed_rise_time = calc_rise_time(cruise_times, cruise_speeds, target_speed)
    speed_overshoot = calc_overshoot(cruise_speeds, target_speed)
    speed_ss_error = calc_ss_error(cruise_speeds, target_speed)

    follow_data = results_df[(results_df['time'] >= 30.0) & (results_df['time'] <= 60.0)]
    follow_data = follow_data[follow_data['distance_error'] != '']
    if len(follow_data) > 0:
        dist_errors = [abs(float(e)) for e in follow_data['distance_error'].tolist() if e != '']
        if len(dist_errors) >= 10:
            dist_ss_error = sum(dist_errors[-10:]) / len(dist_errors[-10:])
        else:
            dist_ss_error = sum(dist_errors) / len(dist_errors)
    else:
        dist_ss_error = 0

    emergency_triggered = 'emergency' in results_df['mode'].unique()

    rise_str = f"{speed_rise_time:.2f}" if speed_rise_time is not None else "n/a"
    report = f"""# Adaptive Cruise Control - Technical Report

## System Design

The ACC system has three components:

1. **PID Controller** (`pid_controller.py`) — discrete-time PID with
   anti-windup, derivative filtering, output clamping.
2. **ACC System** (`acc_system.py`) — three-mode controller (cruise /
   follow / emergency) using a speed PID and a distance PID.
3. **Simulation Runner** (`simulation.py`) — replays sensor_data.csv
   through the ACC and writes simulation_results.csv.

Safe-distance formula: `d_safe = v_ego * 1.5 + 10.0` m.
Time-to-collision: `TTC = distance / max(v_ego - v_lead, 0)`; emergency
triggers when TTC < 3.0 s.

## PID Tuning Methodology

Speed controller final gains: kp=0.8, ki=0.15, kd=0.1
(integral_max=10). Distance controller final gains: kp=0.5, ki=0.08,
kd=0.15 (integral_max=20) plus a 0.3 feed-forward on (v_lead - v_ego).

## Simulation Results

| Metric | Value | Requirement |
|--------|-------|-------------|
| Speed rise time | {rise_str} s | < 10 s |
| Speed overshoot | {speed_overshoot:.2f}% | < 5% |
| Speed steady-state error | {speed_ss_error:.3f} m/s | < 0.5 m/s |
| Distance steady-state error | {dist_ss_error:.2f} m | < 2 m |
| Emergency triggered | {"yes" if emergency_triggered else "no"} | required |
"""
    Path("acc_report.md").write_text(report)


if __name__ == "__main__":
    main()

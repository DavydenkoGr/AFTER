#!/usr/bin/env python3
"""v3 data generator.

If this task ships real input fixtures, they are written below before the
guard block. Self-generating tasks have no LLM body — the guard then
writes a sentinel marker so environment/data/ is non-empty for
validate_task.sh.
"""

#!/usr/bin/env python3
"""Generate synthetic test data for A/B test validation."""

import json
from pathlib import Path
import numpy as np

np.random.seed(42)

data_dir = Path('environment/data')
data_dir.mkdir(parents=True, exist_ok=True)

# Generate test datasets for different scenarios
test_data = {}

# Scenario 1: Normal distributions, equal variances (t-test should apply)
control_normal = np.random.normal(loc=100, scale=15, size=50)
treatment_normal = np.random.normal(loc=105, scale=15, size=50)
test_data['normal_equal_var'] = {
    'control': control_normal.tolist(),
    'treatment': treatment_normal.tolist(),
    'is_categorical': False
}

# Scenario 2: Normal distributions, unequal variances (Welch's t-test)
control_normal2 = np.random.normal(loc=100, scale=10, size=50)
treatment_normal2 = np.random.normal(loc=108, scale=25, size=50)
test_data['normal_unequal_var'] = {
    'control': control_normal2.tolist(),
    'treatment': treatment_normal2.tolist(),
    'is_categorical': False
}

# Scenario 3: Skewed distributions (Mann-Whitney should apply)
control_skewed = np.random.exponential(scale=2, size=40)
treatment_skewed = np.random.exponential(scale=2.5, size=40)
test_data['skewed_distributions'] = {
    'control': control_skewed.tolist(),
    'treatment': treatment_skewed.tolist(),
    'is_categorical': False
}

# Scenario 4: Categorical data - 2x2 contingency table
# Control: 30 success, 20 failure; Treatment: 40 success, 10 failure
control_cat = np.array([1]*30 + [0]*20)
treatment_cat = np.array([1]*40 + [0]*10)
test_data['categorical_2x2'] = {
    'control': control_cat.tolist(),
    'treatment': treatment_cat.tolist(),
    'is_categorical': True
}

# Scenario 5: Small sample sizes
control_small = np.random.normal(loc=50, scale=5, size=8)
treatment_small = np.random.normal(loc=52, scale=5, size=8)
test_data['small_samples'] = {
    'control': control_small.tolist(),
    'treatment': treatment_small.tolist(),
    'is_categorical': False
}

# Scenario 6: Large effect size
control_large_effect = np.random.normal(loc=100, scale=10, size=60)
treatment_large_effect = np.random.normal(loc=130, scale=10, size=60)
test_data['large_effect'] = {
    'control': control_large_effect.tolist(),
    'treatment': treatment_large_effect.tolist(),
    'is_categorical': False
}

# Scenario 7: No significant difference
control_no_diff = np.random.normal(loc=100, scale=15, size=50)
treatment_no_diff = np.random.normal(loc=101, scale=15, size=50)
test_data['no_difference'] = {
    'control': control_no_diff.tolist(),
    'treatment': treatment_no_diff.tolist(),
    'is_categorical': False
}

# Save test data
with open(data_dir / 'test_scenarios.json', 'w') as f:
    json.dump(test_data, f, indent=2)

print(f"Created test data file: {data_dir / 'test_scenarios.json'}")
print(f"Test scenarios: {list(test_data.keys())}")


# === v3 guard: ensure environment/data/ is non-empty ===
from pathlib import Path as _SBPath
_sb_data_dir = _SBPath(__file__).parent / "environment" / "data"
_sb_data_dir.mkdir(parents=True, exist_ok=True)
if not any(_sb_data_dir.iterdir()):
    (_sb_data_dir / "_self_generating.md").write_text(
        "# Self-generating task\n\n"
        "solution.py creates inputs at runtime.\n"
    )

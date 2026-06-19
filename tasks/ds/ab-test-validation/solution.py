#!/usr/bin/env python3
"""A/B Test Validator with Statistical Reporting."""

import json
from pathlib import Path
import numpy as np
from scipy import stats


def validate_ab_test(control, treatment, is_categorical=False):
    """
    Validate A/B test results using appropriate statistical test.

    Selects test based on:
    - Data type (categorical vs continuous)
    - Normality assumptions (Shapiro-Wilk)
    - Variance equality (Levene's test)

    Args:
        control: array-like of control group observations
        treatment: array-like of treatment group observations
        is_categorical: boolean flag for categorical data

    Returns:
        dict with test_name, test_statistic, p_value, effect_size,
        effect_size_name, assumptions_met, and assumptions_details
    """
    control = np.asarray(control, dtype=float)
    treatment = np.asarray(treatment, dtype=float)

    result = {
        'test_name': None,
        'test_statistic': None,
        'p_value': None,
        'effect_size': None,
        'effect_size_name': None,
        'assumptions_met': False,
        'assumptions_details': {
            'normality_control': None,
            'normality_treatment': None,
            'equal_variances': None
        }
    }

    if is_categorical:
        # Chi-square test for categorical data
        result['test_name'] = 'Chi-Square Test of Independence'

        # Convert binary data to contingency table
        control_success = np.sum(control == 1)
        control_failure = len(control) - control_success
        treatment_success = np.sum(treatment == 1)
        treatment_failure = len(treatment) - treatment_success

        contingency_table = np.array([
            [control_success, control_failure],
            [treatment_success, treatment_failure]
        ])

        chi2, p_value, dof, expected = stats.chi2_contingency(contingency_table)

        result['test_statistic'] = float(chi2)
        result['p_value'] = float(p_value)

        # Cramer's V effect size
        n = np.sum(contingency_table)
        min_dim = min(contingency_table.shape) - 1
        cramers_v = np.sqrt(chi2 / (n * min_dim)) if min_dim > 0 else 0
        result['effect_size'] = float(cramers_v)
        result['effect_size_name'] = "Cramer's V"

        # Check if expected counts >= 5
        result['assumptions_met'] = bool(np.all(expected >= 5))

    else:
        # Continuous data - check normality assumptions
        normality_control = stats.shapiro(control).pvalue > 0.05
        normality_treatment = stats.shapiro(treatment).pvalue > 0.05

        result['assumptions_details']['normality_control'] = bool(normality_control)
        result['assumptions_details']['normality_treatment'] = bool(normality_treatment)

        if normality_control and normality_treatment:
            # Both normal - check variance equality
            levene_p = stats.levene(control, treatment).pvalue
            equal_var = levene_p > 0.05
            result['assumptions_details']['equal_variances'] = bool(equal_var)

            # Perform t-test (Welch's if unequal variances)
            t_stat, p_value = stats.ttest_ind(control, treatment, equal_var=equal_var)
            result['test_name'] = "Welch's t-test" if not equal_var else "Student's t-test"
            result['test_statistic'] = float(t_stat)
            result['p_value'] = float(p_value)
            result['assumptions_met'] = True

            # Cohen's d effect size (treatment - control)
            n1, n2 = len(control), len(treatment)
            var1, var2 = np.var(control, ddof=1), np.var(treatment, ddof=1)
            pooled_sd = np.sqrt(((n1 - 1) * var1 + (n2 - 1) * var2) / (n1 + n2 - 2))
            cohens_d = (np.mean(treatment) - np.mean(control)) / pooled_sd
            result['effect_size'] = float(cohens_d)
            result['effect_size_name'] = "Cohen's d"

        else:
            # Non-normal data - use Mann-Whitney U test
            u_stat, p_value = stats.mannwhitneyu(control, treatment, alternative='two-sided')
            result['test_name'] = 'Mann-Whitney U Test'
            result['test_statistic'] = float(u_stat)
            result['p_value'] = float(p_value)
            result['assumptions_met'] = False

            # Cliff's delta effect size
            n1, n2 = len(control), len(treatment)
            cliffs_delta = 2 * u_stat / (n1 * n2) - 1
            result['effect_size'] = float(cliffs_delta)
            result['effect_size_name'] = "Cliff's delta"

    return result


def main():
    """Main entry point - read test scenarios and generate reports."""
    # Read test data
    data_dir = Path(__file__).parent / 'environment' / 'data'

    with open(data_dir / 'test_scenarios.json', 'r') as f:
        test_scenarios = json.load(f)

    # Process first scenario and write report
    scenario_name = list(test_scenarios.keys())[0]
    scenario = test_scenarios[scenario_name]

    result = validate_ab_test(
        control=scenario['control'],
        treatment=scenario['treatment'],
        is_categorical=scenario['is_categorical']
    )

    # Write report to output
    with open('ab_test_report.json', 'w') as f:
        json.dump(result, f, indent=2)

    print(f"A/B test validation complete.")
    print(f"Test: {result['test_name']}")
    print(f"P-value: {result['p_value']:.6f}")
    print(f"Effect size ({result['effect_size_name']}): {result['effect_size']:.6f}")


if __name__ == '__main__':
    main()
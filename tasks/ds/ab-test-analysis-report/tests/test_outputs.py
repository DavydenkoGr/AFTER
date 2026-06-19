import os
import re

REPORT = 'output/ab_test_report.md'


def read_report():
    with open(REPORT) as f:
        return f.read()


# ── File existence ─────────────────────────────────────────────────────────────

def test_report_file_exists():
    assert os.path.exists(REPORT), "ab_test_report.md not found"


def test_report_not_empty():
    content = read_report()
    assert len(content) > 200, "Report seems too short"


# ── Section headers ────────────────────────────────────────────────────────────

def test_main_title_present():
    content = read_report()
    assert '# A/B Test Analysis Report' in content


def test_descriptive_statistics_section():
    content = read_report()
    assert '## Descriptive Statistics' in content


def test_assumption_checks_section():
    content = read_report()
    assert '## Assumption Checks' in content


def test_statistical_test_section():
    content = read_report()
    assert '## Statistical Test' in content


def test_effect_size_section():
    content = read_report()
    assert '## Effect Size' in content


def test_confidence_interval_section():
    content = read_report()
    assert '## Confidence Interval (95%)' in content


def test_recommendation_section():
    content = read_report()
    assert '## Recommendation' in content


# ── Descriptive statistics table ───────────────────────────────────────────────

def test_table_has_n_row():
    content = read_report()
    assert '| N |' in content or '| N|' in content


def test_control_n_is_120():
    content = read_report()
    # The N row should contain 120 for control
    n_line = [l for l in content.splitlines() if l.startswith('| N |')]
    assert n_line, "N row not found in table"
    assert '120' in n_line[0]


def test_treatment_n_is_110():
    content = read_report()
    n_line = [l for l in content.splitlines() if l.startswith('| N |')]
    assert n_line, "N row not found in table"
    assert '110' in n_line[0]


def test_mean_values_are_numeric():
    content = read_report()
    mean_line = [l for l in content.splitlines() if l.startswith('| Mean |')]
    assert mean_line, "Mean row not found"
    # Extract numbers
    nums = re.findall(r'[\d]+\.[\d]+', mean_line[0])
    assert len(nums) == 2, f"Expected 2 mean values, got: {nums}"
    ctrl_mean, trt_mean = float(nums[0]), float(nums[1])
    # log-normal with mu=3.5 → E[X] = exp(3.5 + 1.2^2/2) ≈ 60
    assert 20 < ctrl_mean < 300, f"Control mean out of expected range: {ctrl_mean}"
    assert 20 < trt_mean  < 500, f"Treatment mean out of expected range: {trt_mean}"


def test_numeric_values_rounded_to_4dp():
    content = read_report()
    # Find all decimal numbers in the report
    nums = re.findall(r'\b\d+\.\d+\b', content)
    for n in nums:
        decimal_part = n.split('.')[1]
        assert len(decimal_part) <= 4, f"Number {n} has more than 4 decimal places"


# ── Assumption checks ──────────────────────────────────────────────────────────

def test_shapiro_control_line_present():
    content = read_report()
    assert 'Shapiro-Wilk p-value (Control):' in content


def test_shapiro_treatment_line_present():
    content = read_report()
    assert 'Shapiro-Wilk p-value (Treatment):' in content


def test_levene_line_present():
    content = read_report()
    assert 'Levene p-value:' in content


def test_normality_assumption_is_passed_or_failed():
    content = read_report()
    norm_lines = [l for l in content.splitlines() if 'Normality assumption:' in l]
    assert norm_lines, "Normality assumption line not found"
    assert 'PASSED' in norm_lines[0] or 'FAILED' in norm_lines[0]


def test_equal_variance_assumption_is_passed_or_failed():
    content = read_report()
    ev_lines = [l for l in content.splitlines() if 'Equal variance assumption:' in l]
    assert ev_lines, "Equal variance assumption line not found"
    assert 'PASSED' in ev_lines[0] or 'FAILED' in ev_lines[0]


def test_shapiro_pvalues_are_small_for_lognormal():
    """Log-normal data should fail Shapiro-Wilk (p < 0.05)."""
    content = read_report()
    ctrl_line = [l for l in content.splitlines() if 'Shapiro-Wilk p-value (Control):' in l]
    trt_line  = [l for l in content.splitlines() if 'Shapiro-Wilk p-value (Treatment):' in l]
    assert ctrl_line and trt_line
    ctrl_p = float(re.findall(r'[\d.e+-]+', ctrl_line[0].split(':')[1])[0])
    trt_p  = float(re.findall(r'[\d.e+-]+', trt_line[0].split(':')[1])[0])
    # Log-normal with n=120/110 should strongly reject normality
    assert ctrl_p < 0.05, f"Expected control Shapiro p < 0.05, got {ctrl_p}"
    assert trt_p  < 0.05, f"Expected treatment Shapiro p < 0.05, got {trt_p}"


def test_normality_failed_for_lognormal():
    content = read_report()
    norm_lines = [l for l in content.splitlines() if 'Normality assumption:' in l]
    assert 'FAILED' in norm_lines[0], "Expected normality to FAIL for log-normal data"


# ── Statistical test ───────────────────────────────────────────────────────────

def test_test_used_line_present():
    content = read_report()
    assert 'Test used:' in content


def test_mann_whitney_used_for_nonnormal():
    """Since normality fails, Mann-Whitney U should be selected."""
    content = read_report()
    test_line = [l for l in content.splitlines() if 'Test used:' in l]
    assert test_line, "Test used line not found"
    assert 'Mann-Whitney' in test_line[0], (
        f"Expected Mann-Whitney for non-normal data, got: {test_line[0]}"
    )


def test_test_statistic_is_numeric():
    content = read_report()
    stat_line = [l for l in content.splitlines() if 'Test statistic:' in l]
    assert stat_line
    nums = re.findall(r'-?[\d]+\.[\d]+', stat_line[0])
    assert nums, "No numeric test statistic found"


def test_pvalue_is_between_0_and_1():
    content = read_report()
    p_line = [l for l in content.splitlines() if l.strip().startswith('- p-value:')]
    assert p_line, "p-value line not found"
    nums = re.findall(r'[\d.e+-]+', p_line[0].split(':')[1])
    assert nums
    p = float(nums[0])
    assert 0 <= p <= 1, f"p-value out of range: {p}"


# ── Effect size ────────────────────────────────────────────────────────────────

def test_effect_size_measure_line():
    content = read_report()
    assert 'Measure:' in content


def test_cliffs_delta_used_for_mannwhitney():
    content = read_report()
    measure_line = [l for l in content.splitlines() if 'Measure:' in l]
    assert measure_line
    assert "Cliff" in measure_line[0], (
        f"Expected Cliff's delta for Mann-Whitney, got: {measure_line[0]}"
    )


def test_cliffs_delta_in_valid_range():
    content = read_report()
    val_line = [l for l in content.splitlines() if l.strip().startswith('- Value:')]
    assert val_line
    nums = re.findall(r'-?[\d]+\.[\d]+', val_line[0])
    assert nums
    delta = float(nums[0])
    assert -1 <= delta <= 1, f"Cliff's delta out of [-1,1]: {delta}"


def test_magnitude_is_valid_label():
    content = read_report()
    mag_line = [l for l in content.splitlines() if 'Magnitude:' in l]
    assert mag_line
    assert any(m in mag_line[0] for m in ['Small', 'Medium', 'Large']), (
        f"Magnitude label not found in: {mag_line[0]}"
    )


# ── Confidence interval ────────────────────────────────────────────────────────

def test_ci_line_present():
    content = read_report()
    assert 'CI for difference (Treatment - Control):' in content


def test_ci_format_brackets():
    content = read_report()
    ci_line = [l for l in content.splitlines()
               if 'CI for difference' in l]
    assert ci_line
    assert '[' in ci_line[0] and ']' in ci_line[0], (
        f"CI not in bracket format: {ci_line[0]}"
    )


def test_ci_has_two_numeric_values():
    content = read_report()
    ci_line = [l for l in content.splitlines()
               if 'CI for difference' in l]
    assert ci_line
    bracket_content = re.search(r'\[([^\]]+)\]', ci_line[0])
    assert bracket_content, "No bracket content found in CI line"
    nums = re.findall(r'-?[\d]+\.[\d]+', bracket_content.group(1))
    assert len(nums) == 2, f"Expected 2 CI values, got: {nums}"
    lo, hi = float(nums[0]), float(nums[1])
    assert lo < hi, f"CI lower bound {lo} >= upper bound {hi}"


def test_ci_method_line_present():
    content = read_report()
    assert 'Method:' in content


# ── Recommendation ─────────────────────────────────────────────────────────────

def test_recommendation_contains_roll_out():
    content = read_report()
    # Find content after ## Recommendation
    rec_idx = content.find('## Recommendation')
    assert rec_idx != -1
    rec_text = content[rec_idx:].lower()
    assert 'roll out' in rec_text, "Recommendation must contain 'roll out'"


# ── Reproducibility ────────────────────────────────────────────────────────────

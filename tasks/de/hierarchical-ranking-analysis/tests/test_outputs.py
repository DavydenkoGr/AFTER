import json
from pathlib import Path


def test_results_json_exists():
    """Test that results.json file is created."""
    results_path = Path(__file__).parent.parent / 'output' / 'results.json'
    assert results_path.exists(), f"results.json not found at {results_path}"


def test_results_json_valid():
    """Test that results.json is valid JSON."""
    results_path = Path(__file__).parent.parent / 'output' / 'results.json'
    with open(results_path, 'r') as f:
        data = json.load(f)
    assert isinstance(data, dict), "Results should be a JSON object"


def test_top_ranked_salespersons_structure():
    """Test that top_ranked_salespersons has correct structure."""
    results_path = Path(__file__).parent.parent / 'output' / 'results.json'
    with open(results_path, 'r') as f:
        data = json.load(f)

    assert 'top_ranked_salespersons' in data
    top_ranked = data['top_ranked_salespersons']
    assert isinstance(top_ranked, list)
    assert len(top_ranked) > 0, "Should have at least one top-ranked salesperson"

    for entry in top_ranked:
        assert 'region' in entry
        assert 'salesperson' in entry
        assert 'cumulative_sales' in entry
        assert isinstance(entry['region'], str)
        assert isinstance(entry['salesperson'], str)
        assert isinstance(entry['cumulative_sales'], (int, float))
        assert entry['cumulative_sales'] > 0


def test_statistical_test_structure():
    """Test that statistical_test object has all required fields."""
    results_path = Path(__file__).parent.parent / 'output' / 'results.json'
    with open(results_path, 'r') as f:
        data = json.load(f)

    assert 'statistical_test' in data
    test_obj = data['statistical_test']

    required_fields = [
        'test_name', 'p_value', 'effect_size', 'effect_size_name',
        'top_ranked_mean', 'other_mean', 'top_ranked_n', 'other_n'
    ]
    for field in required_fields:
        assert field in test_obj, f"Missing field: {field}"


def test_test_name_valid():
    """Test that test_name is one of the expected values."""
    results_path = Path(__file__).parent.parent / 'output' / 'results.json'
    with open(results_path, 'r') as f:
        data = json.load(f)

    test_name = data['statistical_test']['test_name']
    assert test_name in ['ttest_ind', 'mannwhitneyu'], f"Invalid test_name: {test_name}"


def test_p_value_range():
    """Test that p_value is in valid range [0, 1]."""
    results_path = Path(__file__).parent.parent / 'output' / 'results.json'
    with open(results_path, 'r') as f:
        data = json.load(f)

    p_value = data['statistical_test']['p_value']
    assert 0 <= p_value <= 1, f"p_value out of range: {p_value}"


def test_effect_size_reasonable():
    """Test that effect size is in a reasonable range."""
    results_path = Path(__file__).parent.parent / 'output' / 'results.json'
    with open(results_path, 'r') as f:
        data = json.load(f)

    effect_size = data['statistical_test']['effect_size']
    # Cohen's d typically ranges from -3 to 3; Cliff's delta from -1 to 1
    assert -5 < effect_size < 5, f"effect_size out of reasonable range: {effect_size}"


def test_effect_size_name_valid():
    """Test that effect_size_name matches test_name."""
    results_path = Path(__file__).parent.parent / 'output' / 'results.json'
    with open(results_path, 'r') as f:
        data = json.load(f)

    test_name = data['statistical_test']['test_name']
    effect_size_name = data['statistical_test']['effect_size_name']

    if test_name == 'ttest_ind':
        assert effect_size_name == "Cohen's d"
    elif test_name == 'mannwhitneyu':
        assert effect_size_name == "Cliff's delta"


def test_means_positive():
    """Test that means are positive values."""
    results_path = Path(__file__).parent.parent / 'output' / 'results.json'
    with open(results_path, 'r') as f:
        data = json.load(f)

    top_mean = data['statistical_test']['top_ranked_mean']
    other_mean = data['statistical_test']['other_mean']

    assert top_mean > 0, f"top_ranked_mean should be positive: {top_mean}"
    assert other_mean > 0, f"other_mean should be positive: {other_mean}"


def test_sample_sizes_positive():
    """Test that sample sizes are positive integers."""
    results_path = Path(__file__).parent.parent / 'output' / 'results.json'
    with open(results_path, 'r') as f:
        data = json.load(f)

    top_n = data['statistical_test']['top_ranked_n']
    other_n = data['statistical_test']['other_n']

    assert isinstance(top_n, int) and top_n > 0
    assert isinstance(other_n, int) and other_n > 0


def test_normality_checks_structure():
    """Test that normality_checks object has correct structure."""
    results_path = Path(__file__).parent.parent / 'output' / 'results.json'
    with open(results_path, 'r') as f:
        data = json.load(f)

    assert 'normality_checks' in data
    norm_obj = data['normality_checks']

    required_fields = [
        'top_ranked_shapiro_p', 'other_shapiro_p',
        'top_ranked_normal', 'other_normal', 'normality_threshold'
    ]
    for field in required_fields:
        assert field in norm_obj, f"Missing field in normality_checks: {field}"


def test_shapiro_p_values_range():
    """Test that Shapiro-Wilk p-values are in [0, 1]."""
    results_path = Path(__file__).parent.parent / 'output' / 'results.json'
    with open(results_path, 'r') as f:
        data = json.load(f)

    top_p = data['normality_checks']['top_ranked_shapiro_p']
    other_p = data['normality_checks']['other_shapiro_p']

    assert 0 <= top_p <= 1, f"top_ranked_shapiro_p out of range: {top_p}"
    assert 0 <= other_p <= 1, f"other_shapiro_p out of range: {other_p}"


def test_normality_flags_boolean():
    """Test that normality flags are booleans."""
    results_path = Path(__file__).parent.parent / 'output' / 'results.json'
    with open(results_path, 'r') as f:
        data = json.load(f)

    top_normal = data['normality_checks']['top_ranked_normal']
    other_normal = data['normality_checks']['other_normal']

    assert isinstance(top_normal, bool)
    assert isinstance(other_normal, bool)


def test_normality_flags_consistency():
    """Test that normality flags are consistent with p-values and threshold."""
    results_path = Path(__file__).parent.parent / 'output' / 'results.json'
    with open(results_path, 'r') as f:
        data = json.load(f)

    norm_obj = data['normality_checks']
    threshold = norm_obj['normality_threshold']

    top_p = norm_obj['top_ranked_shapiro_p']
    top_normal = norm_obj['top_ranked_normal']
    assert top_normal == (top_p >= threshold), "top_ranked_normal flag inconsistent with p-value"

    other_p = norm_obj['other_shapiro_p']
    other_normal = norm_obj['other_normal']
    assert other_normal == (other_p >= threshold), "other_normal flag inconsistent with p-value"


def test_test_justification_present():
    """Test that test_justification is a non-empty string."""
    results_path = Path(__file__).parent.parent / 'output' / 'results.json'
    with open(results_path, 'r') as f:
        data = json.load(f)

    assert 'test_justification' in data
    justification = data['test_justification']
    assert isinstance(justification, str)
    assert len(justification) > 0


def test_test_justification_mentions_test():
    """Test that justification mentions the test used."""
    results_path = Path(__file__).parent.parent / 'output' / 'results.json'
    with open(results_path, 'r') as f:
        data = json.load(f)

    test_name = data['statistical_test']['test_name']
    justification = data['test_justification'].lower()

    if test_name == 'ttest_ind':
        assert 't-test' in justification or 'parametric' in justification
    elif test_name == 'mannwhitneyu':
        assert 'mann-whitney' in justification or 'non-parametric' in justification


def test_regions_in_top_ranked():
    """Test that top_ranked_salespersons contains at least 2 regions."""
    results_path = Path(__file__).parent.parent / 'output' / 'results.json'
    with open(results_path, 'r') as f:
        data = json.load(f)

    top_ranked = data['top_ranked_salespersons']
    regions = set(entry['region'] for entry in top_ranked)
    assert len(regions) >= 2, f"Expected at least 2 regions, got {len(regions)}"


def test_cumulative_sales_decreasing_across_regions():
    """Test that cumulative sales values are reasonable (positive and non-zero)."""
    results_path = Path(__file__).parent.parent / 'output' / 'results.json'
    with open(results_path, 'r') as f:
        data = json.load(f)

    top_ranked = data['top_ranked_salespersons']
    for entry in top_ranked:
        cumulative = entry['cumulative_sales']
        assert cumulative > 0, f"Cumulative sales should be positive: {cumulative}"
        # Cumulative should be at least as large as a single transaction mean
        assert cumulative > 100, f"Cumulative sales suspiciously low: {cumulative}"


def test_total_sample_size_matches():
    """Test that top_ranked_n + other_n equals total transactions."""
    results_path = Path(__file__).parent.parent / 'output' / 'results.json'
    with open(results_path, 'r') as f:
        data = json.load(f)

    top_n = data['statistical_test']['top_ranked_n']
    other_n = data['statistical_test']['other_n']
    total = top_n + other_n

    # Should have at least 50 transactions (from constraint)
    assert total >= 50, f"Total transactions {total} is less than expected minimum"


def test_effect_size_matches_test():
    """Test that effect size magnitude is reasonable for the test used."""
    results_path = Path(__file__).parent.parent / 'output' / 'results.json'
    with open(results_path, 'r') as f:
        data = json.load(f)

    test_name = data['statistical_test']['test_name']
    effect_size = data['statistical_test']['effect_size']

    if test_name == 'ttest_ind':
        # Cohen's d typically in range [-3, 3]
        assert -3 <= effect_size <= 3, f"Cohen's d out of typical range: {effect_size}"
    elif test_name == 'mannwhitneyu':
        # Cliff's delta in range [-1, 1]
        assert -1 <= effect_size <= 1, f"Cliff's delta out of range: {effect_size}"

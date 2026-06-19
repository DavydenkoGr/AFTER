#!/usr/bin/env python3
"""Test suite for YAML config type coercion bug detector.

Tests verify that:
1. The solution detects type mismatches in the original config
2. The solution patches the YAML correctly
3. The fixed config passes all type validations
4. Output files are generated with correct content
"""

import pytest
import json
import yaml
from pathlib import Path


class TestOutputFilesExist:
    """Test that all required output files are created."""

    def test_config_yaml_exists(self):
        """Patched config.yaml should exist."""
        output_dir = Path(__file__).parent.parent / 'output'
        assert (output_dir / 'config.yaml').exists(), "config.yaml not found in output/"

    def test_test_results_txt_exists(self):
        """test_results.txt should exist."""
        output_dir = Path(__file__).parent.parent / 'output'
        assert (output_dir / 'test_results.txt').exists(), "test_results.txt not found in output/"

    def test_verification_report_json_exists(self):
        """verification_report.json should exist."""
        output_dir = Path(__file__).parent.parent / 'output'
        assert (output_dir / 'verification_report.json').exists(), "verification_report.json not found in output/"


class TestPatchedConfigTypes:
    """Test that the patched config has correct types."""

    @pytest.fixture
    def patched_config(self):
        """Load the patched config."""
        output_dir = Path(__file__).parent.parent / 'output'
        with open(output_dir / 'config.yaml') as f:
            return yaml.safe_load(f)

    def test_version_is_string(self, patched_config):
        """Version should be a string."""
        assert isinstance(patched_config['version'], str)
        assert patched_config['version'] == '1.10'

    def test_enabled_is_string(self, patched_config):
        """Enabled should be a string 'yes', not boolean."""
        assert isinstance(patched_config['enabled'], str)
        assert patched_config['enabled'] == 'yes'

    def test_debug_mode_is_string(self, patched_config):
        """Debug mode should be a string 'no', not boolean."""
        assert isinstance(patched_config['debug_mode'], str)
        assert patched_config['debug_mode'] == 'no'

    def test_feature_flag_on_is_string(self, patched_config):
        """Feature flag on should be a string 'on'."""
        assert isinstance(patched_config['feature_flag_on'], str)
        assert patched_config['feature_flag_on'] == 'on'

    def test_feature_flag_off_is_string(self, patched_config):
        """Feature flag off should be a string 'off'."""
        assert isinstance(patched_config['feature_flag_off'], str)
        assert patched_config['feature_flag_off'] == 'off'

    def test_status_is_string(self, patched_config):
        """Status should be a string 'null', not None."""
        assert isinstance(patched_config['status'], str)
        assert patched_config['status'] == 'null'

    def test_country_code_is_string(self, patched_config):
        """Country code should be a string 'NO', not boolean."""
        assert isinstance(patched_config['country_code'], str)
        assert patched_config['country_code'] == 'NO'

    def test_port_is_int(self, patched_config):
        """Port should remain an integer."""
        assert isinstance(patched_config['port'], int)
        assert patched_config['port'] == 8080

    def test_timeout_is_float(self, patched_config):
        """Timeout should remain a float."""
        assert isinstance(patched_config['timeout'], float)
        assert patched_config['timeout'] == 30.5

    def test_retry_count_is_int(self, patched_config):
        """Retry count should remain an integer."""
        assert isinstance(patched_config['retry_count'], int)
        assert patched_config['retry_count'] == 3

    def test_api_key_is_string(self, patched_config):
        """API key should be a string."""
        assert isinstance(patched_config['api_key'], str)
        assert patched_config['api_key'] == 'secret-key-123'

    def test_features_is_list(self, patched_config):
        """Features should be a list."""
        assert isinstance(patched_config['features'], list)

    def test_features_contains_strings(self, patched_config):
        """All features should be strings."""
        for feature in patched_config['features']:
            assert isinstance(feature, str)


class TestVerificationReport:
    """Test the verification report content."""

    @pytest.fixture
    def report(self):
        """Load the verification report."""
        output_dir = Path(__file__).parent.parent / 'output'
        with open(output_dir / 'verification_report.json') as f:
            return json.load(f)

    def test_report_has_fixed_fields(self, report):
        """Report should list fixed fields."""
        assert 'fixed_fields' in report
        assert isinstance(report['fixed_fields'], list)
        assert len(report['fixed_fields']) > 0

    def test_report_has_type_checks_passed(self, report):
        """Report should indicate type checks passed."""
        assert 'type_checks_passed' in report
        assert report['type_checks_passed'] is True

    def test_report_has_details(self, report):
        """Report should have details for each fixed field."""
        assert 'details' in report
        assert isinstance(report['details'], dict)

    def test_report_details_have_required_keys(self, report):
        """Each detail entry should have required keys."""
        for field, detail in report['details'].items():
            assert 'original_type' in detail
            assert 'fixed_type' in detail
            assert 'yaml_fix' in detail

    def test_version_in_fixed_fields(self, report):
        """Version should be in fixed fields."""
        assert 'version' in report['fixed_fields']

    def test_enabled_in_fixed_fields(self, report):
        """Enabled should be in fixed fields."""
        assert 'enabled' in report['fixed_fields']

    def test_status_in_fixed_fields(self, report):
        """Status should be in fixed fields."""
        assert 'status' in report['fixed_fields']


class TestTestResultsFile:
    """Test the test results summary file."""

    def test_test_results_not_empty(self):
        """test_results.txt should not be empty."""
        output_dir = Path(__file__).parent.parent / 'output'
        with open(output_dir / 'test_results.txt') as f:
            content = f.read().strip()
        assert len(content) > 0

    def test_test_results_contains_version(self):
        """test_results.txt should mention version fix."""
        output_dir = Path(__file__).parent.parent / 'output'
        with open(output_dir / 'test_results.txt') as f:
            content = f.read()
        assert 'version' in content

    def test_test_results_contains_type_info(self):
        """test_results.txt should contain type information."""
        output_dir = Path(__file__).parent.parent / 'output'
        with open(output_dir / 'test_results.txt') as f:
            content = f.read()
        # Should contain type names
        assert '->' in content or 'bool' in content or 'str' in content


class TestYAMLSyntax:
    """Test that the patched YAML is syntactically valid."""

    def test_patched_yaml_is_valid(self):
        """Patched YAML should parse without errors."""
        output_dir = Path(__file__).parent.parent / 'output'
        with open(output_dir / 'config.yaml') as f:
            # Should not raise an exception
            config = yaml.safe_load(f)
        assert config is not None

    def test_patched_yaml_preserves_structure(self):
        """Patched YAML should preserve original structure."""
        output_dir = Path(__file__).parent.parent / 'output'
        with open(output_dir / 'config.yaml') as f:
            config = yaml.safe_load(f)

        # Check that all expected top-level keys exist
        expected_keys = [
            'app_name', 'version', 'enabled', 'debug_mode',
            'feature_flag_on', 'feature_flag_off', 'status',
            'empty_string', 'country_code', 'port', 'timeout',
            'retry_count', 'api_key', 'features'
        ]
        for key in expected_keys:
            assert key in config, f"Missing key: {key}"


class TestOriginalConfigHadBugs:
    """Verify that the original config actually had type bugs."""

    def test_original_config_had_version_bug(self):
        """Original config should have version as float, not string."""
        data_dir = Path(__file__).parent.parent / 'environment' / 'data'
        with open(data_dir / 'config.yaml') as f:
            original = yaml.safe_load(f)

        # Original should have the bug
        assert isinstance(original['version'], float), "Original config should have version as float"

    def test_original_config_had_enabled_bug(self):
        """Original config should have enabled as bool, not string."""
        data_dir = Path(__file__).parent.parent / 'environment' / 'data'
        with open(data_dir / 'config.yaml') as f:
            original = yaml.safe_load(f)

        # Original should have the bug
        assert isinstance(original['enabled'], bool), "Original config should have enabled as bool"

    def test_original_config_had_status_bug(self):
        """Original config should have status as None, not string."""
        data_dir = Path(__file__).parent.parent / 'environment' / 'data'
        with open(data_dir / 'config.yaml') as f:
            original = yaml.safe_load(f)

        # Original should have the bug
        assert original['status'] is None, "Original config should have status as None"

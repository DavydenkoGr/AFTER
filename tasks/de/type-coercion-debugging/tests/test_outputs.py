#!/usr/bin/env python3
"""Test suite for the type coercion bug fix task."""
import sys
import pytest
from pathlib import Path
import json


class TestOutputFilesExist:
    """Test that all required output files are created."""

    def test_patched_converter_exists(self):
        """Verify patched converter.py exists in output."""
        output_dir = Path(__file__).parent.parent / 'output'
        converter_file = output_dir / 'converter.py'
        assert converter_file.exists(), f"converter.py not found in {output_dir}"

    def test_test_suite_exists(self):
        """Verify test_converter.py exists in output."""
        output_dir = Path(__file__).parent.parent / 'output'
        test_file = output_dir / 'test_converter.py'
        assert test_file.exists(), f"test_converter.py not found in {output_dir}"

    def test_test_report_exists(self):
        """Verify test_report.txt exists in output."""
        output_dir = Path(__file__).parent.parent / 'output'
        report_file = output_dir / 'test_report.txt'
        assert report_file.exists(), f"test_report.txt not found in {output_dir}"

    def test_patch_summary_exists(self):
        """Verify patch_summary.txt exists in output."""
        output_dir = Path(__file__).parent.parent / 'output'
        summary_file = output_dir / 'patch_summary.txt'
        assert summary_file.exists(), f"patch_summary.txt not found in {output_dir}"


class TestPatchedConverterFunctionality:
    """Test that the patched converter works correctly."""

    def test_celsius_to_fahrenheit_int(self):
        """Test celsius_to_fahrenheit with int input."""
        output_dir = Path(__file__).parent.parent / 'output'
        sys.path.insert(0, str(output_dir))
        from converter import celsius_to_fahrenheit

        result = celsius_to_fahrenheit(0)
        assert result == 32
        assert isinstance(result, float)

    def test_celsius_to_fahrenheit_float(self):
        """Test celsius_to_fahrenheit with float input."""
        output_dir = Path(__file__).parent.parent / 'output'
        sys.path.insert(0, str(output_dir))
        from converter import celsius_to_fahrenheit

        result = celsius_to_fahrenheit(100.0)
        assert abs(result - 212.0) < 0.01

    def test_celsius_to_fahrenheit_str(self):
        """Test celsius_to_fahrenheit with string input."""
        output_dir = Path(__file__).parent.parent / 'output'
        sys.path.insert(0, str(output_dir))
        from converter import celsius_to_fahrenheit

        result = celsius_to_fahrenheit("0")
        assert result == 32

    def test_celsius_to_fahrenheit_str_with_whitespace(self):
        """Test celsius_to_fahrenheit with string input containing whitespace."""
        output_dir = Path(__file__).parent.parent / 'output'
        sys.path.insert(0, str(output_dir))
        from converter import celsius_to_fahrenheit

        result = celsius_to_fahrenheit(" 100 ")
        assert abs(result - 212.0) < 0.01

    def test_fahrenheit_to_celsius_int(self):
        """Test fahrenheit_to_celsius with int input."""
        output_dir = Path(__file__).parent.parent / 'output'
        sys.path.insert(0, str(output_dir))
        from converter import fahrenheit_to_celsius

        result = fahrenheit_to_celsius(32)
        assert result == 0

    def test_kelvin_to_celsius_float(self):
        """Test kelvin_to_celsius with float input."""
        output_dir = Path(__file__).parent.parent / 'output'
        sys.path.insert(0, str(output_dir))
        from converter import kelvin_to_celsius

        result = kelvin_to_celsius(273.15)
        assert abs(result - 0) < 0.01

    def test_celsius_to_kelvin_int(self):
        """Test celsius_to_kelvin with int input."""
        output_dir = Path(__file__).parent.parent / 'output'
        sys.path.insert(0, str(output_dir))
        from converter import celsius_to_kelvin

        result = celsius_to_kelvin(0)
        assert abs(result - 273.15) < 0.01


class TestTypeValidation:
    """Test that type validation is enforced."""

    def test_celsius_to_fahrenheit_rejects_list(self):
        """Test that celsius_to_fahrenheit rejects list input."""
        output_dir = Path(__file__).parent.parent / 'output'
        sys.path.insert(0, str(output_dir))
        from converter import celsius_to_fahrenheit

        with pytest.raises(TypeError):
            celsius_to_fahrenheit([0])

    def test_celsius_to_fahrenheit_rejects_dict(self):
        """Test that celsius_to_fahrenheit rejects dict input."""
        output_dir = Path(__file__).parent.parent / 'output'
        sys.path.insert(0, str(output_dir))
        from converter import celsius_to_fahrenheit

        with pytest.raises(TypeError):
            celsius_to_fahrenheit({"temp": 0})

    def test_celsius_to_fahrenheit_rejects_none(self):
        """Test that celsius_to_fahrenheit rejects None input."""
        output_dir = Path(__file__).parent.parent / 'output'
        sys.path.insert(0, str(output_dir))
        from converter import celsius_to_fahrenheit

        with pytest.raises(TypeError):
            celsius_to_fahrenheit(None)

    def test_celsius_to_fahrenheit_rejects_bool(self):
        """Test that celsius_to_fahrenheit rejects bool input."""
        output_dir = Path(__file__).parent.parent / 'output'
        sys.path.insert(0, str(output_dir))
        from converter import celsius_to_fahrenheit

        with pytest.raises(TypeError):
            celsius_to_fahrenheit(True)

    def test_celsius_to_fahrenheit_rejects_invalid_str(self):
        """Test that celsius_to_fahrenheit rejects invalid string input."""
        output_dir = Path(__file__).parent.parent / 'output'
        sys.path.insert(0, str(output_dir))
        from converter import celsius_to_fahrenheit

        with pytest.raises(ValueError):
            celsius_to_fahrenheit("not_a_number")

    def test_fahrenheit_to_celsius_rejects_list(self):
        """Test that fahrenheit_to_celsius rejects list input."""
        output_dir = Path(__file__).parent.parent / 'output'
        sys.path.insert(0, str(output_dir))
        from converter import fahrenheit_to_celsius

        with pytest.raises(TypeError):
            fahrenheit_to_celsius([32])

    def test_kelvin_to_celsius_rejects_none(self):
        """Test that kelvin_to_celsius rejects None input."""
        output_dir = Path(__file__).parent.parent / 'output'
        sys.path.insert(0, str(output_dir))
        from converter import kelvin_to_celsius

        with pytest.raises(TypeError):
            kelvin_to_celsius(None)

    def test_celsius_to_kelvin_rejects_dict(self):
        """Test that celsius_to_kelvin rejects dict input."""
        output_dir = Path(__file__).parent.parent / 'output'
        sys.path.insert(0, str(output_dir))
        from converter import celsius_to_kelvin

        with pytest.raises(TypeError):
            celsius_to_kelvin({"temp": 0})


class TestRoundTripInvariants:
    """Test that round-trip conversions preserve values."""

    def test_celsius_fahrenheit_roundtrip(self):
        """Test C->F->C round-trip."""
        output_dir = Path(__file__).parent.parent / 'output'
        sys.path.insert(0, str(output_dir))
        from converter import celsius_to_fahrenheit, fahrenheit_to_celsius

        original = 25.0
        fahrenheit = celsius_to_fahrenheit(original)
        back = fahrenheit_to_celsius(fahrenheit)
        assert abs(back - original) < 0.001

    def test_celsius_kelvin_roundtrip(self):
        """Test C->K->C round-trip."""
        output_dir = Path(__file__).parent.parent / 'output'
        sys.path.insert(0, str(output_dir))
        from converter import celsius_to_kelvin, kelvin_to_celsius

        original = 25.0
        kelvin = celsius_to_kelvin(original)
        back = kelvin_to_celsius(kelvin)
        assert abs(back - original) < 0.001


class TestTestReportContent:
    """Test that the test report contains expected information."""

    def test_test_report_has_test_count(self):
        """Verify test report mentions test count."""
        output_dir = Path(__file__).parent.parent / 'output'
        report_file = output_dir / 'test_report.txt'
        content = report_file.read_text()

        assert 'Total Tests' in content or 'PASSED' in content or 'FAILED' in content

    def test_test_report_has_passed_count(self):
        """Verify test report mentions passed tests."""
        output_dir = Path(__file__).parent.parent / 'output'
        report_file = output_dir / 'test_report.txt'
        content = report_file.read_text()

        assert 'Passed' in content or 'passed' in content

    def test_patch_summary_describes_bug(self):
        """Verify patch summary describes the bug."""
        output_dir = Path(__file__).parent.parent / 'output'
        summary_file = output_dir / 'patch_summary.txt'
        content = summary_file.read_text()

        assert 'BUG' in content or 'bug' in content or 'Type' in content

    def test_patch_summary_describes_fix(self):
        """Verify patch summary describes the fix."""
        output_dir = Path(__file__).parent.parent / 'output'
        summary_file = output_dir / 'patch_summary.txt'
        content = summary_file.read_text()

        assert 'FIX' in content or 'fix' in content or 'validate' in content


class TestConverterEdgeCases:
    """Test edge cases and boundary conditions."""

    def test_negative_celsius(self):
        """Test conversion of negative Celsius values."""
        output_dir = Path(__file__).parent.parent / 'output'
        sys.path.insert(0, str(output_dir))
        from converter import celsius_to_fahrenheit

        result = celsius_to_fahrenheit(-40)
        assert result == -40  # -40C = -40F

    def test_very_large_value(self):
        """Test conversion of very large values."""
        output_dir = Path(__file__).parent.parent / 'output'
        sys.path.insert(0, str(output_dir))
        from converter import celsius_to_fahrenheit

        result = celsius_to_fahrenheit(1000000)
        assert result > 0
        assert isinstance(result, float)

    def test_scientific_notation_string(self):
        """Test string input with scientific notation."""
        output_dir = Path(__file__).parent.parent / 'output'
        sys.path.insert(0, str(output_dir))
        from converter import celsius_to_fahrenheit

        result = celsius_to_fahrenheit("1e2")  # 100
        assert abs(result - 212) < 0.01

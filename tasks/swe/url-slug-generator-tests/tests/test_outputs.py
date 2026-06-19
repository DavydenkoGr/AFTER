"""Grader tests: verify tests/test_slugify.py exists and passes after validation artifacts are prepared.

pytest runs from cwd = task root.
Reads input check files from environment/data/.
Reads artifact files from output/.
"""
import subprocess
import sys
import os
import re


def run_pytest_on_suite():
    result = subprocess.run(
        [sys.executable, '-m', 'pytest', 'output/test_slugify.py', '-v', '--tb=short', '-q'],
        capture_output=True, text=True
    )
    return result


# ---------------------------------------------------------------------------
# 1. Output file exists
# ---------------------------------------------------------------------------

def test_test_file_created():
    assert os.path.isfile('output/test_slugify.py'), "output/test_slugify.py was not created"


# ---------------------------------------------------------------------------
# 2. The generated test suite itself passes
# ---------------------------------------------------------------------------

def test_generated_suite_passes():
    r = run_pytest_on_suite()
    assert r.returncode == 0, (
        f"Generated test suite had failures:\nSTDOUT:\n{r.stdout}\nSTDERR:\n{r.stderr}"
    )


# ---------------------------------------------------------------------------
# 3. At least 15 distinct test functions / parametrize rows collected
# ---------------------------------------------------------------------------

def test_suite_has_enough_test_items():
    r = subprocess.run(
        [sys.executable, '-m', 'pytest', 'output/test_slugify.py', '--collect-only', '-q'],
        capture_output=True, text=True
    )
    # Count lines that look like collected test items
    lines = [l for l in r.stdout.splitlines() if '::' in l]
    assert len(lines) >= 15, f"Expected >= 15 test items, found {len(lines)}: {r.stdout}"


# ---------------------------------------------------------------------------
# 4. Verify slugify itself (behavioural spot-checks via subprocess)
# ---------------------------------------------------------------------------

def _slugify_via_subprocess(text, **kwargs):
    """Call slugify from a fresh subprocess and return the result string."""
    code_parts = [
        'import sys, os',
        'sys.path.insert(0, os.path.join("environment", "data", "src"))',
        'from slugify import slugify',
    ]
    call = f'slugify({text!r}'
    for k, v in kwargs.items():
        call += f', {k}={v!r}'
    call += ')'
    code_parts.append(f'print({call}, end="")')
    code = '; '.join(code_parts)
    r = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r.stdout


def test_basic_slug():
    assert _slugify_via_subprocess('Hello World') == 'hello-world'


def test_unicode_cafe():
    assert _slugify_via_subprocess('caf\u00e9') == 'cafe'


def test_unicode_uber():
    assert _slugify_via_subprocess('\u00fcber') == 'uber'


def test_unicode_senor():
    assert _slugify_via_subprocess('se\u00f1or') == 'senor'


def test_empty_string():
    assert _slugify_via_subprocess('') == ''


def test_all_punctuation():
    assert _slugify_via_subprocess('!!! ???') == ''


def test_custom_separator_underscore():
    assert _slugify_via_subprocess('Hello World', separator='_') == 'hello_world'


def test_max_length_truncates_at_boundary():
    result = _slugify_via_subprocess('hello world foo', max_length=11)
    assert result == 'hello-world'
    assert len(result) <= 11


def test_max_length_zero():
    result = _slugify_via_subprocess('hello world', max_length=0)
    assert result == ''


def test_numbers_preserved():
    assert _slugify_via_subprocess('Python 3 10') == 'python-3-10'


def test_type_error_raised_for_int():
    code = (
        'import sys, os; sys.path.insert(0, os.path.join("environment", "data", "src")); '
        'from slugify import slugify; slugify(42)'
    )
    r = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True)
    assert r.returncode != 0
    assert 'TypeError' in r.stderr


def test_type_error_raised_for_none():
    code = (
        'import sys, os; sys.path.insert(0, os.path.join("environment", "data", "src")); '
        'from slugify import slugify; slugify(None)'
    )
    r = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True)
    assert r.returncode != 0
    assert 'TypeError' in r.stderr


def test_type_error_raised_for_list():
    code = (
        'import sys, os; sys.path.insert(0, os.path.join("environment", "data", "src")); '
        'from slugify import slugify; slugify(["hello"])'
    )
    r = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True)
    assert r.returncode != 0
    assert 'TypeError' in r.stderr


def test_type_error_raised_for_bytes():
    code = (
        'import sys, os; sys.path.insert(0, os.path.join("environment", "data", "src")); '
        'from slugify import slugify; slugify(b"hello")'
    )
    r = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True)
    assert r.returncode != 0
    assert 'TypeError' in r.stderr


def test_idempotence_spot_check():
    once = _slugify_via_subprocess('Hello, World! This is a Test.')
    twice = _slugify_via_subprocess(once)
    assert once == twice


def test_output_charset_only_ascii_lower_and_dash():
    result = _slugify_via_subprocess('H\u00e9llo W\u00f6rld 123!')
    assert re.fullmatch(r'[a-z0-9\-]*', result), f"Unexpected chars in: {result!r}"


# ---------------------------------------------------------------------------
# 5. Behavioral verification that the suite covers idempotence property
# ---------------------------------------------------------------------------

def test_idempotence_tests_pass_in_suite():
    """Verify that idempotence-related tests in the generated suite pass."""
    r = subprocess.run(
        [sys.executable, '-m', 'pytest', 'output/test_slugify.py', '-v',
         '--tb=short', '-q', '-k', 'idempotence'],
        capture_output=True, text=True
    )
    assert r.returncode == 0, (
        f"Idempotence tests failed or not found:\nSTDOUT:\n{r.stdout}\nSTDERR:\n{r.stderr}"
    )
    assert 'passed' in r.stdout, f"No idempotence tests passed: {r.stdout}"


# ---------------------------------------------------------------------------
# 6. Behavioral verification that the suite covers unicode normalization
# ---------------------------------------------------------------------------

def test_unicode_normalisation_tests_pass_in_suite():
    """Verify that unicode normalisation tests in the generated suite pass."""
    r = subprocess.run(
        [sys.executable, '-m', 'pytest', 'output/test_slugify.py', '-v',
         '--tb=short', '-q', '-k', 'unicode'],
        capture_output=True, text=True
    )
    assert r.returncode == 0, (
        f"Unicode tests failed or not found:\nSTDOUT:\n{r.stdout}\nSTDERR:\n{r.stderr}"
    )
    assert 'passed' in r.stdout, f"No unicode tests passed: {r.stdout}"


# ---------------------------------------------------------------------------
# 7. Behavioral verification that the suite covers max_length
# ---------------------------------------------------------------------------

def test_max_length_tests_pass_in_suite():
    """Verify that max_length tests in the generated suite pass."""
    r = subprocess.run(
        [sys.executable, '-m', 'pytest', 'output/test_slugify.py', '-v',
         '--tb=short', '-q', '-k', 'max_length or length'],
        capture_output=True, text=True
    )
    assert r.returncode == 0, (
        f"max_length tests failed or not found:\nSTDOUT:\n{r.stdout}\nSTDERR:\n{r.stderr}"
    )
    assert 'passed' in r.stdout, f"No max_length tests passed: {r.stdout}"


# ---------------------------------------------------------------------------
# 8. Verify the suite actually tests non-string TypeError behavior
# ---------------------------------------------------------------------------

def test_type_checking_tests_pass_in_suite():
    """Verify that type-checking tests in the generated suite pass."""
    r = subprocess.run(
        [sys.executable, '-m', 'pytest', 'output/test_slugify.py', '-v',
         '--tb=short', '-q', '-k', 'type or non_string or raises'],
        capture_output=True, text=True
    )
    if 'no tests ran' not in r.stdout and 'collected 0 items' not in r.stdout:
        assert r.returncode == 0, (
            f"Type-checking tests failed:\nSTDOUT:\n{r.stdout}\nSTDERR:\n{r.stderr}"
        )


# ---------------------------------------------------------------------------
# 9. Verify the suite has broad coverage by checking full suite run
# ---------------------------------------------------------------------------

def test_full_suite_all_pass_with_verbose_output():
    """Full suite must pass; verify meaningful number of tests ran."""
    r = subprocess.run(
        [sys.executable, '-m', 'pytest', 'output/test_slugify.py', '-v', '--tb=short'],
        capture_output=True, text=True
    )
    assert r.returncode == 0, (
        f"Full suite failed:\nSTDOUT:\n{r.stdout}\nSTDERR:\n{r.stderr}"
    )
    passed_lines = [l for l in r.stdout.splitlines() if 'PASSED' in l]
    assert len(passed_lines) >= 15, (
        f"Expected >= 15 PASSED tests, got {len(passed_lines)}:\n{r.stdout}"
    )

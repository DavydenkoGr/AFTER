import re




def get_output():
    with open("output/validation_cases.txt") as f:
        return f.read()


def parse_cases(output):
    """Parse persisted validation text into case_number -> (status, [errors])."""
    cases = {}
    current_case = None
    current_errors = []
    current_status = None

    for line in output.splitlines():
        m = re.match(r"^Case (\d+): (VALID|INVALID)$", line)
        if m:
            if current_case is not None:
                cases[current_case] = (current_status, current_errors)
            current_case = int(m.group(1))
            current_status = m.group(2)
            current_errors = []
        elif current_case is not None and line.strip():
            current_errors.append(line)

    if current_case is not None:
        cases[current_case] = (current_status, current_errors)

    return cases


def test_at_least_five_cases_printed():
    output = get_output()
    cases = parse_cases(output)
    assert len(cases) >= 5, f"Expected at least 5 cases, got {len(cases)}"


def test_case1_is_valid():
    output = get_output()
    cases = parse_cases(output)
    assert 1 in cases, "Case 1 not found in output"
    status, errors = cases[1]
    assert status == "VALID", f"Case 1 should be VALID, got {status} with errors: {errors}"
    assert errors == [], f"Case 1 should have no errors, got: {errors}"


def test_case2_is_invalid():
    output = get_output()
    cases = parse_cases(output)
    assert 2 in cases, "Case 2 not found in output"
    status, errors = cases[2]
    assert status == "INVALID", f"Case 2 should be INVALID, got {status}"


def test_case2_service_healthy_error():
    output = get_output()
    cases = parse_cases(output)
    status, errors = cases[2]
    assert any("service_healthy" in e for e in errors), \
        f"Case 2 should mention service_healthy, errors: {errors}"
    assert any("cache" in e for e in errors), \
        f"Case 2 should mention 'cache' service, errors: {errors}"


def test_case2_error_format():
    output = get_output()
    cases = parse_cases(output)
    status, errors = cases[2]
    # Error format: "Service '<dep>' needs a healthcheck because '<name>' depends on it with service_healthy"
    assert any(
        re.match(r"Service '\w+' needs a healthcheck because '\w+' depends on it with service_healthy", e)
        for e in errors
    ), f"Case 2 error format mismatch: {errors}"


def test_case3_is_invalid():
    output = get_output()
    cases = parse_cases(output)
    assert 3 in cases, "Case 3 not found in output"
    status, errors = cases[3]
    assert status == "INVALID", f"Case 3 should be INVALID, got {status}"


def test_case3_missing_healthcheck_keys():
    output = get_output()
    cases = parse_cases(output)
    status, errors = cases[3]
    assert any("healthcheck missing keys" in e for e in errors), \
        f"Case 3 should report missing healthcheck keys, errors: {errors}"
    # Should mention the missing keys: interval, retries, timeout
    combined = " ".join(errors)
    assert "interval" in combined, f"Case 3 should mention 'interval', errors: {errors}"
    assert "retries" in combined, f"Case 3 should mention 'retries', errors: {errors}"
    assert "timeout" in combined, f"Case 3 should mention 'timeout', errors: {errors}"


def test_case3_error_format():
    output = get_output()
    cases = parse_cases(output)
    status, errors = cases[3]
    # Format: "Service '<name>' healthcheck missing keys: <key1>, <key2>"
    assert any(
        re.match(r"Service '\w+' healthcheck missing keys: .+", e)
        for e in errors
    ), f"Case 3 error format mismatch: {errors}"


def test_case4_is_invalid():
    output = get_output()
    cases = parse_cases(output)
    assert 4 in cases, "Case 4 not found in output"
    status, errors = cases[4]
    assert status == "INVALID", f"Case 4 should be INVALID, got {status}"


def test_case4_undeclared_volume_error():
    output = get_output()
    cases = parse_cases(output)
    status, errors = cases[4]
    assert any("not declared in top-level volumes" in e for e in errors), \
        f"Case 4 should report undeclared volume, errors: {errors}"
    assert any("mydata" in e for e in errors), \
        f"Case 4 should mention 'mydata' volume, errors: {errors}"


def test_case4_bind_mount_not_flagged():
    """Bind mount ./local should NOT produce a volume error."""
    output = get_output()
    cases = parse_cases(output)
    status, errors = cases[4]
    # Should only have one volume error (mydata), not for ./local
    vol_errors = [e for e in errors if "not declared in top-level volumes" in e]
    assert len(vol_errors) == 1, \
        f"Case 4 should have exactly 1 volume error (for mydata), got: {vol_errors}"


def test_case5_is_invalid():
    output = get_output()
    cases = parse_cases(output)
    assert 5 in cases, "Case 5 not found in output"
    status, errors = cases[5]
    assert status == "INVALID", f"Case 5 should be INVALID, got {status}"


def test_case5_multiple_errors():
    """Case 5 should have multiple errors."""
    output = get_output()
    cases = parse_cases(output)
    status, errors = cases[5]
    assert len(errors) >= 2, \
        f"Case 5 should have at least 2 errors, got {len(errors)}: {errors}"


def test_case5_has_healthcheck_key_error():
    output = get_output()
    cases = parse_cases(output)
    status, errors = cases[5]
    assert any("healthcheck missing keys" in e for e in errors), \
        f"Case 5 should have healthcheck key error, errors: {errors}"


def test_case5_has_volume_errors():
    output = get_output()
    cases = parse_cases(output)
    status, errors = cases[5]
    vol_errors = [e for e in errors if "not declared in top-level volumes" in e]
    assert len(vol_errors) >= 1, \
        f"Case 5 should have volume errors, errors: {errors}"


def test_case6_is_valid():
    """Bind mounts and absolute paths should not trigger volume errors."""
    output = get_output()
    cases = parse_cases(output)
    assert 6 in cases, "Case 6 not found in output"
    status, errors = cases[6]
    assert status == "VALID", f"Case 6 should be VALID, got {status} with errors: {errors}"


def test_case7_is_valid():
    """Long-form volume entry that IS declared should be valid."""
    output = get_output()
    cases = parse_cases(output)
    assert 7 in cases, "Case 7 not found in output"
    status, errors = cases[7]
    assert status == "VALID", f"Case 7 should be VALID, got {status} with errors: {errors}"


def test_case8_is_invalid():
    """Long-form volume entry NOT declared at top level should be invalid."""
    output = get_output()
    cases = parse_cases(output)
    assert 8 in cases, "Case 8 not found in output"
    status, errors = cases[8]
    assert status == "INVALID", f"Case 8 should be INVALID, got {status}"
    assert any("missingvol" in e for e in errors), \
        f"Case 8 should mention 'missingvol', errors: {errors}"


def test_valid_case_prints_only_status_line():
    """A VALID case must print exactly one line (the status line)."""
    output = get_output()
    cases = parse_cases(output)
    # Case 1 is valid
    status, errors = cases[1]
    assert status == "VALID"
    assert len(errors) == 0, \
        f"VALID case should have no error lines, got: {errors}"


def test_missing_keys_sorted_alphabetically():
    """Missing keys in healthcheck error should be sorted."""
    output = get_output()
    cases = parse_cases(output)
    status, errors = cases[3]
    for e in errors:
        if "healthcheck missing keys" in e:
            # Extract the keys part
            keys_part = e.split("missing keys: ")[1]
            keys = [k.strip() for k in keys_part.split(",")]
            assert keys == sorted(keys), \
                f"Missing keys should be sorted, got: {keys}"


def test_output_has_no_extra_blank_lines_between_cases():
    """Output should be parseable — each case block is contiguous."""
    output = get_output()
    # Simply verify we can parse all expected cases
    cases = parse_cases(output)
    assert len(cases) >= 5
    for n in range(1, 6):
        assert n in cases, f"Case {n} missing from output"

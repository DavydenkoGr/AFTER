import pathlib
import re
import pytest


def read_dockerfile():
    return pathlib.Path("output/Dockerfile").read_text()


def parse_instructions(text):
    """Return list of (instruction, value) tuples from Dockerfile lines."""
    instructions = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        parts = stripped.split(None, 1)
        if len(parts) == 2:
            instructions.append((parts[0].upper(), parts[1]))
        elif len(parts) == 1:
            instructions.append((parts[0].upper(), ""))
    return instructions


# ── file existence ────────────────────────────────────────────────────────────

def test_dockerfile_exists():
    assert pathlib.Path("output/Dockerfile").exists(), "Dockerfile must exist in output/"


# ── ARG PYTHON_VERSION before FROM ───────────────────────────────────────────

def test_arg_python_version_before_from():
    text = read_dockerfile()
    instructions = parse_instructions(text)
    names = [i[0] for i in instructions]
    # Find positions
    arg_positions = [
        idx for idx, (inst, val) in enumerate(instructions)
        if inst == "ARG" and "PYTHON_VERSION" in val
    ]
    from_positions = [idx for idx, (inst, _) in enumerate(instructions) if inst == "FROM"]
    assert arg_positions, "ARG PYTHON_VERSION must be present"
    assert from_positions, "FROM must be present"
    assert arg_positions[0] < from_positions[0], (
        "ARG PYTHON_VERSION must appear before FROM"
    )


def test_arg_python_version_has_default():
    text = read_dockerfile()
    instructions = parse_instructions(text)
    for inst, val in instructions:
        if inst == "ARG" and "PYTHON_VERSION" in val:
            assert "3.11" in val, "PYTHON_VERSION default must be 3.11"
            return
    pytest.fail("ARG PYTHON_VERSION not found")


# ── FROM uses PYTHON_VERSION ──────────────────────────────────────────────────

def test_from_uses_python_version_arg():
    text = read_dockerfile()
    instructions = parse_instructions(text)
    from_lines = [val for inst, val in instructions if inst == "FROM"]
    assert from_lines, "FROM instruction missing"
    from_val = from_lines[0]
    assert "PYTHON_VERSION" in from_val, (
        f"FROM must reference PYTHON_VERSION, got: {from_val}"
    )


def test_from_uses_slim_variant():
    text = read_dockerfile()
    instructions = parse_instructions(text)
    from_lines = [val for inst, val in instructions if inst == "FROM"]
    assert from_lines
    assert "-slim" in from_lines[0], "Base image must use the -slim variant"


def test_from_uses_python_base_image():
    text = read_dockerfile()
    instructions = parse_instructions(text)
    from_lines = [val for inst, val in instructions if inst == "FROM"]
    assert from_lines
    assert from_lines[0].startswith("python:"), (
        "Base image must be python:<tag>"
    )


# ── ARG APP_VERSION after FROM ────────────────────────────────────────────────

def test_arg_app_version_after_from():
    text = read_dockerfile()
    instructions = parse_instructions(text)
    from_positions = [idx for idx, (inst, _) in enumerate(instructions) if inst == "FROM"]
    app_version_arg_positions = [
        idx for idx, (inst, val) in enumerate(instructions)
        if inst == "ARG" and "APP_VERSION" in val
    ]
    assert app_version_arg_positions, "ARG APP_VERSION must be present"
    assert from_positions, "FROM must be present"
    # At least one APP_VERSION ARG must come after FROM
    assert any(pos > from_positions[0] for pos in app_version_arg_positions), (
        "ARG APP_VERSION must be re-declared after FROM"
    )


def test_arg_app_version_has_default():
    text = read_dockerfile()
    instructions = parse_instructions(text)
    for inst, val in instructions:
        if inst == "ARG" and "APP_VERSION" in val:
            assert "0.0.0" in val, "APP_VERSION default must be 0.0.0"
            return
    pytest.fail("ARG APP_VERSION not found")


# ── ENV entries ───────────────────────────────────────────────────────────────

def test_env_app_version_set():
    text = read_dockerfile()
    # ENV can be multi-line; look for APP_VERSION in ENV blocks
    assert re.search(r"ENV[^\n]*APP_VERSION", text) or \
           re.search(r"APP_VERSION=", text), "ENV APP_VERSION must be set"
    # More precise: find ENV instruction containing APP_VERSION
    instructions = parse_instructions(text)
    env_vals = [val for inst, val in instructions if inst == "ENV"]
    combined = " ".join(env_vals)
    assert "APP_VERSION" in combined, "ENV must include APP_VERSION"


def test_env_app_port_is_8000():
    text = read_dockerfile()
    instructions = parse_instructions(text)
    env_vals = [val for inst, val in instructions if inst == "ENV"]
    combined = " ".join(env_vals)
    assert "APP_PORT" in combined, "ENV must include APP_PORT"
    assert "8000" in combined, "APP_PORT must be set to 8000"


def test_env_pythonunbuffered_is_1():
    text = read_dockerfile()
    instructions = parse_instructions(text)
    env_vals = [val for inst, val in instructions if inst == "ENV"]
    combined = " ".join(env_vals)
    assert "PYTHONUNBUFFERED" in combined, "ENV must include PYTHONUNBUFFERED"
    assert "1" in combined, "PYTHONUNBUFFERED must be set to 1"


# ── LABEL ─────────────────────────────────────────────────────────────────────

def test_label_oci_version_key_present():
    text = read_dockerfile()
    assert "org.opencontainers.image.version" in text, (
        "LABEL org.opencontainers.image.version must be present"
    )


def test_label_oci_version_uses_app_version_arg():
    text = read_dockerfile()
    # The label value should reference APP_VERSION
    label_match = re.search(
        r"LABEL[^\n]*org\.opencontainers\.image\.version=([^\s\n]+)", text
    )
    assert label_match, "LABEL with org.opencontainers.image.version not found"
    label_value = label_match.group(1)
    assert "APP_VERSION" in label_value, (
        f"Label value must reference APP_VERSION, got: {label_value}"
    )


def test_label_instruction_present():
    text = read_dockerfile()
    instructions = parse_instructions(text)
    label_lines = [val for inst, val in instructions if inst == "LABEL"]
    assert label_lines, "LABEL instruction must be present"


# ── EXPOSE ────────────────────────────────────────────────────────────────────

def test_expose_present():
    text = read_dockerfile()
    instructions = parse_instructions(text)
    expose_lines = [val for inst, val in instructions if inst == "EXPOSE"]
    assert expose_lines, "EXPOSE instruction must be present"


def test_expose_references_app_port():
    text = read_dockerfile()
    instructions = parse_instructions(text)
    expose_lines = [val for inst, val in instructions if inst == "EXPOSE"]
    assert expose_lines
    expose_val = expose_lines[0]
    # Must reference APP_PORT variable or the literal 8000
    assert "APP_PORT" in expose_val or "8000" in expose_val, (
        f"EXPOSE must reference APP_PORT or 8000, got: {expose_val}"
    )


# ── ordering sanity ───────────────────────────────────────────────────────────

def test_env_comes_after_from():
    text = read_dockerfile()
    instructions = parse_instructions(text)
    from_positions = [idx for idx, (inst, _) in enumerate(instructions) if inst == "FROM"]
    env_positions = [idx for idx, (inst, _) in enumerate(instructions) if inst == "ENV"]
    assert from_positions and env_positions
    assert all(ep > from_positions[0] for ep in env_positions), (
        "All ENV instructions must appear after FROM"
    )


def test_label_comes_after_from():
    text = read_dockerfile()
    instructions = parse_instructions(text)
    from_positions = [idx for idx, (inst, _) in enumerate(instructions) if inst == "FROM"]
    label_positions = [idx for idx, (inst, _) in enumerate(instructions) if inst == "LABEL"]
    assert from_positions and label_positions
    assert all(lp > from_positions[0] for lp in label_positions), (
        "All LABEL instructions must appear after FROM"
    )


def test_expose_comes_after_from():
    text = read_dockerfile()
    instructions = parse_instructions(text)
    from_positions = [idx for idx, (inst, _) in enumerate(instructions) if inst == "FROM"]
    expose_positions = [idx for idx, (inst, _) in enumerate(instructions) if inst == "EXPOSE"]
    assert from_positions and expose_positions
    assert all(ep > from_positions[0] for ep in expose_positions), (
        "EXPOSE must appear after FROM"
    )


def test_no_extra_from_stages():
    """This task is a single-stage Dockerfile; there should be exactly one FROM."""
    text = read_dockerfile()
    instructions = parse_instructions(text)
    from_lines = [inst for inst, _ in instructions if inst == "FROM"]
    assert len(from_lines) == 1, (
        f"Expected exactly 1 FROM instruction, found {len(from_lines)}"
    )

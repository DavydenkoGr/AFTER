"""Pytest test suite for the Dockerfile migration solution.

Inspects Dockerfile.migrated after the validation runner prepares artifacts.
"""

import re
from pathlib import Path

import pytest

OUTPUT_FILE = Path('output/Dockerfile.migrated')
LEGACY_FILE = Path('environment/data/Dockerfile.legacy')

PACKAGE_MAP = {
    'python3.6': 'python3',
    'python3.6-dev': 'python3-dev',
    'libpython3.6': 'libpython3',
    'python-pip': 'python3-pip',
    'libssl1.0-dev': 'libssl-dev',
    'libffi6': 'libffi-dev',
    'mysql-client-5.7': 'mysql-client',
    'libmysqlclient20': 'libmysqlclient-dev',
    'openjdk-8-jdk': 'openjdk-17-jdk',
    'openjdk-8-jre': 'openjdk-17-jre',
}


@pytest.fixture(scope='module')
def migrated_text():
    return OUTPUT_FILE.read_text()


@pytest.fixture(scope='module')
def legacy_text():
    return LEGACY_FILE.read_text()


# ---------------------------------------------------------------------------
# 1. Output file existence
# ---------------------------------------------------------------------------

def test_output_file_exists():
    assert OUTPUT_FILE.exists(), "Dockerfile.migrated was not created"


def test_output_file_is_non_empty(migrated_text):
    assert len(migrated_text.strip()) > 0, "Dockerfile.migrated is empty"


# ---------------------------------------------------------------------------
# 2. FROM line transformation
# ---------------------------------------------------------------------------

def test_from_line_is_ubuntu_2204(migrated_text):
    assert 'FROM ubuntu:22.04' in migrated_text


def test_old_from_line_absent(migrated_text):
    assert 'FROM ubuntu:18.04' not in migrated_text


def test_from_is_first_non_blank_instruction(migrated_text):
    for line in migrated_text.splitlines():
        stripped = line.strip()
        if stripped and not stripped.startswith('#'):
            assert stripped.startswith('FROM ubuntu:22.04'), (
                f"First instruction is not FROM ubuntu:22.04, got: {stripped!r}"
            )
            break


# ---------------------------------------------------------------------------
# 3. Deprecated package names must not appear
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('old_pkg', list(PACKAGE_MAP.keys()))
def test_deprecated_package_absent(migrated_text, old_pkg):
    pattern = r'(?<![\w.-])' + re.escape(old_pkg) + r'(?![\w.-])'
    assert not re.search(pattern, migrated_text), (
        f"Deprecated package '{old_pkg}' still present in Dockerfile.migrated"
    )


# ---------------------------------------------------------------------------
# 4. Replacement package names must be present
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('new_pkg', list(PACKAGE_MAP.values()))
def test_replacement_package_present(migrated_text, new_pkg):
    assert new_pkg in migrated_text, (
        f"Expected replacement package '{new_pkg}' not found in Dockerfile.migrated"
    )


# ---------------------------------------------------------------------------
# 5. ENV invariants
# ---------------------------------------------------------------------------

def test_env_app_home_preserved(migrated_text):
    assert 'ENV APP_HOME=/app' in migrated_text


def test_env_app_env_preserved(migrated_text):
    assert 'ENV APP_ENV=production' in migrated_text


def test_env_log_level_preserved(migrated_text):
    assert 'ENV LOG_LEVEL=info' in migrated_text


def test_env_db_port_preserved(migrated_text):
    assert 'ENV DB_PORT=3306' in migrated_text


def test_env_java_home_preserved(migrated_text):
    assert 'ENV JAVA_HOME=' in migrated_text


def test_env_path_preserved(migrated_text):
    assert 'ENV PATH=' in migrated_text


def test_all_env_names_from_legacy_present(migrated_text, legacy_text):
    env_pattern = re.compile(r'^ENV\s+(\S+)=', re.MULTILINE)
    original_envs = set(env_pattern.findall(legacy_text))
    migrated_envs = set(env_pattern.findall(migrated_text))
    missing = original_envs - migrated_envs
    assert not missing, f"Missing ENV variables: {missing}"


# ---------------------------------------------------------------------------
# 6. EXPOSE invariants
# ---------------------------------------------------------------------------

def test_expose_8080_present(migrated_text):
    assert re.search(r'^EXPOSE\s+8080', migrated_text, re.MULTILINE)


def test_expose_443_present(migrated_text):
    assert re.search(r'^EXPOSE\s+443', migrated_text, re.MULTILINE)


def test_all_expose_ports_from_legacy_present(migrated_text, legacy_text):
    expose_pattern = re.compile(r'^EXPOSE\s+(\d+)', re.MULTILINE)
    original_ports = set(expose_pattern.findall(legacy_text))
    migrated_ports = set(expose_pattern.findall(migrated_text))
    missing = original_ports - migrated_ports
    assert not missing, f"Missing EXPOSE ports: {missing}"


# ---------------------------------------------------------------------------
# 7. Other invariant instructions
# ---------------------------------------------------------------------------

def test_workdir_preserved(migrated_text):
    assert 'WORKDIR /app' in migrated_text


def test_copy_requirements_preserved(migrated_text):
    assert 'COPY requirements.txt .' in migrated_text


def test_copy_src_preserved(migrated_text):
    assert 'COPY src/ ./src/' in migrated_text


def test_entrypoint_preserved(migrated_text):
    assert 'ENTRYPOINT ["/app/entrypoint.sh"]' in migrated_text


# ---------------------------------------------------------------------------
# 8. Non-deprecated packages still present
# ---------------------------------------------------------------------------

def test_curl_still_present(migrated_text):
    assert 'curl' in migrated_text


def test_wget_still_present(migrated_text):
    assert 'wget' in migrated_text


def test_git_still_present(migrated_text):
    assert 'git' in migrated_text


def test_build_essential_still_present(migrated_text):
    assert 'build-essential' in migrated_text


def test_ca_certificates_still_present(migrated_text):
    assert 'ca-certificates' in migrated_text


def test_tzdata_still_present(migrated_text):
    assert 'tzdata' in migrated_text

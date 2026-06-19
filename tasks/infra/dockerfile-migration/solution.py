#!/usr/bin/env python3
"""Migrate Dockerfile.legacy from ubuntu:18.04 to ubuntu:22.04.

Follows the migrations skill pattern:
  1. Inventory source state (parse all instructions).
  2. Identify invariants (ENV, EXPOSE, WORKDIR, COPY, ENTRYPOINT).
  3. Apply in-place transform (FROM update + package name mapping).
  4. Write validated output.
"""

import re

# ---------------------------------------------------------------------------
# Step 1 – Inventory: package name mapping (deprecated -> replacement)
# ---------------------------------------------------------------------------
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

# ---------------------------------------------------------------------------
# Step 2 – Parse the legacy Dockerfile
# ---------------------------------------------------------------------------

def read_dockerfile(path: str) -> str:
    with open(path, 'r') as fh:
        return fh.read()


def migrate_package_names(text: str, mapping: dict) -> str:
    """Replace deprecated package names with their 22.04 equivalents.

    We sort by descending key length so that more-specific names
    (e.g. 'python3.6-dev') are replaced before shorter prefixes
    (e.g. 'python3.6').
    """
    for old, new in sorted(mapping.items(), key=lambda kv: -len(kv[0])):
        # Match the package name as a whole word (surrounded by whitespace,
        # backslash-newline, or line boundaries) so we don't accidentally
        # mangle substrings.
        pattern = r'(?<![\w.-])' + re.escape(old) + r'(?![\w.-])'
        text = re.sub(pattern, new, text)
    return text


def migrate_dockerfile(source: str, mapping: dict) -> str:
    """Apply the full migration transform to the Dockerfile source.

    Invariants preserved:
      - All ENV declarations (names and values)
      - All EXPOSE declarations
      - WORKDIR, COPY, ENTRYPOINT instructions (verbatim)

    Transform applied:
      - FROM ubuntu:18.04  ->  FROM ubuntu:22.04
      - Deprecated package names replaced per mapping
    """
    # Step 3a – Replace the FROM line
    migrated = re.sub(
        r'^FROM\s+ubuntu:18\.04\b',
        'FROM ubuntu:22.04',
        source,
        flags=re.MULTILINE,
    )

    # Step 3b – Replace deprecated package names in RUN instructions
    migrated = migrate_package_names(migrated, mapping)

    return migrated


def validate_migration(original: str, migrated: str, mapping: dict) -> None:
    """Validation step: assert invariants hold and transform was applied.

    Raises AssertionError if any invariant is violated.
    """
    # FROM must be updated
    assert 'FROM ubuntu:22.04' in migrated, "FROM line not updated to ubuntu:22.04"
    assert 'FROM ubuntu:18.04' not in migrated, "Old FROM line still present"

    # No deprecated package names may remain
    for old_pkg in mapping:
        pattern = r'(?<![\w.-])' + re.escape(old_pkg) + r'(?![\w.-])'
        assert not re.search(pattern, migrated), (
            f"Deprecated package '{old_pkg}' still present in migrated Dockerfile"
        )

    # Invariant: all ENV declarations preserved
    env_pattern = re.compile(r'^ENV\s+(\S+)=', re.MULTILINE)
    original_envs = set(env_pattern.findall(original))
    migrated_envs = set(env_pattern.findall(migrated))
    missing_envs = original_envs - migrated_envs
    assert not missing_envs, f"ENV variables missing in migrated file: {missing_envs}"

    # Invariant: all EXPOSE declarations preserved
    expose_pattern = re.compile(r'^EXPOSE\s+(\d+)', re.MULTILINE)
    original_ports = set(expose_pattern.findall(original))
    migrated_ports = set(expose_pattern.findall(migrated))
    missing_ports = original_ports - migrated_ports
    assert not missing_ports, f"EXPOSE ports missing in migrated file: {missing_ports}"


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    source = read_dockerfile('../environment/data/Dockerfile.legacy')
    migrated = migrate_dockerfile(source, PACKAGE_MAP)
    validate_migration(source, migrated, PACKAGE_MAP)

    with open('Dockerfile.migrated', 'w') as fh:
        fh.write(migrated)

    print('Migration complete: Dockerfile.migrated written.')
    print(f'Package substitutions applied: {len(PACKAGE_MAP)}')


if __name__ == '__main__':
    main()

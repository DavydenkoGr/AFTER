import pathlib
import re


def read_dockerfile():
    return pathlib.Path('output/Dockerfile').read_text()


def read_dockerignore():
    return pathlib.Path('output/.dockerignore').read_text()


def parse_instructions(text):
    """Return list of (instruction, value) tuples from Dockerfile text."""
    instructions = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith('#'):
            continue
        parts = stripped.split(None, 1)
        if parts:
            instr = parts[0].upper()
            value = parts[1] if len(parts) > 1 else ''
            instructions.append((instr, value))
    return instructions


# ── Dockerfile existence ──────────────────────────────────────────────────────

def test_dockerfile_exists():
    assert pathlib.Path('output/Dockerfile').exists(), 'Dockerfile must exist'


def test_dockerignore_exists():
    assert pathlib.Path('output/.dockerignore').exists(), '.dockerignore must exist'


# ── FROM / stage count ────────────────────────────────────────────────────────

def test_exactly_two_from_stages():
    text = read_dockerfile()
    instrs = parse_instructions(text)
    froms = [v for i, v in instrs if i == 'FROM']
    assert len(froms) == 2, f'Expected exactly 2 FROM stages, got {len(froms)}'


def test_builder_stage_named_builder():
    text = read_dockerfile()
    instrs = parse_instructions(text)
    froms = [v for i, v in instrs if i == 'FROM']
    assert any('builder' in f.lower() for f in froms), \
        'First stage must be named builder'


def test_runtime_stage_named_runtime():
    text = read_dockerfile()
    instrs = parse_instructions(text)
    froms = [v for i, v in instrs if i == 'FROM']
    assert any('runtime' in f.lower() for f in froms), \
        'Second stage must be named runtime'


def test_both_stages_use_python311_slim():
    text = read_dockerfile()
    instrs = parse_instructions(text)
    froms = [v for i, v in instrs if i == 'FROM']
    for f in froms:
        assert 'python:3.11-slim' in f, \
            f'Both stages must use python:3.11-slim, got: {f}'


# ── Builder stage ─────────────────────────────────────────────────────────────

def test_builder_uses_pip_wheel():
    text = read_dockerfile()
    assert 'pip wheel' in text, 'builder stage must use pip wheel'


def test_builder_wheel_dir_is_wheels():
    text = read_dockerfile()
    assert '/wheels' in text, 'builder must store wheels in /wheels'


def test_builder_copies_requirements_txt():
    text = read_dockerfile()
    # requirements.txt must be copied before pip wheel
    req_pos = text.find('requirements.txt')
    wheel_pos = text.find('pip wheel')
    assert req_pos != -1, 'requirements.txt must be referenced in Dockerfile'
    assert req_pos < wheel_pos, \
        'requirements.txt COPY must appear before pip wheel command'


# ── Runtime stage ─────────────────────────────────────────────────────────────

def test_runtime_copies_wheels_from_builder():
    text = read_dockerfile()
    assert re.search(r'COPY\s+--from=builder\s+/wheels', text), \
        'runtime must COPY --from=builder /wheels'


def test_runtime_installs_wheels_no_cache():
    text = read_dockerfile()
    assert '--no-cache-dir' in text, \
        'pip install in runtime must use --no-cache-dir'
    assert re.search(r'pip install.*--no-cache-dir.*\.whl', text) or \
           re.search(r'pip install.*\.whl.*--no-cache-dir', text) or \
           re.search(r'pip install.*--no-cache-dir.*/wheels', text), \
        'runtime must install .whl files with --no-cache-dir'


def test_runtime_removes_wheels_same_run():
    text = read_dockerfile()
    # Find the RUN line that installs wheels
    run_blocks = re.findall(r'RUN\s+.+', text)
    install_and_remove = [
        b for b in run_blocks
        if 'pip install' in b and 'rm -rf /wheels' in b
    ]
    # Also check multi-line RUN with &&
    multiline_match = re.search(
        r'RUN\s+pip install[^\n]*&&[^\n]*rm -rf /wheels|'
        r'RUN\s+pip install[\s\S]*?&&[\s\S]*?rm -rf /wheels',
        text
    )
    assert install_and_remove or multiline_match, \
        'wheels must be installed and removed in the same RUN instruction'


def test_src_copied_after_wheel_install():
    text = read_dockerfile()
    # In the runtime stage, COPY src/ must come after pip install
    install_pos = text.rfind('pip install')
    src_copy_pos = text.find('COPY src/')
    if src_copy_pos == -1:
        src_copy_pos = text.find('COPY src ')
    assert src_copy_pos != -1, 'runtime must COPY src/'
    assert src_copy_pos > install_pos, \
        'COPY src/ must appear after pip install in runtime stage'


# ── Security / runtime config ─────────────────────────────────────────────────

def test_user_1001_present():
    text = read_dockerfile()
    instrs = parse_instructions(text)
    users = [v for i, v in instrs if i == 'USER']
    assert users, 'Dockerfile must have a USER instruction'
    assert any('1001' in u for u in users), \
        f'USER must be 1001, got: {users}'


def test_user_before_expose():
    text = read_dockerfile()
    user_pos = text.rfind('USER 1001')
    expose_pos = text.rfind('EXPOSE')
    assert user_pos != -1 and expose_pos != -1
    assert user_pos < expose_pos, 'USER 1001 must appear before EXPOSE'


def test_pythonunbuffered_set():
    text = read_dockerfile()
    assert 'PYTHONUNBUFFERED' in text, \
        'PYTHONUNBUFFERED must be set in the Dockerfile'
    assert re.search(r'PYTHONUNBUFFERED\s*=\s*1', text), \
        'PYTHONUNBUFFERED must be set to 1'


def test_expose_8080():
    text = read_dockerfile()
    instrs = parse_instructions(text)
    exposes = [v.strip() for i, v in instrs if i == 'EXPOSE']
    assert exposes, 'Dockerfile must have an EXPOSE instruction'
    assert any('8080' in e for e in exposes), \
        f'EXPOSE must be 8080, got: {exposes}'


def test_cmd_runs_src_main():
    text = read_dockerfile()
    assert 'src.main' in text, \
        'CMD must reference src.main'
    assert 'python' in text.lower(), \
        'CMD must invoke python'


# ── .dockerignore ─────────────────────────────────────────────────────────────

def test_dockerignore_excludes_git():
    text = read_dockerignore()
    assert '.git' in text, '.dockerignore must exclude .git'


def test_dockerignore_excludes_venv():
    text = read_dockerignore()
    assert '.venv' in text, '.dockerignore must exclude .venv'


def test_dockerignore_excludes_pycache():
    text = read_dockerignore()
    assert '__pycache__' in text, '.dockerignore must exclude __pycache__'


def test_dockerignore_excludes_pyc():
    text = read_dockerignore()
    assert '*.pyc' in text, '.dockerignore must exclude *.pyc'


def test_dockerignore_excludes_env():
    text = read_dockerignore()
    assert '.env' in text, '.dockerignore must exclude .env / .env* patterns'


def test_dockerignore_excludes_tests():
    text = read_dockerignore()
    assert 'tests/' in text or 'tests' in text, \
        '.dockerignore must exclude tests/'


# ── Solution exit code ────────────────────────────────────────────────────────

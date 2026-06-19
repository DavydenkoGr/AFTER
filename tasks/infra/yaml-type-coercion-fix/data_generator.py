#!/usr/bin/env python3
"""v3 data generator.

If this task ships real input fixtures, they are written below before the
guard block. Self-generating tasks have no LLM body — the guard then
writes a sentinel marker so environment/data/ is non-empty for
validate_task.sh.
"""

#!/usr/bin/env python3
import yaml
from pathlib import Path

data_dir = Path('environment/data')
data_dir.mkdir(parents=True, exist_ok=True)

# Create config.yaml with type coercion bugs
config_yaml = """# Application Configuration
app_name: MyApp
version: 1.10
enabled: yes
debug_mode: no
feature_flag_on: on
feature_flag_off: off
status: null
empty_string: ""
country_code: NO
port: 8080
timeout: 30.5
retry_count: 3
api_key: "secret-key-123"
features:
  - feature_yes
  - feature_no
  - feature_null
"""

with open(data_dir / 'config.yaml', 'w') as f:
    f.write(config_yaml)

# Create app.py with type expectations
app_py = '''"""Application config loader with type assertions."""
import yaml

def load_config(path):
    """Load config and validate types."""
    with open(path) as f:
        config = yaml.safe_load(f)

    # Type assertions
    assert isinstance(config['app_name'], str), f"app_name should be str, got {type(config['app_name']).__name__}"
    assert isinstance(config['version'], str), f"version should be str, got {type(config['version']).__name__}"
    assert isinstance(config['enabled'], str), f"enabled should be str, got {type(config['enabled']).__name__}"
    assert isinstance(config['debug_mode'], str), f"debug_mode should be str, got {type(config['debug_mode']).__name__}"
    assert isinstance(config['feature_flag_on'], str), f"feature_flag_on should be str, got {type(config['feature_flag_on']).__name__}"
    assert isinstance(config['feature_flag_off'], str), f"feature_flag_off should be str, got {type(config['feature_flag_off']).__name__}"
    assert isinstance(config['status'], str), f"status should be str, got {type(config['status']).__name__}"
    assert isinstance(config['empty_string'], str), f"empty_string should be str, got {type(config['empty_string']).__name__}"
    assert isinstance(config['country_code'], str), f"country_code should be str, got {type(config['country_code']).__name__}"
    assert isinstance(config['port'], int), f"port should be int, got {type(config['port']).__name__}"
    assert isinstance(config['timeout'], float), f"timeout should be float, got {type(config['timeout']).__name__}"
    assert isinstance(config['retry_count'], int), f"retry_count should be int, got {type(config['retry_count']).__name__}"
    assert isinstance(config['api_key'], str), f"api_key should be str, got {type(config['api_key']).__name__}"
    assert isinstance(config['features'], list), f"features should be list, got {type(config['features']).__name__}"
    assert all(isinstance(f, str) for f in config['features']), "All features should be strings"

    return config

if __name__ == '__main__':
    import sys
    try:
        config = load_config(sys.argv[1] if len(sys.argv) > 1 else 'config.yaml')
        print("All type checks passed!")
        print(f"Config: {config}")
    except AssertionError as e:
        print(f"Type assertion failed: {e}", file=sys.stderr)
        sys.exit(1)
'''

with open(data_dir / 'app.py', 'w') as f:
    f.write(app_py)

# Create test_config_types.py with failing tests
test_py = '''"""Tests for config type correctness."""
import yaml
import sys
from pathlib import Path

def load_config(path):
    """Load config from file."""
    with open(path) as f:
        return yaml.safe_load(f)

def test_version_is_string():
    """Version should be a string, not a float."""
    config = load_config('config.yaml')
    assert isinstance(config['version'], str), f"Expected str, got {type(config['version']).__name__}"
    assert config['version'] == '1.10', f"Expected '1.10', got {config['version']}"

def test_enabled_is_string():
    """Enabled should be a string 'yes', not boolean True."""
    config = load_config('config.yaml')
    assert isinstance(config['enabled'], str), f"Expected str, got {type(config['enabled']).__name__}"
    assert config['enabled'] == 'yes', f"Expected 'yes', got {config['enabled']}"

def test_debug_mode_is_string():
    """Debug mode should be a string 'no', not boolean False."""
    config = load_config('config.yaml')
    assert isinstance(config['debug_mode'], str), f"Expected str, got {type(config['debug_mode']).__name__}"
    assert config['debug_mode'] == 'no', f"Expected 'no', got {config['debug_mode']}"

def test_feature_flag_on_is_string():
    """Feature flag on should be a string 'on', not boolean."""
    config = load_config('config.yaml')
    assert isinstance(config['feature_flag_on'], str), f"Expected str, got {type(config['feature_flag_on']).__name__}"
    assert config['feature_flag_on'] == 'on', f"Expected 'on', got {config['feature_flag_on']}"

def test_feature_flag_off_is_string():
    """Feature flag off should be a string 'off', not boolean."""
    config = load_config('config.yaml')
    assert isinstance(config['feature_flag_off'], str), f"Expected str, got {type(config['feature_flag_off']).__name__}"
    assert config['feature_flag_off'] == 'off', f"Expected 'off', got {config['feature_flag_off']}"

def test_status_is_string():
    """Status should be a string 'null', not None."""
    config = load_config('config.yaml')
    assert isinstance(config['status'], str), f"Expected str, got {type(config['status']).__name__}"
    assert config['status'] == 'null', f"Expected 'null', got {config['status']}"

def test_country_code_is_string():
    """Country code should be a string 'NO', not boolean."""
    config = load_config('config.yaml')
    assert isinstance(config['country_code'], str), f"Expected str, got {type(config['country_code']).__name__}"
    assert config['country_code'] == 'NO', f"Expected 'NO', got {config['country_code']}"

def test_port_is_int():
    """Port should be an integer."""
    config = load_config('config.yaml')
    assert isinstance(config['port'], int), f"Expected int, got {type(config['port']).__name__}"
    assert config['port'] == 8080, f"Expected 8080, got {config['port']}"

def test_timeout_is_float():
    """Timeout should be a float."""
    config = load_config('config.yaml')
    assert isinstance(config['timeout'], float), f"Expected float, got {type(config['timeout']).__name__}"
    assert config['timeout'] == 30.5, f"Expected 30.5, got {config['timeout']}"

def test_features_list_contains_strings():
    """All features should be strings."""
    config = load_config('config.yaml')
    assert isinstance(config['features'], list), f"Expected list, got {type(config['features']).__name__}"
    for feature in config['features']:
        assert isinstance(feature, str), f"Expected str in features list, got {type(feature).__name__}"
'''

with open(data_dir / 'test_config_types.py', 'w') as f:
    f.write(test_py)

print(f"Created config.yaml in {data_dir}")
print(f"Created app.py in {data_dir}")
print(f"Created test_config_types.py in {data_dir}")


# === v3 guard: ensure environment/data/ is non-empty ===
from pathlib import Path as _SBPath
_sb_data_dir = _SBPath(__file__).parent / "environment" / "data"
_sb_data_dir.mkdir(parents=True, exist_ok=True)
if not any(_sb_data_dir.iterdir()):
    (_sb_data_dir / "_self_generating.md").write_text(
        "# Self-generating task\n\n"
        "solution.py creates inputs at runtime.\n"
    )

#!/usr/bin/env python3
import shutil
from pathlib import Path

TASK_ROOT = Path(__file__).resolve().parent
INPUT_REPO = TASK_ROOT / "environment" / "data" / "repo"
REPO = Path.cwd() / "repo"
server_config_path = REPO / "server_config.py"

code = '''
def load_server_config(config):
    server = config.get("server", {})
    cfg = {
        "host": server.get("host", "0.0.0.0"),
        "protocol": server.get("protocol", "http"),
        "http_port": server.get("http_port", 8080),
        "https_port": server.get("https_port", 443),
        "grpc_port": server.get("grpc_port", 9000),
        "cert_file": server.get("cert_file", ""),
        "cert_key": server.get("cert_key", ""),
    }
    if cfg["protocol"] == "https":
        if not cfg["cert_file"]:
            raise ValueError("cert_file required for HTTPS")
        if not cfg["cert_key"]:
            raise ValueError("cert_key required for HTTPS")
        from pathlib import Path
        if not Path(cfg["cert_file"]).exists():
            raise FileNotFoundError(f"cert_file not found: {cfg['cert_file']}")
        if not Path(cfg["cert_key"]).exists():
            raise FileNotFoundError(f"cert_key not found: {cfg['cert_key']}")
    return cfg

def public_base_url(cfg):
    protocol = cfg["protocol"]
    host = cfg["host"]
    if protocol == "https":
        port = cfg["https_port"]
    else:
        port = cfg["http_port"]
    return f"{protocol}://{host}:{port}"
'''

if not INPUT_REPO.exists():
    raise FileNotFoundError(f"Missing repo fixture at {INPUT_REPO}")
if REPO.exists():
    shutil.rmtree(REPO)
shutil.copytree(INPUT_REPO, REPO)
server_config_path.write_text(code, encoding="utf-8")
print(f"Created {server_config_path}")

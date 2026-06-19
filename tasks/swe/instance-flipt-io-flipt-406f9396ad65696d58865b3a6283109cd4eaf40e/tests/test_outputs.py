from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT / "output" / "repo"


def _load_module():
    spec = importlib.util.spec_from_file_location("server_config", REPO / "server_config.py")
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


def test_http_defaults_remain_backward_compatible():
    module = _load_module()
    cfg = module.load_server_config({"server": {}})
    assert cfg == {
        "host": "0.0.0.0",
        "protocol": "http",
        "http_port": 8080,
        "https_port": 443,
        "grpc_port": 9000,
        "cert_file": "",
        "cert_key": "",
    }
    assert module.public_base_url(cfg) == "http://0.0.0.0:8080"


def test_https_requires_existing_certificate_files(tmp_path):
    module = _load_module()
    cert = tmp_path / "server.crt"
    key = tmp_path / "server.key"
    cert.write_text("certificate", encoding="utf-8")
    key.write_text("key", encoding="utf-8")
    cfg = module.load_server_config(
        {"server": {"protocol": "https", "host": "example.test", "https_port": 8443, "cert_file": str(cert), "cert_key": str(key)}}
    )
    assert cfg["protocol"] == "https"
    assert module.public_base_url(cfg) == "https://example.test:8443"


def test_https_fails_fast_when_tls_credentials_are_missing(tmp_path):
    module = _load_module()
    key = tmp_path / "server.key"
    key.write_text("key", encoding="utf-8")
    with pytest.raises(ValueError, match="cert_file"):
        module.load_server_config({"server": {"protocol": "https", "cert_key": str(key)}})
    with pytest.raises(ValueError, match="cert_key"):
        module.load_server_config({"server": {"protocol": "https", "cert_file": str(tmp_path / "server.crt")}})
    with pytest.raises(FileNotFoundError, match="cert_file"):
        module.load_server_config({"server": {"protocol": "https", "cert_file": str(tmp_path / "missing.crt"), "cert_key": str(key)}})

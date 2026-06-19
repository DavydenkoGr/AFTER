from __future__ import annotations


def load_server_config(raw: dict) -> dict:
    server = raw.get("server", {})
    return {
        "host": server.get("host", "0.0.0.0"),
        "http_port": server.get("http_port", 8080),
        "grpc_port": server.get("grpc_port", 9000),
    }


def public_base_url(config: dict) -> str:
    return f"http://{config['host']}:{config['http_port']}"

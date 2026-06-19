import yaml
import sys


def load_yaml(path):
    with open(path) as f:
        return yaml.safe_load(f) or {}


def collect_named_volumes(services):
    """Return all named volume references (not bind mounts) across all services."""
    named = set()
    for svc_name, svc in services.items():
        for vol in svc.get('volumes', []):
            if isinstance(vol, str):
                # named volume: 'volname:/path' or 'volname:/path:options'
                # bind mount: './rel:/path' or '/abs:/path'
                left = vol.split(':')[0]
                if not left.startswith('.') and not left.startswith('/'):
                    named.add(left)
            elif isinstance(vol, dict):
                if vol.get('type') == 'volume':
                    src = vol.get('source')
                    if src:
                        named.add(src)
    return named


def fix_top_level_volumes(data):
    """Ensure every named volume referenced in services has a top-level declaration."""
    services = data.get('services', {})
    named = collect_named_volumes(services)
    top_volumes = data.get('volumes', {})
    if top_volumes is None:
        top_volumes = {}
    for vol in named:
        if vol not in top_volumes:
            top_volumes[vol] = None  # Docker Compose accepts null as default driver
    data['volumes'] = top_volumes
    return data


def fix_depends_on_conditions(data):
    """Upgrade all depends_on entries to condition: service_healthy."""
    services = data.get('services', {})
    for svc_name, svc in services.items():
        depends = svc.get('depends_on')
        if depends is None:
            continue
        if isinstance(depends, list):
            # Convert list form to dict form with condition
            new_depends = {}
            for dep in depends:
                new_depends[dep] = {'condition': 'service_healthy'}
            svc['depends_on'] = new_depends
        elif isinstance(depends, dict):
            for dep_name, dep_cfg in depends.items():
                if dep_cfg is None:
                    dep_cfg = {}
                dep_cfg['condition'] = 'service_healthy'
                depends[dep_name] = dep_cfg
    return data


def is_alpine_image(image_str):
    """Heuristic: image tag contains 'alpine'."""
    if not image_str:
        return False
    return 'alpine' in image_str.lower()


def fix_curl_in_alpine(data):
    """Replace curl healthcheck commands with wget in alpine-based services."""
    services = data.get('services', {})
    for svc_name, svc in services.items():
        image = svc.get('image', '')
        if not is_alpine_image(image):
            continue
        hc = svc.get('healthcheck')
        if not hc:
            continue
        test = hc.get('test', [])
        if isinstance(test, list):
            # Replace curl with wget equivalent
            new_test = []
            i = 0
            replaced = False
            while i < len(test):
                token = test[i]
                if token == 'curl' and not replaced:
                    # Replace 'curl -f <url>' with 'wget -q -O /dev/null <url>'
                    new_test.append('wget')
                    new_test.append('-q')
                    new_test.append('-O')
                    new_test.append('/dev/null')
                    # Skip curl flags until we find the URL
                    i += 1
                    while i < len(test):
                        arg = test[i]
                        if arg.startswith('-'):
                            i += 1  # skip curl-specific flags
                        else:
                            new_test.append(arg)  # this is the URL
                            i += 1
                            break
                    replaced = True
                else:
                    new_test.append(token)
                    i += 1
            hc['test'] = new_test
        elif isinstance(test, str) and 'curl' in test:
            # Shell-form healthcheck
            hc['test'] = test.replace(
                'curl -f', 'wget -q -O /dev/null'
            ).replace('curl', 'wget -q -O /dev/null')
    return data


def fix_port_mappings(data):
    """Fix broken port mappings for etl and schema-registry services."""
    services = data.get('services', {})

    # ETL service: must expose host 8080 -> container 8080
    etl = services.get('etl')
    if etl is not None:
        ports = etl.get('ports', [])
        new_ports = []
        for p in ports:
            if isinstance(p, str):
                parts = p.split(':')
                if len(parts) == 2:
                    host_port, container_port = parts[0], parts[1]
                    # If container port is 8080 but host port is wrong, fix it
                    if container_port == '8080' or host_port == '8080':
                        new_ports.append('8080:8080')
                    else:
                        new_ports.append(p)
                else:
                    new_ports.append(p)
            else:
                new_ports.append(p)
        etl['ports'] = new_ports

    # Schema-registry service: must expose host 8081 -> container 8081
    sr = services.get('schema-registry')
    if sr is not None:
        ports = sr.get('ports', [])
        new_ports = []
        for p in ports:
            if isinstance(p, str):
                parts = p.split(':')
                if len(parts) == 2:
                    host_port, container_port = parts[0], parts[1]
                    if container_port == '8081' or host_port == '8081':
                        new_ports.append('8081:8081')
                    else:
                        new_ports.append(p)
                else:
                    new_ports.append(p)
            else:
                new_ports.append(p)
        sr['ports'] = new_ports

    return data


def write_yaml(path, data):
    with open(path, 'w') as f:
        yaml.safe_dump(data, f, default_flow_style=False, sort_keys=False, allow_unicode=True)


def write_validate_script(path):
    script = '''
import sys
import yaml

def load_yaml(path):
    with open(path) as f:
        return yaml.safe_load(f) or {}

def validate(path):
    data = load_yaml(path)
    services = data.get('services', {})
    top_volumes = data.get('volumes', {})
    errors = []

    # Check 1: all named volumes declared at top level
    for svc_name, svc in services.items():
        for vol in svc.get('volumes', []):
            if isinstance(vol, str):
                left = vol.split(':')[0]
                if not left.startswith('.') and not left.startswith('/'):
                    if left not in (top_volumes or {}):
                        errors.append(f"Named volume '{left}' in service '{svc_name}' not declared at top level")

    # Check 2: all depends_on use condition: service_healthy
    for svc_name, svc in services.items():
        depends = svc.get('depends_on')
        if isinstance(depends, dict):
            for dep_name, dep_cfg in depends.items():
                cond = (dep_cfg or {}).get('condition', '')
                if cond != 'service_healthy':
                    errors.append(f"Service '{svc_name}' depends_on '{dep_name}' missing condition: service_healthy (got: {cond!r})")
        elif isinstance(depends, list):
            errors.append(f"Service '{svc_name}' depends_on is list form — must be dict with condition: service_healthy")

    # Check 3: no curl in healthcheck commands
    for svc_name, svc in services.items():
        hc = svc.get('healthcheck', {})
        test = (hc or {}).get('test', [])
        if isinstance(test, list):
            if 'curl' in test:
                errors.append(f"Service '{svc_name}' healthcheck uses curl")
        elif isinstance(test, str):
            if 'curl' in test:
                errors.append(f"Service '{svc_name}' healthcheck uses curl")

    # Check 4: correct port mappings
    etl = services.get('etl', {})
    etl_ports = (etl or {}).get('ports', [])
    if '8080:8080' not in [str(p) for p in etl_ports]:
        errors.append(f"ETL service port mapping must be 8080:8080, got: {etl_ports}")

    sr = services.get('schema-registry', {})
    sr_ports = (sr or {}).get('ports', [])
    if '8081:8081' not in [str(p) for p in sr_ports]:
        errors.append(f"schema-registry port mapping must be 8081:8081, got: {sr_ports}")

    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
    else:
        print("All checks passed.")
        sys.exit(0)

if __name__ == '__main__':
    validate('docker-compose-fixed.yaml')
'''
    with open(path, 'w') as f:
        f.write(script.lstrip())


def main():
    data = load_yaml('../environment/data/docker-compose.yaml')
    data = fix_top_level_volumes(data)
    data = fix_depends_on_conditions(data)
    data = fix_curl_in_alpine(data)
    data = fix_port_mappings(data)
    write_yaml('docker-compose-fixed.yaml', data)
    write_validate_script('validate.py')
    print('Written: docker-compose-fixed.yaml')
    print('Written: validate.py')


if __name__ == '__main__':
    main()

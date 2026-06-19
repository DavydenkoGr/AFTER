"""Tests for the S3 logging bucket Terraform configuration."""
import os
import pytest

try:
    import hcl2
    HCL2_AVAILABLE = True
except ImportError:
    HCL2_AVAILABLE = False


def strip_quotes(s):
    """Strip surrounding quotes from hcl2-parsed string values."""
    if isinstance(s, str) and len(s) >= 2 and s.startswith('"') and s.endswith('"'):
        return s[1:-1]
    return s


@pytest.fixture(scope='module')
def cfg():
    if not HCL2_AVAILABLE:
        pytest.skip('python-hcl2 not installed')
    with open('output/main.tf') as f:
        return hcl2.load(f)


@pytest.fixture(scope='module')
def resources(cfg):
    result = {}
    for block in cfg.get('resource', []):
        for rtype, named in block.items():
            rtype_clean = strip_quotes(rtype)
            for name, body in named.items():
                name_clean = strip_quotes(name)
                result[(rtype_clean, name_clean)] = body
    return result


@pytest.fixture(scope='module')
def variables(cfg):
    result = {}
    for block in cfg.get('variable', []):
        for name, body in block.items():
            name_clean = strip_quotes(name)
            result[name_clean] = body
    return result


@pytest.fixture(scope='module')
def outputs(cfg):
    result = {}
    for block in cfg.get('output', []):
        for name, body in block.items():
            name_clean = strip_quotes(name)
            result[name_clean] = body
    return result


@pytest.fixture(scope='module')
def terraform_block(cfg):
    blocks = cfg.get('terraform', [])
    assert len(blocks) >= 1
    return blocks[0]


# --- File existence ---

def test_main_tf_exists():
    assert os.path.isfile('output/main.tf'), 'main.tf was not created'


# --- Terraform block ---

def test_required_version_present(terraform_block):
    assert 'required_version' in terraform_block


def test_required_version_value(terraform_block):
    rv = strip_quotes(terraform_block['required_version'])
    assert '1.6' in rv, f'Expected ~> 1.6 in required_version, got {rv}'


def test_required_providers_aws_source(terraform_block):
    rp = terraform_block.get('required_providers', [{}])
    if isinstance(rp, list):
        rp = rp[0]
    aws_entry = rp.get('aws', {})
    if isinstance(aws_entry, list):
        aws_entry = aws_entry[0]
    source = strip_quotes(aws_entry.get('source', ''))
    assert source == 'hashicorp/aws'


def test_required_providers_aws_version(terraform_block):
    rp = terraform_block.get('required_providers', [{}])
    if isinstance(rp, list):
        rp = rp[0]
    aws_entry = rp.get('aws', {})
    if isinstance(aws_entry, list):
        aws_entry = aws_entry[0]
    version = strip_quotes(aws_entry.get('version', ''))
    assert '5' in version, f'Expected 5.x version pin, got {version}'


# --- Variables ---

def test_bucket_name_variable_exists(variables):
    assert 'bucket_name' in variables, 'variable bucket_name not declared'


def test_bucket_name_variable_type(variables):
    body = variables['bucket_name']
    if isinstance(body, list):
        body = body[0]
    assert strip_quotes(body.get('type', '')) == 'string'


def test_aws_region_variable_exists(variables):
    assert 'aws_region' in variables, 'variable aws_region not declared'


# --- aws_s3_bucket resource ---

def test_aws_s3_bucket_logs_exists(resources):
    assert ('aws_s3_bucket', 'logs') in resources


def test_aws_s3_bucket_uses_var_bucket_name(resources):
    body = resources[('aws_s3_bucket', 'logs')]
    if isinstance(body, list):
        body = body[0]
    bucket_val = body.get('bucket', '')
    assert 'bucket_name' in bucket_val, (
        f'bucket should reference var.bucket_name, got {bucket_val}'
    )


# --- aws_s3_bucket_versioning resource ---

def test_versioning_resource_exists(resources):
    assert ('aws_s3_bucket_versioning', 'logs') in resources


def test_versioning_references_bucket(resources):
    body = resources[('aws_s3_bucket_versioning', 'logs')]
    if isinstance(body, list):
        body = body[0]
    bucket_ref = body.get('bucket', '')
    assert 'aws_s3_bucket' in bucket_ref and 'logs' in bucket_ref, (
        f'versioning bucket should reference aws_s3_bucket.logs, got {bucket_ref}'
    )


def test_versioning_status_enabled(resources):
    body = resources[('aws_s3_bucket_versioning', 'logs')]
    if isinstance(body, list):
        body = body[0]
    vc = body.get('versioning_configuration', [{}])
    if isinstance(vc, list):
        vc = vc[0]
    status = strip_quotes(vc.get('status', ''))
    assert status == 'Enabled', (
        f'versioning_configuration status should be Enabled, got {status}'
    )


# --- aws_s3_bucket_public_access_block resource ---

def test_public_access_block_exists(resources):
    assert ('aws_s3_bucket_public_access_block', 'logs') in resources


def test_public_access_block_references_bucket(resources):
    body = resources[('aws_s3_bucket_public_access_block', 'logs')]
    if isinstance(body, list):
        body = body[0]
    bucket_ref = body.get('bucket', '')
    assert 'aws_s3_bucket' in bucket_ref and 'logs' in bucket_ref


def test_public_access_block_all_flags_true(resources):
    body = resources[('aws_s3_bucket_public_access_block', 'logs')]
    if isinstance(body, list):
        body = body[0]
    flags = [
        'block_public_acls',
        'block_public_policy',
        'ignore_public_acls',
        'restrict_public_buckets',
    ]
    for flag in flags:
        val = body.get(flag)
        assert val is True, f'{flag} should be true, got {val}'


# --- aws_s3_bucket_lifecycle_configuration resource ---

def test_lifecycle_resource_exists(resources):
    assert ('aws_s3_bucket_lifecycle_configuration', 'logs') in resources


def test_lifecycle_references_bucket(resources):
    body = resources[('aws_s3_bucket_lifecycle_configuration', 'logs')]
    if isinstance(body, list):
        body = body[0]
    bucket_ref = body.get('bucket', '')
    assert 'aws_s3_bucket' in bucket_ref and 'logs' in bucket_ref


def test_lifecycle_rule_id(resources):
    body = resources[('aws_s3_bucket_lifecycle_configuration', 'logs')]
    if isinstance(body, list):
        body = body[0]
    rules = body.get('rule', [])
    if not isinstance(rules, list):
        rules = [rules]
    assert len(rules) >= 1
    rule = rules[0]
    if isinstance(rule, list):
        rule = rule[0]
    assert strip_quotes(rule.get('id', '')) == 'log-lifecycle'


def test_lifecycle_rule_status_enabled(resources):
    body = resources[('aws_s3_bucket_lifecycle_configuration', 'logs')]
    if isinstance(body, list):
        body = body[0]
    rules = body.get('rule', [])
    if not isinstance(rules, list):
        rules = [rules]
    rule = rules[0]
    if isinstance(rule, list):
        rule = rule[0]
    assert strip_quotes(rule.get('status', '')) == 'Enabled'


def test_lifecycle_transition_glacier_90_days(resources):
    body = resources[('aws_s3_bucket_lifecycle_configuration', 'logs')]
    if isinstance(body, list):
        body = body[0]
    rules = body.get('rule', [])
    if not isinstance(rules, list):
        rules = [rules]
    rule = rules[0]
    if isinstance(rule, list):
        rule = rule[0]
    transitions = rule.get('transition', [])
    if not isinstance(transitions, list):
        transitions = [transitions]
    assert len(transitions) >= 1
    t = transitions[0]
    if isinstance(t, list):
        t = t[0]
    storage_class = strip_quotes(t.get('storage_class', ''))
    assert storage_class == 'GLACIER', (
        f'Expected GLACIER storage class, got {storage_class}'
    )
    assert int(t.get('days', 0)) == 90, (
        f'Expected 90 days for GLACIER transition, got {t.get("days")}'
    )


def test_lifecycle_expiration_365_days(resources):
    body = resources[('aws_s3_bucket_lifecycle_configuration', 'logs')]
    if isinstance(body, list):
        body = body[0]
    rules = body.get('rule', [])
    if not isinstance(rules, list):
        rules = [rules]
    rule = rules[0]
    if isinstance(rule, list):
        rule = rule[0]
    expiration = rule.get('expiration', [{}])
    if isinstance(expiration, list):
        expiration = expiration[0]
    assert int(expiration.get('days', 0)) == 365, (
        f'Expected 365 days for expiration, got {expiration.get("days")}'
    )


# --- Output ---

def test_bucket_arn_output_exists(outputs):
    assert 'bucket_arn' in outputs, 'output bucket_arn not declared'


def test_bucket_arn_output_value(outputs):
    body = outputs['bucket_arn']
    if isinstance(body, list):
        body = body[0]
    val = body.get('value', '')
    assert 'aws_s3_bucket' in val and 'logs' in val and 'arn' in val, (
        f'bucket_arn output should reference aws_s3_bucket.logs.arn, got {val}'
    )


# --- Provider ---

def test_provider_aws_region_from_variable(cfg):
    providers = {}
    for block in cfg.get('provider', []):
        for pname, pbody in block.items():
            pname_clean = strip_quotes(pname)
            providers[pname_clean] = pbody
    assert 'aws' in providers
    aws_body = providers['aws']
    if isinstance(aws_body, list):
        aws_body = aws_body[0]
    region_val = aws_body.get('region', '')
    assert 'aws_region' in region_val, (
        f'provider aws region should reference var.aws_region, got {region_val}'
    )


# --- Structural: four separate resource blocks ---

def test_four_separate_resource_blocks(resources):
    expected = [
        ('aws_s3_bucket', 'logs'),
        ('aws_s3_bucket_versioning', 'logs'),
        ('aws_s3_bucket_public_access_block', 'logs'),
        ('aws_s3_bucket_lifecycle_configuration', 'logs'),
    ]
    for key in expected:
        assert key in resources, f'Missing resource block {key}'


def test_no_inline_versioning_in_bucket(resources):
    """The aws_s3_bucket block itself should not contain a versioning sub-block."""
    body = resources[('aws_s3_bucket', 'logs')]
    if isinstance(body, list):
        body = body[0]
    assert 'versioning' not in body, (
        'versioning should be a separate resource, not inline in aws_s3_bucket'
    )

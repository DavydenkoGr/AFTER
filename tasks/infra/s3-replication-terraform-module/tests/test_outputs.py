#!/usr/bin/env python3
"""Tests for the aliased multi-region S3 replication Terraform module."""
import os
import pytest

try:
    import hcl2
    HCL2_AVAILABLE = True
except ImportError:
    HCL2_AVAILABLE = False


@pytest.fixture(scope='session')
def main_tf_content():
    """Read main.tf content."""
    with open('output/main.tf', 'r') as f:
        return f.read()


@pytest.fixture(scope='session')
def parsed_hcl():
    """Parse main.tf with python-hcl2."""
    if not HCL2_AVAILABLE:
        pytest.skip('python-hcl2 not installed')
    with open('output/main.tf', 'r') as f:
        return hcl2.load(f)


@pytest.fixture(scope='session')
def resources(parsed_hcl):
    """Extract all resources as a dict keyed by (type, name)."""
    result = {}
    for block in parsed_hcl.get('resource', []):
        for rtype, named in block.items():
            for name, body in named.items():
                # Strip surrounding quotes if present (python-hcl2 quirk)
                clean_name = name.strip('"')
                clean_rtype = rtype.strip('"')
                result[(clean_rtype, clean_name)] = body
    return result


@pytest.fixture(scope='session')
def providers(parsed_hcl):
    """Extract all provider blocks."""
    result = []
    for block in parsed_hcl.get('provider', []):
        for pname, configs in block.items():
            clean_pname = pname.strip('"')
            if isinstance(configs, list):
                for cfg in configs:
                    result.append((clean_pname, cfg))
            else:
                result.append((clean_pname, configs))
    return result


@pytest.fixture(scope='session')
def outputs(parsed_hcl):
    """Extract all output blocks."""
    result = {}
    for block in parsed_hcl.get('output', []):
        for oname, body in block.items():
            # Strip surrounding quotes if present (python-hcl2 quirk)
            clean_name = oname.strip('"')
            result[clean_name] = body
    return result


def strip_val(v):
    """Strip surrounding quotes from a value (python-hcl2 quirk)."""
    if isinstance(v, list):
        v = v[0]
    if isinstance(v, str):
        v = v.strip('"')
    return v


def test_main_tf_file_exists():
    """main.tf must exist in output directory."""
    assert os.path.isfile('output/main.tf'), 'main.tf was not created'


def test_main_tf_not_empty(main_tf_content):
    """main.tf must not be empty."""
    assert len(main_tf_content.strip()) > 0


def test_hcl_parseable(parsed_hcl):
    """main.tf must be parseable by python-hcl2."""
    assert parsed_hcl is not None


def test_terraform_block_exists(parsed_hcl):
    """A terraform block must be present."""
    assert 'terraform' in parsed_hcl


def test_required_providers_aws(parsed_hcl):
    """hashicorp/aws must be declared as a required provider."""
    tf_blocks = parsed_hcl.get('terraform', [])
    found = False
    for block in tf_blocks:
        rp = block.get('required_providers', [])
        if isinstance(rp, list):
            for item in rp:
                if 'aws' in item:
                    aws_cfg = item['aws']
                    if isinstance(aws_cfg, list):
                        aws_cfg = aws_cfg[0]
                    src = aws_cfg.get('source', '')
                    if 'hashicorp/aws' in src:
                        found = True
        elif isinstance(rp, dict):
            if 'aws' in rp:
                found = True
    assert found, 'hashicorp/aws not found in required_providers'


def test_two_aws_provider_blocks(providers):
    """There must be exactly two aws provider blocks."""
    aws_providers = [p for p in providers if p[0] == 'aws']
    assert len(aws_providers) == 2, f'Expected 2 aws providers, got {len(aws_providers)}'


def test_default_provider_us_east_1(providers):
    """Default aws provider must target us-east-1."""
    aws_providers = [p for p in providers if p[0] == 'aws']
    default_providers = [cfg for _, cfg in aws_providers if 'alias' not in cfg]
    assert len(default_providers) >= 1
    region = strip_val(default_providers[0].get('region', ''))
    assert 'us-east-1' in str(region)


def test_aliased_provider_us_west(providers):
    """Aliased aws provider must have alias=us_west and target us-west-2."""
    aws_providers = [p for p in providers if p[0] == 'aws']
    aliased = [cfg for _, cfg in aws_providers if 'alias' in cfg]
    assert len(aliased) >= 1, 'No aliased aws provider found'
    alias_val = strip_val(aliased[0]['alias'])
    assert alias_val == 'us_west', f'Expected alias=us_west, got {alias_val}'
    region = strip_val(aliased[0].get('region', ''))
    assert 'us-west-2' in str(region)


def test_primary_s3_bucket_exists(resources):
    """aws_s3_bucket.primary must exist."""
    assert ('aws_s3_bucket', 'primary') in resources


def test_primary_bucket_name(resources):
    """Primary bucket must be named primary-replication-bucket."""
    body = resources[('aws_s3_bucket', 'primary')]
    bucket = strip_val(body.get('bucket', ''))
    assert bucket == 'primary-replication-bucket'


def test_replica_s3_bucket_exists(resources):
    """aws_s3_bucket.replica must exist."""
    assert ('aws_s3_bucket', 'replica') in resources


def test_replica_bucket_name(resources):
    """Replica bucket must be named replica-replication-bucket."""
    body = resources[('aws_s3_bucket', 'replica')]
    bucket = strip_val(body.get('bucket', ''))
    assert bucket == 'replica-replication-bucket'


def test_replica_bucket_uses_aliased_provider(resources):
    """Replica bucket must reference the aliased provider."""
    body = resources[('aws_s3_bucket', 'replica')]
    provider = strip_val(body.get('provider', ''))
    assert 'us_west' in str(provider), f'Replica bucket provider should reference us_west, got: {provider}'


def test_primary_versioning_exists(resources):
    """aws_s3_bucket_versioning.primary must exist."""
    assert ('aws_s3_bucket_versioning', 'primary') in resources


def test_primary_versioning_enabled(resources):
    """Primary versioning must have status Enabled."""
    body = resources[('aws_s3_bucket_versioning', 'primary')]
    vc = body.get('versioning_configuration', [])
    if isinstance(vc, list):
        vc = vc[0]
    status = strip_val(vc.get('status', ''))
    assert status == 'Enabled'


def test_replica_versioning_exists(resources):
    """aws_s3_bucket_versioning.replica must exist."""
    assert ('aws_s3_bucket_versioning', 'replica') in resources


def test_replica_versioning_uses_aliased_provider(resources):
    """Replica versioning must reference the aliased provider."""
    body = resources[('aws_s3_bucket_versioning', 'replica')]
    provider = strip_val(body.get('provider', ''))
    assert 'us_west' in str(provider)


def test_replica_versioning_enabled(resources):
    """Replica versioning must have status Enabled."""
    body = resources[('aws_s3_bucket_versioning', 'replica')]
    vc = body.get('versioning_configuration', [])
    if isinstance(vc, list):
        vc = vc[0]
    status = strip_val(vc.get('status', ''))
    assert status == 'Enabled'


def test_iam_role_exists(resources):
    """aws_iam_role.replication must exist."""
    assert ('aws_iam_role', 'replication') in resources


def test_iam_role_name(resources):
    """IAM role must be named s3-replication-role."""
    body = resources[('aws_iam_role', 'replication')]
    name = strip_val(body.get('name', ''))
    assert name == 's3-replication-role'


def test_iam_role_assume_policy_s3_service(main_tf_content):
    """IAM assume-role policy must reference s3.amazonaws.com."""
    assert 's3.amazonaws.com' in main_tf_content


def test_iam_role_policy_exists(resources):
    """aws_iam_role_policy.replication must exist."""
    assert ('aws_iam_role_policy', 'replication') in resources


def test_iam_role_policy_name(resources):
    """IAM role policy must be named s3-replication-policy."""
    body = resources[('aws_iam_role_policy', 'replication')]
    name = strip_val(body.get('name', ''))
    assert name == 's3-replication-policy'


def test_replication_configuration_exists(resources):
    """aws_s3_bucket_replication_configuration.primary must exist."""
    assert ('aws_s3_bucket_replication_configuration', 'primary') in resources


def test_replication_configuration_references_role(main_tf_content):
    """Replication configuration must reference the IAM role ARN."""
    assert 'aws_iam_role.replication.arn' in main_tf_content


def test_replication_configuration_references_replica_bucket(main_tf_content):
    """Replication configuration must reference the replica bucket ARN."""
    assert 'aws_s3_bucket.replica.arn' in main_tf_content


def test_replication_rule_status_enabled(main_tf_content):
    """Replication rule must have status Enabled."""
    # Check that Enabled appears in context of replication config
    assert 'Enabled' in main_tf_content


def test_replication_destination_storage_class(main_tf_content):
    """Replication destination must specify STANDARD storage class."""
    assert 'STANDARD' in main_tf_content


def test_output_primary_bucket_arn_exists(outputs):
    """Output primary_bucket_arn must be declared."""
    assert 'primary_bucket_arn' in outputs


def test_output_replica_bucket_arn_exists(outputs):
    """Output replica_bucket_arn must be declared."""
    assert 'replica_bucket_arn' in outputs


def test_output_primary_bucket_arn_value(outputs):
    """primary_bucket_arn output must reference primary bucket ARN."""
    body = outputs['primary_bucket_arn']
    value = strip_val(body.get('value', ''))
    assert 'primary' in str(value) and 'arn' in str(value).lower()


def test_output_replica_bucket_arn_value(outputs):
    """replica_bucket_arn output must reference replica bucket ARN."""
    body = outputs['replica_bucket_arn']
    value = strip_val(body.get('value', ''))
    assert 'replica' in str(value) and 'arn' in str(value).lower()


def test_iam_policy_replication_actions(main_tf_content):
    """IAM policy must include core replication actions."""
    assert 'ReplicateObject' in main_tf_content
    assert 'ReplicateDelete' in main_tf_content
    assert 'ReplicateTags' in main_tf_content


def test_iam_policy_source_actions(main_tf_content):
    """IAM policy must include source bucket read actions."""
    assert 'GetReplicationConfiguration' in main_tf_content or 'ListBucket' in main_tf_content

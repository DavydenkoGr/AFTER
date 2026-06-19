#!/usr/bin/env python3
"""Tests for the EC2 web server Terraform configuration."""

import os
import pytest

try:
    import hcl2
except ImportError:
    pytest.skip("python-hcl2 not installed", allow_module_level=True)


@pytest.fixture(scope="module")
def tf_config():
    """Parse the generated main.tf file."""
    with open('output/main.tf') as f:
        return hcl2.load(f)


def _strip_quotes(key):
    """Strip surrounding quotes from a key if present."""
    if isinstance(key, str) and key.startswith('"') and key.endswith('"'):
        return key[1:-1]
    return key


@pytest.fixture(scope="module")
def resources(tf_config):
    """Extract resources as a dict keyed by (type, name)."""
    result = {}
    for block in tf_config.get('resource', []):
        for rtype, named in block.items():
            rtype = _strip_quotes(rtype)
            for name, body in named.items():
                name = _strip_quotes(name)
                result[(rtype, name)] = body
    return result


@pytest.fixture(scope="module")
def variables(tf_config):
    """Extract variables as a dict keyed by name."""
    result = {}
    for block in tf_config.get('variable', []):
        for vname, body in block.items():
            vname = _strip_quotes(vname)
            result[vname] = body
    return result


@pytest.fixture(scope="module")
def outputs(tf_config):
    """Extract outputs as a dict keyed by name."""
    result = {}
    for block in tf_config.get('output', []):
        for oname, body in block.items():
            oname = _strip_quotes(oname)
            result[oname] = body
    return result


@pytest.fixture(scope="module")
def providers(tf_config):
    """Extract providers."""
    result = {}
    for block in tf_config.get('provider', []):
        for pname, body in block.items():
            pname = _strip_quotes(pname)
            result[pname] = body
    return result


def test_main_tf_file_exists():
    """main.tf must be present in the output artifacts."""
    assert os.path.isfile('output/main.tf'), "main.tf was not created"


def test_main_tf_is_parseable(tf_config):
    """main.tf must be valid HCL parseable by python-hcl2."""
    assert tf_config is not None


def test_aws_provider_declared(providers):
    """An AWS provider block must be declared."""
    assert 'aws' in providers, "No 'aws' provider block found"


def test_aws_provider_version_pinned(tf_config):
    """AWS provider must be pinned to major version 5."""
    for block in tf_config.get('terraform', []):
        rp = block.get('required_providers', {})
        if isinstance(rp, list):
            rp = rp[0] if rp else {}
        aws_cfg = rp.get('aws', {})
        if isinstance(aws_cfg, list):
            aws_cfg = aws_cfg[0] if aws_cfg else {}
        version = aws_cfg.get('version', '')
        assert '5' in version, f"AWS provider version should pin to ~> 5.0, got: {version}"
        return
    pytest.fail("No terraform block found")


def test_five_variables_declared(variables):
    """Exactly five variables must be declared."""
    assert len(variables) == 5, f"Expected 5 variables, got {len(variables)}: {list(variables.keys())}"


def test_variable_name_exists(variables):
    """Variable 'name' must be declared."""
    assert 'name' in variables


def test_variable_instance_type_exists(variables):
    """Variable 'instance_type' must be declared."""
    assert 'instance_type' in variables


def test_variable_subnet_id_exists(variables):
    """Variable 'subnet_id' must be declared."""
    assert 'subnet_id' in variables


def test_variable_vpc_id_exists(variables):
    """Variable 'vpc_id' must be declared."""
    assert 'vpc_id' in variables


def test_variable_ami_id_exists(variables):
    """Variable 'ami_id' must be declared."""
    assert 'ami_id' in variables


def test_security_group_web_exists(resources):
    """Security group named 'web' must exist."""
    assert ('aws_security_group', 'web') in resources


def test_security_group_uses_vpc_id(resources):
    """Security group must reference var.vpc_id."""
    sg = resources[('aws_security_group', 'web')]
    vpc_id_val = sg.get('vpc_id', '')
    assert 'vpc_id' in str(vpc_id_val), f"Security group vpc_id should reference var.vpc_id, got: {vpc_id_val}"


def test_security_group_https_ingress(resources):
    """Security group must have HTTPS (port 443) ingress rule."""
    sg = resources[('aws_security_group', 'web')]
    ingress_blocks = sg.get('ingress', [])
    if not isinstance(ingress_blocks, list):
        ingress_blocks = [ingress_blocks]
    found_443 = False
    for ingress in ingress_blocks:
        if isinstance(ingress, list):
            ingress = ingress[0]
        from_port = ingress.get('from_port', None)
        to_port = ingress.get('to_port', None)
        protocol = ingress.get('protocol', '')
        if (str(from_port) == '443' and str(to_port) == '443' and 'tcp' in str(protocol)):
            found_443 = True
            break
    assert found_443, "Security group must have ingress on port 443 (HTTPS)"


def test_security_group_open_egress(resources):
    """Security group must have open egress rule."""
    sg = resources[('aws_security_group', 'web')]
    egress_blocks = sg.get('egress', [])
    if not isinstance(egress_blocks, list):
        egress_blocks = [egress_blocks]
    found_open = False
    for egress in egress_blocks:
        if isinstance(egress, list):
            egress = egress[0]
        protocol = egress.get('protocol', '')
        cidr = egress.get('cidr_blocks', [])
        if '-1' in str(protocol) and '0.0.0.0/0' in str(cidr):
            found_open = True
            break
    assert found_open, "Security group must have open egress (protocol -1, 0.0.0.0/0)"


def test_iam_role_ec2_exists(resources):
    """IAM role named 'ec2' must exist."""
    assert ('aws_iam_role', 'ec2') in resources


def test_iam_role_assume_role_policy_uses_jsonencode(resources):
    """IAM role assume_role_policy must use jsonencode."""
    role = resources[('aws_iam_role', 'ec2')]
    policy_val = str(role.get('assume_role_policy', ''))
    assert 'jsonencode' in policy_val, f"assume_role_policy should use jsonencode, got: {policy_val}"


def test_iam_role_ec2_service_principal(resources):
    """IAM role must trust ec2.amazonaws.com."""
    role = resources[('aws_iam_role', 'ec2')]
    policy_val = str(role.get('assume_role_policy', ''))
    assert 'ec2.amazonaws.com' in policy_val, "IAM role must trust ec2.amazonaws.com"


def test_iam_role_policy_attachment_exists(resources):
    """IAM role policy attachment named 'ec2_ssm' must exist."""
    assert ('aws_iam_role_policy_attachment', 'ec2_ssm') in resources


def test_iam_role_policy_attachment_ssm_arn(resources):
    """Policy attachment must use AmazonSSMManagedInstanceCore ARN."""
    attachment = resources[('aws_iam_role_policy_attachment', 'ec2_ssm')]
    policy_arn = str(attachment.get('policy_arn', ''))
    assert 'AmazonSSMManagedInstanceCore' in policy_arn, \
        f"Policy ARN should be AmazonSSMManagedInstanceCore, got: {policy_arn}"


def test_iam_instance_profile_ec2_exists(resources):
    """IAM instance profile named 'ec2' must exist."""
    assert ('aws_iam_instance_profile', 'ec2') in resources


def test_iam_instance_profile_references_role(resources):
    """Instance profile must reference the ec2 IAM role."""
    profile = resources[('aws_iam_instance_profile', 'ec2')]
    role_val = str(profile.get('role', ''))
    assert 'ec2' in role_val, f"Instance profile must reference the ec2 role, got: {role_val}"


def test_ec2_instance_web_exists(resources):
    """EC2 instance named 'web' must exist."""
    assert ('aws_instance', 'web') in resources


def test_ec2_instance_uses_ami_variable(resources):
    """EC2 instance ami must reference var.ami_id."""
    instance = resources[('aws_instance', 'web')]
    ami_val = str(instance.get('ami', ''))
    assert 'ami_id' in ami_val, f"EC2 instance ami should reference var.ami_id, got: {ami_val}"


def test_ec2_instance_uses_instance_type_variable(resources):
    """EC2 instance instance_type must reference var.instance_type."""
    instance = resources[('aws_instance', 'web')]
    it_val = str(instance.get('instance_type', ''))
    assert 'instance_type' in it_val, f"EC2 instance_type should reference var.instance_type, got: {it_val}"


def test_ec2_instance_uses_subnet_id_variable(resources):
    """EC2 instance subnet_id must reference var.subnet_id."""
    instance = resources[('aws_instance', 'web')]
    subnet_val = str(instance.get('subnet_id', ''))
    assert 'subnet_id' in subnet_val, f"EC2 subnet_id should reference var.subnet_id, got: {subnet_val}"


def test_ec2_instance_has_security_group(resources):
    """EC2 instance must reference the web security group via vpc_security_group_ids."""
    instance = resources[('aws_instance', 'web')]
    sg_ids = str(instance.get('vpc_security_group_ids', ''))
    assert 'aws_security_group' in sg_ids or 'web' in sg_ids, \
        f"EC2 instance must reference the web security group, got: {sg_ids}"


def test_ec2_instance_has_instance_profile(resources):
    """EC2 instance must reference the IAM instance profile."""
    instance = resources[('aws_instance', 'web')]
    profile_val = str(instance.get('iam_instance_profile', ''))
    assert 'aws_iam_instance_profile' in profile_val or 'ec2' in profile_val, \
        f"EC2 instance must reference the IAM instance profile, got: {profile_val}"


def test_output_instance_id_exists(outputs):
    """Output 'instance_id' must be declared."""
    assert 'instance_id' in outputs, f"Output 'instance_id' not found. Outputs: {list(outputs.keys())}"


def test_output_instance_id_references_web_instance(outputs):
    """Output 'instance_id' must reference the web EC2 instance's id."""
    output = outputs['instance_id']
    value = str(output.get('value', ''))
    assert 'aws_instance' in value and 'web' in value and 'id' in value, \
        f"instance_id output should reference aws_instance.web.id, got: {value}"


def test_exactly_one_output(outputs):
    """Exactly one output must be declared."""
    assert len(outputs) == 1, f"Expected exactly 1 output, got {len(outputs)}: {list(outputs.keys())}"

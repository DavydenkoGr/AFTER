#!/usr/bin/env python3
"""Generate input CSV files for Terraform module dependency graph task."""
import csv
import random
from pathlib import Path

random.seed(42)

# Ensure environment/data/ exists
data_dir = Path("environment/data")
data_dir.mkdir(parents=True, exist_ok=True)

# Define modules
modules = [
    ("mod-001", "networking", "VPC and subnet configuration"),
    ("mod-002", "security_groups", "Firewall rules and security groups"),
    ("mod-003", "database", "RDS database cluster"),
    ("mod-004", "compute", "EC2 instances and autoscaling"),
    ("mod-005", "load_balancer", "Application load balancer"),
    ("mod-006", "monitoring", "CloudWatch dashboards and alarms"),
    ("mod-007", "storage", "S3 buckets and policies"),
    ("mod-008", "iam", "IAM roles and policies"),
]

# Define outputs per module
module_outputs = [
    # networking outputs
    ("mod-001", "vpc_id", "The VPC identifier"),
    ("mod-001", "subnet_ids", "List of subnet IDs"),
    ("mod-001", "availability_zones", "List of AZs"),
    # security_groups outputs
    ("mod-002", "sg_web_id", "Web tier security group ID"),
    ("mod-002", "sg_db_id", "Database security group ID"),
    ("mod-002", "sg_lb_id", "Load balancer security group ID"),
    # database outputs
    ("mod-003", "db_endpoint", "Database connection endpoint"),
    ("mod-003", "db_port", "Database port number"),
    ("mod-003", "db_name", "Database name"),
    # compute outputs
    ("mod-004", "instance_ids", "List of EC2 instance IDs"),
    ("mod-004", "asg_name", "Autoscaling group name"),
    # load_balancer outputs
    ("mod-005", "lb_dns_name", "Load balancer DNS name"),
    ("mod-005", "lb_arn", "Load balancer ARN"),
    # monitoring outputs
    ("mod-006", "dashboard_url", "CloudWatch dashboard URL"),
    # storage outputs
    ("mod-007", "bucket_name", "S3 bucket name"),
    ("mod-007", "bucket_arn", "S3 bucket ARN"),
    # iam outputs
    ("mod-008", "role_arn", "IAM role ARN"),
    ("mod-008", "instance_profile_arn", "EC2 instance profile ARN"),
]

# Define inputs per module
# Format: (module_id, variable_name, source_ref)
module_inputs = [
    # networking: no inter-module deps
    ("mod-001", "region", "var.region"),
    ("mod-001", "cidr_block", "var.cidr_block"),
    ("mod-001", "environment", "var.environment"),

    # security_groups: depends on networking
    ("mod-002", "vpc_id", "module.networking.vpc_id"),
    ("mod-002", "environment", "var.environment"),

    # iam: no inter-module deps
    ("mod-008", "environment", "var.environment"),
    ("mod-008", "account_id", "var.account_id"),

    # storage: no inter-module deps
    ("mod-007", "environment", "var.environment"),
    ("mod-007", "bucket_prefix", "var.bucket_prefix"),

    # database: depends on networking and security_groups
    ("mod-003", "vpc_id", "module.networking.vpc_id"),
    ("mod-003", "subnet_ids", "module.networking.subnet_ids"),
    ("mod-003", "security_group_id", "module.security_groups.sg_db_id"),
    ("mod-003", "db_password", "var.db_password"),
    ("mod-003", "environment", "var.environment"),

    # compute: depends on networking, security_groups, iam, storage
    ("mod-004", "vpc_id", "module.networking.vpc_id"),
    ("mod-004", "subnet_ids", "module.networking.subnet_ids"),
    ("mod-004", "security_group_id", "module.security_groups.sg_web_id"),
    ("mod-004", "instance_profile_arn", "module.iam.instance_profile_arn"),
    ("mod-004", "bucket_name", "module.storage.bucket_name"),
    ("mod-004", "instance_type", "var.instance_type"),

    # load_balancer: depends on networking, security_groups, compute
    ("mod-005", "vpc_id", "module.networking.vpc_id"),
    ("mod-005", "subnet_ids", "module.networking.subnet_ids"),
    ("mod-005", "security_group_id", "module.security_groups.sg_lb_id"),
    ("mod-005", "instance_ids", "module.compute.instance_ids"),
    ("mod-005", "environment", "var.environment"),

    # monitoring: depends on compute, load_balancer, database
    ("mod-006", "asg_name", "module.compute.asg_name"),
    ("mod-006", "lb_arn", "module.load_balancer.lb_arn"),
    ("mod-006", "db_endpoint", "module.database.db_endpoint"),
    ("mod-006", "environment", "var.environment"),
    # unresolvable ref (module doesn't exist)
    ("mod-006", "extra_ref", "module.nonexistent.some_output"),
    # local ref (not a module ref)
    ("mod-006", "local_tag", "local.common_tags"),
]

# Write modules.csv
with open(data_dir / "modules.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["module_id", "module_name", "description"])
    writer.writerows(modules)
print("Created modules.csv")

# Write module_outputs.csv
with open(data_dir / "module_outputs.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["module_id", "output_name", "description"])
    writer.writerows(module_outputs)
print("Created module_outputs.csv")

# Write module_inputs.csv
with open(data_dir / "module_inputs.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["module_id", "variable_name", "source_ref"])
    writer.writerows(module_inputs)
print("Created module_inputs.csv")

## Aliased Multi-Region S3 Replication Terraform Module

### Problem Statement

Generate a Terraform root module (a single file named `main.tf`) that sets up cross-region S3 replication between two AWS regions. The configuration must be valid HCL that can be parsed by `python-hcl2`.

### What the module must contain

1. **Provider configuration**: Two AWS provider blocks — one default (region `us-east-1`) and one aliased (region `us-west-2`). Both must be declared with appropriate version constraints in a `terraform` block.

2. **Primary bucket** (`aws_s3_bucket`) in the default region named `primary-replication-bucket`, with versioning enabled via a separate `aws_s3_bucket_versioning` resource.

3. **Replica bucket** (`aws_s3_bucket`) in the aliased region named `replica-replication-bucket`, using the aliased provider, with versioning enabled via a separate `aws_s3_bucket_versioning` resource that also uses the aliased provider.

4. **IAM role** (`aws_iam_role`) named `s3-replication-role` with an assume-role policy that allows the S3 service to assume it. An inline policy (`aws_iam_role_policy`) named `s3-replication-policy` must be attached to this role granting the necessary S3 replication permissions (GetReplicationConfiguration, ListBucket, GetObjectVersionForReplication, GetObjectVersionAcl, GetObjectVersionTagging, ReplicateObject, ReplicateDelete, ReplicateTags).

5. **Replication configuration** (`aws_s3_bucket_replication_configuration`) on the primary bucket that references the IAM role ARN and configures a single rule that replicates to the replica bucket ARN. The rule must have an `id`, a `status` of `Enabled`, an empty `filter` block, and a `destination` block referencing the replica bucket ARN with `storage_class` set to `STANDARD`.

6. **Outputs**: Two output values — `primary_bucket_arn` (the ARN of the primary bucket) and `replica_bucket_arn` (the ARN of the replica bucket).

### Output

Write the configuration to `main.tf`.

### Constraints

- The file must be valid HCL parseable by `python-hcl2`.
- The aliased provider must use the alias value `us_west`.
- Resources targeting the replica region must explicitly reference the aliased provider.
- The IAM assume-role policy must target the `s3.amazonaws.com` service principal.
- All resource logical names, bucket names, role names, and output names must match exactly as specified above.
- The `terraform` block must declare `hashicorp/aws` as a required provider with source and version constraints.
- Do not use any external modules — all resources must be declared inline in `main.tf`.

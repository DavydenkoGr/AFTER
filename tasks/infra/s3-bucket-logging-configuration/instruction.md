## S3 Logging Bucket with Versioning and Lifecycle

Your task is to generate a Terraform configuration file named `main.tf` that provisions an S3 bucket suitable for storing application logs, with the following requirements:

### Requirements

1. **Provider configuration**: Declare the AWS provider with version constraints pinned to the `5.x` major version, and require Terraform engine version `~> 1.6`. The provider should read its region from a variable named `aws_region`.

2. **Input variable**: Declare a variable named `bucket_name` of type `string` that will be used as the S3 bucket name.

3. **S3 Bucket**: Create an `aws_s3_bucket` resource with the logical name `logs`, using `var.bucket_name` as the bucket name.

4. **Versioning**: Enable versioning on the bucket using a **separate** resource block (not an inline block inside the bucket resource). The versioning status must be set to `Enabled`.

5. **Public access block**: Block all public access to the bucket using a dedicated resource block. All four public-access-blocking flags must be set to `true`.

6. **Lifecycle configuration**: Add a lifecycle configuration resource that:
   - Applies to all objects (empty prefix or prefix `""`)
   - Has a rule with `id = "log-lifecycle"` and `status = "Enabled"`
   - Transitions objects to storage class `GLACIER` after `90` days
   - Expires (deletes) objects after `365` days

7. **Output**: Declare an output named `bucket_arn` whose value is the ARN of the `logs` S3 bucket.

### Output

Write the complete configuration to a file named `main.tf`.

### Constraints

- Use exactly the resource type names and argument names that the AWS Terraform provider expects — consult the HCL field guide for naming conventions and block structures.
- All four resources (bucket, versioning, public access block, lifecycle configuration) must be present as separate top-level `resource` blocks.
- The lifecycle rule must reference the bucket via its Terraform resource reference (not a hard-coded string).
- The versioning resource must reference the bucket via its Terraform resource reference.
- The public access block resource must reference the bucket via its Terraform resource reference.
- Do not use inline versioning or lifecycle arguments inside the `aws_s3_bucket` block itself.

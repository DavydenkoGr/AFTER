## EC2 Web Server with IAM Role and SSM Access

Generate a Terraform configuration as one or more `.tf` files that provisions the following AWS infrastructure:

### Resources to create

1. **Security Group** — attached to a given VPC, with:
   - An ingress rule allowing TCP traffic on port 443 from any IPv4 address
   - An egress rule allowing all outbound traffic

2. **IAM Role** — with a trust policy allowing EC2 instances to assume it, using the `ec2.amazonaws.com` service principal

3. **IAM Role Policy Attachment** — attaches the AWS-managed policy `arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore` to the role

4. **IAM Instance Profile** — wraps the IAM role so it can be associated with an EC2 instance

5. **EC2 Instance** — launched with:
   - The AMI, instance type, and subnet specified via input variables
   - The security group created above
   - The instance profile created above
   - A name tag using the project name variable

### Variables

Declare exactly these five input variables (all of type `string`, no defaults required):
- `name` — project name prefix used for naming resources
- `instance_type` — EC2 instance type
- `subnet_id` — ID of the subnet to launch the instance into
- `vpc_id` — ID of the VPC for the security group
- `ami_id` — AMI ID for the EC2 instance

### Output

Declare exactly one output named `instance_id` that exposes the EC2 instance's ID.

### Constraints

- All `.tf` files must be valid HCL parseable by `python-hcl2`
- Use `jsonencode` for the IAM role's assume-role policy
- Resource names (the local Terraform labels) must be: `web` for the security group, `ec2` for the IAM role, `ec2_ssm` for the policy attachment, `ec2` for the instance profile, and `web` for the EC2 instance
- The provider block must declare AWS as the provider
- Pin the AWS provider to major version 5

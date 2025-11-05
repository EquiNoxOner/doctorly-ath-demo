# Task 2: Terraform Infrastructure with Ansible Integration

This solution demonstrates:
1. How to structure Terraform projects for multiple environments and cloud providers
2. A complete Terraform script that creates an EC2 instance, installs Ansible, and executes an Ansible playbook

## Table of Contents
- [Part 1: Multi-Environment Terraform Structure](#part-1-multi-environment-terraform-structure)
- [Part 2: Terraform + Ansible Implementation](#part-2-terraform--ansible-implementation)

---

## Part 1: Multi-Environment Terraform Structure

### Philosophy & Best Practices

A comprehensive guide on structuring Terraform for multiple environments and cloud providers is provided in [`TERRAFORM_STRUCTURE.md`](TERRAFORM_STRUCTURE.md).

### Key Principles

1. **Environment Isolation**: Separate directories for dev/staging/prod
2. **Cloud Provider Separation**: Dedicated directories per provider (AWS/Azure/GCP)
3. **Module Reusability**: Shared, tested modules across environments
4. **State Management**: Remote backends with locking per environment
5. **Security**: Secrets management with external vaults

### Recommended Directory Structure

```
terraform-infrastructure/
├── modules/                    # Reusable infrastructure modules
│   ├── networking/
│   ├── compute/
│   └── database/
├── environments/               # Environment-specific configs
│   ├── dev/
│   │   ├── aws/
│   │   ├── azure/
│   │   └── gcp/
│   ├── staging/
│   └── prod/
├── global/                    # Shared resources
└── scripts/                   # Automation scripts
```

**See [`TERRAFORM_STRUCTURE.md`](TERRAFORM_STRUCTURE.md) for detailed explanations, examples, and workflows.**

---

## Part 2: Terraform + Ansible Implementation

### Overview

This Terraform configuration:
- Creates a VPC with public subnet
- Deploys an Ubuntu EC2 instance
- Configures security groups
- Installs Ansible via user-data script
- Copies and executes an Ansible playbook from Task #1

### Architecture

```
┌─────────────────────────────────────────┐
│           AWS Cloud (VPC)                │
│                                          │
│  ┌────────────────────────────────┐     │
│  │     Public Subnet               │     │
│  │                                 │     │
│  │  ┌──────────────────────────┐  │     │
│  │  │   EC2 Instance           │  │     │
│  │  │   - Ubuntu 22.04         │  │     │
│  │  │   - Ansible installed    │  │     │
│  │  │   - Docker + App         │  │     │
│  │  └──────────────────────────┘  │     │
│  │                                 │     │
│  └────────────────────────────────┘     │
│                                          │
│  Internet Gateway                        │
└─────────────────────────────────────────┘
```

### Files

- `main.tf` - Main Terraform configuration
- `variables.tf` - Input variables
- `outputs.tf` - Output values
- `user-data.sh` - Bootstrap script for Ansible installation
- `terraform.tfvars.example` - Example variable values

## Prerequisites

1. **Terraform**: Version 1.5.0 or higher
```bash
# Install Terraform
wget https://releases.hashicorp.com/terraform/1.6.0/terraform_1.6.0_linux_amd64.zip
unzip terraform_1.6.0_linux_amd64.zip
sudo mv terraform /usr/local/bin/
```

2. **AWS CLI**: Configured with credentials
```bash
# Install AWS CLI
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip awscliv2.zip
sudo ./aws/install

# Configure
aws configure
```

3. **SSH Key Pair**: For EC2 access
```bash
ssh-keygen -t rsa -b 4096 -f ~/.ssh/doctorly_key
```

## Setup Instructions

### 1. Configure Variables

Copy the example file and customize:

```bash
cp terraform.tfvars.example terraform.tfvars
nano terraform.tfvars
```

Edit `terraform.tfvars`:

```hcl
aws_region      = "us-east-1"
environment     = "dev"
project_name    = "doctorly-devops"
instance_type   = "t3.medium"

# Add your SSH public key
ssh_public_key = "ssh-rsa AAAAB3NzaC1yc2E... your_key_here"

# Path to your private key
ssh_private_key_path = "~/.ssh/doctorly_key"

# Path to Ansible playbook (from Task #1)
ansible_playbook_path = "../task1/deploy-stack.yml"

# Restrict SSH access (recommended)
allowed_ssh_cidr = ["YOUR.IP.ADDRESS.HERE/32"]
```

**Important**: Replace placeholders with actual values!

### 2. Initialize Terraform

```bash
cd task2
terraform init
```

This will:
- Download AWS provider
- Initialize backend
- Prepare working directory

### 3. Plan Infrastructure

```bash
terraform plan
```

Review the planned changes:
- VPC, subnet, and networking components
- Security group with rules
- EC2 instance configuration
- Elastic IP

### 4. Apply Configuration

```bash
terraform apply
```

Type `yes` when prompted.

This process takes 5-10 minutes:
1. Creates VPC and networking
2. Launches EC2 instance
3. Installs Ansible via user-data
4. Copies Ansible playbook and roles
5. Executes the playbook
6. Deploys Docker stack with .NET app and PostgreSQL

### 5. Verify Deployment

After successful apply, Terraform outputs important information:

```bash
Outputs:

application_url = "http://54.123.45.67:8080"
instance_public_ip = "54.123.45.67"
ssh_connection_command = "ssh -i ~/.ssh/doctorly_key ubuntu@54.123.45.67"
```

**Connect to instance:**
```bash
ssh -i ~/.ssh/doctorly_key ubuntu@54.123.45.67
```

**Check Docker stack:**
```bash
cd /opt/dotnet-app
sudo docker-compose ps
sudo docker-compose logs
```

**Access application:**
```bash
curl http://<instance-ip>:8080
# Or open in browser: http://<instance-ip>:8080
```

## What Gets Created

### AWS Resources

1. **VPC** (`10.0.0.0/16`)
   - Enables DNS hostnames and resolution
   
2. **Internet Gateway**
   - Provides internet access to public subnet

3. **Public Subnet** (`10.0.1.0/24`)
   - Auto-assigns public IPs
   
4. **Route Table**
   - Routes to internet via IGW

5. **Security Group**
   - Port 22 (SSH)
   - Port 80 (HTTP)
   - Port 443 (HTTPS)
   - Port 8080 (Application)
   - Port 5432 (PostgreSQL - internal)

6. **EC2 Instance**
   - Ubuntu 22.04 LTS
   - Instance type: t3.medium (configurable)
   - 20GB encrypted root volume

7. **Elastic IP**
   - Static public IP address

8. **SSH Key Pair**
   - For secure access

### Software Stack (via Ansible)

After provisioning, the instance runs:
- **Ansible**: Configuration management
- **Docker Engine**: Container runtime
- **Docker Compose**: Multi-container orchestration
- **.NET Core Application**: Sample ASP.NET app
- **PostgreSQL 15**: Database

## Configuration Details

### User Data Script

The `user-data.sh` script:
- Updates system packages
- Installs Python 3 and pip
- Adds Ansible PPA repository
- Installs Ansible
- Installs Docker Python library
- Configures Ansible defaults

### Terraform Provisioners

Three provisioner types are used:

1. **remote-exec** (initial):
   - Waits for cloud-init completion
   - Ensures instance is ready

2. **file**:
   - Copies Ansible playbook
   - Copies roles and templates
   - Transfers from local to EC2

3. **remote-exec** (final):
   - Executes Ansible playbook
   - Deploys Docker stack

## Security Considerations

### For Production

1. **Restrict SSH Access**:
```hcl
allowed_ssh_cidr = ["YOUR_OFFICE_IP/32"]
```

2. **Use AWS Secrets Manager** for sensitive data

3. **Enable VPC Flow Logs**:
```hcl
resource "aws_flow_log" "main" {
  vpc_id          = aws_vpc.main.id
  traffic_type    = "ALL"
  log_destination = aws_cloudwatch_log_group.flow_log.arn
}
```

4. **Implement IAM Roles** instead of access keys

5. **Enable CloudTrail** for audit logging

6. **Use Systems Manager** instead of SSH

7. **Encrypt secrets** with Ansible Vault

## Outputs

After deployment, Terraform provides:

| Output | Description |
|--------|-------------|
| `instance_id` | EC2 instance ID |
| `instance_public_ip` | Public IP (Elastic IP) |
| `instance_public_dns` | Public DNS name |
| `vpc_id` | VPC identifier |
| `security_group_id` | Security group ID |
| `ssh_connection_command` | Ready-to-use SSH command |
| `application_url` | URL to access the app |

## Troubleshooting

### Issue: Terraform times out during provisioning

**Cause**: Network connectivity or slow cloud-init

**Solution**:
```bash
# Check cloud-init status manually
ssh -i ~/.ssh/doctorly_key ubuntu@<ip>
cloud-init status --wait
```

### Issue: Ansible playbook fails

**Cause**: Missing dependencies or permissions

**Solution**:
```bash
# SSH to instance
ssh -i ~/.ssh/doctorly_key ubuntu@<ip>

# Check Ansible installation
ansible --version

# Run playbook manually
cd /tmp
ansible-playbook -i localhost, -c local playbook.yml -vv
```

### Issue: Application not accessible

**Cause**: Security group or Docker not running

**Solution**:
```bash
# Check security group rules in AWS Console
# Verify Docker containers
sudo docker ps
sudo docker-compose -f /opt/dotnet-app/docker-compose.yml ps
```

### Issue: SSH connection refused

**Cause**: Incorrect key or security group

**Solution**:
```bash
# Verify key permissions
chmod 600 ~/.ssh/doctorly_key

# Check security group allows your IP
aws ec2 describe-security-groups --group-ids <sg-id>
```

## Cost Estimation

Approximate AWS costs (us-east-1):

| Resource | Monthly Cost |
|----------|--------------|
| t3.medium EC2 (730 hrs) | ~$30 |
| 20GB EBS gp3 | ~$1.60 |
| Elastic IP (attached) | Free |
| Data transfer (1GB out) | ~$0.09 |
| **Total** | **~$32/month** |

### Cost Optimization

```hcl
# Use smaller instance for dev
instance_type = "t3.small"  # ~$15/month

# Or use spot instances
resource "aws_spot_instance_request" "app_server" {
  # 70% cost savings
}
```

## Cleanup

To destroy all resources:

```bash
terraform destroy
```

Type `yes` to confirm.

This removes:
- EC2 instance
- Elastic IP
- Security group
- Networking components
- SSH key pair

**Note**: Make sure to back up any important data before destroying!

## Advanced Features

### Enable Remote State

Create `backend.tf`:

```hcl
terraform {
  backend "s3" {
    bucket         = "my-terraform-state-bucket"
    key            = "doctorly/dev/terraform.tfstate"
    region         = "us-east-1"
    encrypt        = true
    dynamodb_table = "terraform-state-lock"
  }
}
```

### Add Monitoring

```hcl
resource "aws_cloudwatch_metric_alarm" "cpu" {
  alarm_name          = "high-cpu"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "CPUUtilization"
  namespace           = "AWS/EC2"
  period              = "120"
  statistic           = "Average"
  threshold           = "80"
  alarm_description   = "This metric monitors ec2 cpu utilization"
  alarm_actions       = [aws_sns_topic.alerts.arn]

  dimensions = {
    InstanceId = aws_instance.app_server.id
  }
}
```

## Integration with Task #1

This Terraform configuration automatically:
1. Copies the Ansible playbook from Task #1
2. Copies all roles and templates
3. Executes the playbook on the EC2 instance
4. Deploys the complete Docker stack

The result is a fully functional .NET Core application with PostgreSQL database running in AWS.

## Next Steps

- [ ] Add auto-scaling group
- [ ] Implement load balancer
- [ ] Add RDS for production database
- [ ] Set up Route53 DNS
- [ ] Implement CI/CD integration
- [ ] Add backup automation
- [ ] Configure CloudWatch logs

## References

- [Terraform AWS Provider](https://registry.terraform.io/providers/hashicorp/aws/latest/docs)
- [Ansible Documentation](https://docs.ansible.com/)
- [AWS EC2 Best Practices](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-best-practices.html)

## License

This is a technical task submission for Doctorly DevOps position.

## Author

DevOps Technical Task - Task #2

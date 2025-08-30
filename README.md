# Terraform Infrastructure Analyzer

This tool helps you analyze and visualize your AWS infrastructure defined in Terraform by extracting information from a Terraform state file in JSON format.

## Overview

The Terraform Infrastructure Analyzer provides:

1. A comprehensive list of all AWS services and resources used in your Terraform configuration
2. Categorization of resources by AWS service
3. Summary statistics about your infrastructure
4. Detailed information about each resource including IDs, ARNs, and other properties

## Prerequisites

- Python 3.6+
- Terraform CLI installed
- AWS infrastructure managed by Terraform

## How to Use

### Step 1: Generate the Terraform JSON File

First, you need to export your Terraform state to a JSON file. Navigate to your Terraform project directory and run:

```bash
# Make sure you're in the directory containing your Terraform configuration
cd /path/to/your/terraform/project

# Initialize Terraform (if not already done)
terraform init

# Generate the JSON representation of your Terraform state
terraform show -json > terraform.json
```

This command will create a `terraform.json` file containing a detailed representation of your current Terraform state.

### Step 2: Run the Analysis Script

Once you have the JSON file, you can run the analysis script:

```bash
# Make the script executable
chmod +x aws_terraform_analyzer.py

# Run the script
python3 aws_terraform_analyzer.py
```

The script will analyze the `terraform.json` file in the current directory and output a detailed breakdown of your AWS infrastructure.

### Step 3: Review the Output

The script will display:

- A list of all AWS services used
- Details of each resource categorized by service
- Unique resource types used in your infrastructure
- Terraform outputs defined in your configuration
- Summary statistics

### Step 4: Generate a Markdown Summary (Optional)

You can also generate a more concise, human-readable summary in Markdown format:

```bash
# Create a markdown summary
python3 -c "
import json
from collections import defaultdict

# Load the terraform.json file
with open('terraform.json', 'r') as f:
    data = json.load(f)

# Create a markdown summary
with open('terraform_summary.md', 'w') as f:
    f.write('# AWS Infrastructure Summary\n\n')
    f.write(f'Terraform Version: {data.get(\"terraform_version\", \"Unknown\")}\n\n')
    
    # Count resources by service
    services = defaultdict(int)
    if 'values' in data and 'root_module' in data['values']:
        resources = data['values']['root_module'].get('resources', [])
        for resource in resources:
            resource_type = resource.get('type', '')
            if resource_type.startswith('aws_'):
                service = resource_type.replace('aws_', '').split('_')[0].upper()
                services[service] += 1
    
    f.write('## AWS Services Used\n\n')
    for service, count in sorted(services.items()):
        f.write(f'- **{service}**: {count} resources\n')
    
    f.write('\n## Key Resources\n\n')
    # Add more details as needed
"
```

## Customization

You can modify the `aws_terraform_analyzer.py` script to:

- Add more detailed analysis of specific resource types
- Export the analysis to different formats (CSV, JSON, etc.)
- Filter resources based on specific criteria
- Add visualization of resource relationships

## Example Output

The script generates output similar to:

```
================================================================================
TERRAFORM CONFIGURATION ANALYSIS
================================================================================
Terraform Version: 1.9.3
Format Version: 1.0

================================================================================
AWS SERVICES AND RESOURCES USED
================================================================================

EC2 Service (7 resources):
----------------------------------------
  • [DATA] aws_availability_zones.available
  • [MANAGED] aws_eip.dev_ec2_eip
  • [MANAGED] aws_eip.gpu_ec2_eip
  ...

IAM Service (7 resources):
----------------------------------------
  • [MANAGED] aws_iam_instance_profile.instance_profile
  • [MANAGED] aws_iam_policy.dev_role_policy
  ...

================================================================================
SUMMARY STATISTICS
================================================================================
Total Resources: 57
Total AWS Services Used: 10
Total Unique AWS Resource Types: 25
```

## Troubleshooting

- **File not found error**: Make sure you're running the script in the same directory as your `terraform.json` file
- **JSON parsing error**: Verify that your `terraform.json` file is valid by running `jq . terraform.json` (requires jq)
- **Missing resources**: Ensure you've run `terraform init` and that your Terraform state is up-to-date

## License

This project is licensed under the MIT License - see the LICENSE file for details.

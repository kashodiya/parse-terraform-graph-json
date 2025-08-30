#!/usr/bin/env python3
"""
Analyze terraform.json file to extract all AWS services/objects used or created.
Based on terraform show -json output format.
"""

import json
from collections import defaultdict
from typing import Dict, List, Set

def load_terraform_json(filepath: str) -> dict:
    """Load the terraform.json file."""
    with open(filepath, 'r') as f:
        return json.load(f)

def extract_aws_resources(data: dict) -> Dict[str, List[dict]]:
    """Extract all AWS resources from terraform data."""
    aws_resources = defaultdict(list)
    
    # Process resources in root module
    if 'values' in data and 'root_module' in data['values']:
        resources = data['values']['root_module'].get('resources', [])
        
        for resource in resources:
            # Get resource type and name
            resource_type = resource.get('type', '')
            resource_name = resource.get('name', '')
            resource_mode = resource.get('mode', '')
            
            # Check if it's an AWS resource
            if resource_type.startswith('aws_') or (resource_mode == 'data' and 'aws_' in resource_type):
                # Extract service name from resource type
                service_name = resource_type.replace('data.aws_', '').replace('aws_', '').split('_')[0]
                
                # Map common prefixes to AWS service names
                service_mapping = {
                    'eip': 'EC2',
                    'instance': 'EC2',
                    'security': 'EC2',
                    'subnet': 'VPC',
                    'vpc': 'VPC',
                    'route': 'VPC',
                    'internet': 'VPC',
                    'iam': 'IAM',
                    's3': 'S3',
                    'lambda': 'Lambda',
                    'scheduler': 'EventBridge',
                    'key': 'EC2',
                    'availability': 'EC2',
                    'caller': 'STS',
                    'region': 'General'
                }
                
                service = service_mapping.get(service_name, service_name.upper())
                
                # Create resource entry
                resource_entry = {
                    'type': resource_type,
                    'name': resource_name,
                    'mode': resource_mode,
                    'address': resource.get('address', '')
                }
                
                # Add values if available
                if 'values' in resource:
                    values = resource['values']
                    if 'id' in values:
                        resource_entry['id'] = values['id']
                    if 'arn' in values:
                        resource_entry['arn'] = values['arn']
                
                aws_resources[service].append(resource_entry)
        
        # Process child modules
        if 'child_modules' in data['values']['root_module']:
            for module in data['values']['root_module']['child_modules']:
                module_resources = module.get('resources', [])
                for resource in module_resources:
                    resource_type = resource.get('type', '')
                    if resource_type.startswith('aws_'):
                        service_name = resource_type.replace('aws_', '').split('_')[0]
                        service = service_name.upper()
                        
                        resource_entry = {
                            'type': resource_type,
                            'name': resource.get('name', ''),
                            'module': module.get('address', ''),
                            'address': resource.get('address', '')
                        }
                        
                        if 'values' in resource:
                            values = resource['values']
                            if 'id' in values:
                                resource_entry['id'] = values['id']
                        
                        aws_resources[service].append(resource_entry)
    
    return dict(aws_resources)

def analyze_outputs(data: dict) -> Dict[str, dict]:
    """Analyze outputs in the terraform state"""
    outputs = {}
    
    if 'values' in data and 'outputs' in data['values']:
        for name, details in data['values']['outputs'].items():
            outputs[name] = {
                'value': details.get('value'),
                'type': details.get('type'),
                'sensitive': details.get('sensitive', False)
            }
    
    return outputs

def get_unique_resource_types(data: dict) -> Dict[str, Set[str]]:
    """Get all unique AWS resource types categorized."""
    resource_types = {
        'data_sources': set(),
        'managed_resources': set()
    }
    
    if 'values' in data and 'root_module' in data['values']:
        resources = data['values']['root_module'].get('resources', [])
        
        for resource in resources:
            resource_type = resource.get('type', '')
            resource_mode = resource.get('mode', '')
            
            if resource_type.startswith('aws_') or 'aws_' in resource_type:
                if resource_mode == 'data':
                    resource_types['data_sources'].add(resource_type)
                elif resource_mode == 'managed':
                    resource_types['managed_resources'].add(resource_type)
        
        # Check child modules
        if 'child_modules' in data['values']['root_module']:
            for module in data['values']['root_module']['child_modules']:
                module_resources = module.get('resources', [])
                for resource in module_resources:
                    resource_type = resource.get('type', '')
                    resource_mode = resource.get('mode', '')
                    
                    if resource_type.startswith('aws_'):
                        if resource_mode == 'data':
                            resource_types['data_sources'].add(resource_type)
                        elif resource_mode == 'managed':
                            resource_types['managed_resources'].add(resource_type)
    
    return resource_types

def main():
    """Main function to analyze terraform.json file."""
    print("Loading terraform.json file...")
    data = load_terraform_json('terraform.json')
    
    # Extract Terraform version info
    print(f"\n{'='*80}")
    print("TERRAFORM CONFIGURATION ANALYSIS")
    print(f"{'='*80}")
    print(f"Terraform Version: {data.get('terraform_version', 'Unknown')}")
    print(f"Format Version: {data.get('format_version', 'Unknown')}")
    
    # Extract AWS services and resources
    aws_resources = extract_aws_resources(data)
    
    print(f"\n{'='*80}")
    print("AWS SERVICES AND RESOURCES USED")
    print(f"{'='*80}")
    
    # Sort services alphabetically
    for service in sorted(aws_resources.keys()):
        resources = aws_resources[service]
        print(f"\n{service} Service ({len(resources)} resources):")
        print("-" * 40)
        
        for resource in resources:
            mode_indicator = "[DATA]" if resource.get('mode') == 'data' else "[MANAGED]"
            print(f"  • {mode_indicator} {resource['type']}.{resource['name']}")
            
            if 'id' in resource:
                print(f"      ID: {resource['id']}")
            if 'arn' in resource:
                print(f"      ARN: {resource['arn']}")
            if 'module' in resource:
                print(f"      Module: {resource['module']}")
    
    # Get unique resource types
    resource_types = get_unique_resource_types(data)
    
    print(f"\n{'='*80}")
    print("UNIQUE AWS RESOURCE TYPES")
    print(f"{'='*80}")
    
    print(f"\nData Sources ({len(resource_types['data_sources'])}):")
    for ds in sorted(resource_types['data_sources']):
        print(f"  • {ds}")
    
    print(f"\nManaged Resources ({len(resource_types['managed_resources'])}):")
    for mr in sorted(resource_types['managed_resources']):
        print(f"  • {mr}")
    
    # Analyze outputs
    outputs = analyze_outputs(data)
    
    print(f"\n{'='*80}")
    print("TERRAFORM OUTPUTS")
    print(f"{'='*80}")
    
    for output_name, output_data in sorted(outputs.items()):
        sensitive_marker = " [SENSITIVE]" if output_data['sensitive'] else ""
        print(f"\n{output_name}{sensitive_marker}:")
        print(f"  Type: {output_data['type']}")
        if not output_data['sensitive']:
            value_str = str(output_data['value'])
            if len(value_str) > 100:
                value_str = value_str[:100] + "..."
            print(f"  Value: {value_str}")
    
    # Summary statistics
    print(f"\n{'='*80}")
    print("SUMMARY STATISTICS")
    print(f"{'='*80}")
    
    total_resources = 0
    if 'values' in data and 'root_module' in data['values']:
        total_resources = len(data['values']['root_module'].get('resources', []))
        if 'child_modules' in data['values']['root_module']:
            for module in data['values']['root_module']['child_modules']:
                total_resources += len(module.get('resources', []))
    
    print(f"Total Resources: {total_resources}")
    print(f"Total AWS Services Used: {len(aws_resources)}")
    print(f"Total Unique AWS Resource Types: {len(resource_types['data_sources']) + len(resource_types['managed_resources'])}")
    print(f"Total Outputs: {len(outputs)}")
    
    # List AWS services used
    print(f"\nAWS Services Summary:")
    services_list = sorted(aws_resources.keys())
    print(f"  {', '.join(services_list)}")

if __name__ == "__main__":
    main()

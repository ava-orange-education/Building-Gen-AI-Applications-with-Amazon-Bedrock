"""Validate with a Bedrock foundation model listing using Boto3:"""
import boto3
from botocore.exceptions import ClientError, NoCredentialsError

# Specify region explicitly
region_name = 'us-east-1'

try:
    # Create Bedrock client
    bedrock = boto3.client(
        service_name='bedrock',
        region_name=region_name
    )
    
    # List foundation models
    models = bedrock.list_foundation_models()['modelSummaries']
    
    print(f"Available Bedrock Models in {region_name}: {len(models)}\n")
    
    for model in models:
        print(f"- {model['modelName']} (Provider: {model['providerName']})")
        print(f"  Model ID: {model['modelId']}\n")

except NoCredentialsError:
    print("Error: AWS credentials not found. Run 'aws configure' to set them up.")

except ClientError as e:
    error_code = e.response['Error']['Code']
    if error_code == 'AccessDeniedException':
        print("Error: Access denied. Check your IAM permissions for bedrock:ListFoundationModels")
    else:
        print(f"Error: {e.response['Error']['Message']}")

except Exception as e:
    print(f"Unexpected error: {str(e)}")
'''The following example demonstrates 
how to use the bedrock client to list all 
available foundation models from a specific provider,
 in this case, Anthropic.'''

import boto3
from botocore.exceptions import ClientError

# Use the admin client for discovery
bedrock_admin_client = boto3.client('bedrock', region_name='us-east-1')

try:
    # Filter by provider to get all models from Anthropic
    response = bedrock_admin_client.list_foundation_models(
        byProvider='anthropic'
    )
    
    models = response['modelSummaries'] 
    
    print(f"Found {len(models)} Anthropic models.\n")
    for model in models:
        print(f"- Model Name: {model['modelName']}")
        print(f"  Model ID: {model['modelId']}")
        print(f"  Streaming Supported: {model.get('responseStreamingSupported', 'N/A')}")
        print(f"  Input Modalities: {model['inputModalities']}")
        print(f"  Output Modalities: {model['outputModalities']}\n")
        
except ClientError as e:
    print(f"Error listing models: {e}")
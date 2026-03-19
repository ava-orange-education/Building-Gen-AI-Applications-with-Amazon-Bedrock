# Example: Configuring retry logic in the AWS Boto3 client for Bedrock
import boto3
from botocore.config import Config
from botocore.exceptions import ClientError
import json

# Configure a custom retry strategy
# This example uses the 'adaptive' retry mode, which is a more advanced
# feature that includes client-side rate limiting.
# 'max_attempts' sets the total number of attempts (1 initial + 9 retries).
retry_config = Config(
    retries={
        'max_attempts': 10,
        'mode': 'adaptive'  # Adaptive mode includes intelligent rate limiting
    },
    connect_timeout=5,  # 5-second connection timeout
    read_timeout=60     # 60-second read timeout for streaming responses
)

# Create the Bedrock client with the custom configuration
bedrock_runtime = boto3.client(
    service_name='bedrock-runtime',
    config=retry_config,
    region_name='us-east-1'
)

# Now, any call using this client will automatically use the configured
# timeout and retry strategy.

# Define a sample request body
body = json.dumps({
    "anthropic_version": "bedrock-2023-05-31",
    "max_tokens": 1024,
    "messages": [
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": "Explain what retry strategies are in cloud computing."
                }
            ]
        }
    ]
})

try:
    print("Invoking Bedrock model with adaptive retry configuration...")
    
    response = bedrock_runtime.invoke_model(
        body=body,
        modelId='anthropic.claude-3-sonnet-20240229-v1:0',
        accept='application/json',
        contentType='application/json'
    )
    
    # Parse the response
    response_body = json.loads(response.get('body').read())
    result = response_body['content'][0]['text']
    
    print("Success!")
    print(f"Response: {result}")
    
except ClientError as e:
    # Handle non-retryable client errors or the final error after all retries are exhausted
    error_code = e.response['Error']['Code']
    error_message = e.response['Error']['Message']
    print(f"An error occurred after {retry_config.retries['max_attempts']} attempts:")
    print(f"  Error Code: {error_code}")
    print(f"  Error Message: {error_message}")
    
except Exception as e:
    print(f"Unexpected error: {type(e).__name__}: {e}")
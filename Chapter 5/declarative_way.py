'''This declarative approach replaces brittle,
 hand-rolled code with a battle-tested,
 AWS-endorsed mechanism, elevating your application 
 from a prototype to a production-grade system.
'''
import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

# Define a retry configuration.
# 'standard' mode includes exponential backoff with jitter for throttling and server-side errors.
# 'max_attempts' includes the initial call, so 10 means 1 initial call + 9 retries.
retry_config = Config(
    retries={
        'max_attempts': 10,
        'mode': 'standard'
    }
)

# Pass the config to the client upon creation
bedrock_runtime_client = boto3.client(
    'bedrock-runtime',
    region_name='us-east-1',
    config=retry_config
)

# Now, any call made with this client will automatically use the configured retry strategy.
# No manual try/except for ThrottlingException is needed for retries,
# though you may still want to log it if it happens frequently.
try:
    # Example invocation (replace with your actual request)
    response = bedrock_runtime_client.invoke_model(
        modelId='amazon.titan-text-express-v1',
        body='{"inputText": "test"}',
        contentType='application/json',
        accept='application/json'
    )
    print("Invocation successful.")
except ClientError as e:
    # This block will now only be reached after all 10 retry attempts have failed.
    print(f"Failed to invoke model after multiple retries: {e}")

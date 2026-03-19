'''The following code example demonstrates a complete,
synchronous invocation of an Amazon Titan Text model. 
It highlights how to correctly format the model-specific body 
and how to parse the StreamingBody object in the response.
'''

import boto3
import json
from botocore.exceptions import ClientError

# Use the runtime client for inference
bedrock_runtime_client = boto3.client('bedrock-runtime', region_name='us-east-1')

# Define the prompt and model-specific parameters
prompt = "Write a one-sentence summary of the concept of 'cloud computing'."
model_id = 'amazon.titan-text-express-v1'

# The 'body' is a JSON string. Its structure is specific to the model.
# For Titan Text, it's a dictionary with 'inputText' and 'textGenerationConfig'.
request_body = json.dumps({
    "inputText": prompt,
    "textGenerationConfig": {
        "maxTokenCount": 512,
        "temperature": 0.7,
        "topP": 0.9
    }
})

try:
    # Invoke the model
    response = bedrock_runtime_client.invoke_model(
        modelId=model_id,
        body=request_body,
        contentType='application/json',
        accept='application/json'
    )
    
    # The response body is a 'StreamingBody' object. We need to read and decode it.
    response_body_str = response.get('body').read().decode('utf-8')
    response_body_json = json.loads(response_body_str)
    
    # Extract the generated text. The key is model-specific.
    # For Titan, it's in 'results[0]['outputText']'
    completion = response_body_json['results'][0]['outputText']  
    
    print(f"Prompt: {prompt}")
    print(f"Completion: {completion}")
    
    # Optional: Print additional info
    print(f"\nToken Count: {response_body_json['results'][0]['tokenCount']}")
    print(f"Completion Reason: {response_body_json['results'][0]['completionReason']}")
    
except ClientError as e:
    print(f"Error invoking model: {e}")
except Exception as e:
    print(f"An unexpected error occurred: {e}")
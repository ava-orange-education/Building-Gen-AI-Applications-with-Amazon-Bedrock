'''The following example shows how to invoke 
Anthropic's Claude 3 Sonnet model with streaming. 
It demonstrates how to iterate over the EventStream 
and parse the model-specific chunk format to print 
the response in real time.'''


import boto3
import json
from botocore.exceptions import ClientError

bedrock_runtime_client = boto3.client('bedrock-runtime', region_name='us-east-1')

# Use a model that supports streaming, like Anthropic Claude 3 Sonnet
prompt = "Tell me a short story about a robot who learns to paint."
model_id = 'anthropic.claude-3-sonnet-20240229-v1:0'

# The body structure for Claude 3 Messages API is different from Titan.
# It requires the 'anthropic_version' key.
request_body = json.dumps({
    "anthropic_version": "bedrock-2023-05-31",
    "max_tokens": 2048,
    "messages": [
        {
            "role": "user",
            "content": [{"type": "text", "text": prompt}]
        }
    ]
})

try:
    # Invoke the model with the streaming endpoint
    response_stream = bedrock_runtime_client.invoke_model_with_response_stream(
        modelId=model_id,
        body=request_body
    )
    
    # The response is an EventStream, which we can iterate over
    print(f"Streaming response for prompt: '{prompt}'")
    print("-" * 80)
    
    for event in response_stream['body']:
        # Each event has a 'chunk' field containing the data as bytes
        # NOTE: Schema can vary between events - defensive parsing is essential
        
        if 'chunk' not in event:
            continue  # Skip events without chunk data
            
        try:
            chunk = json.loads(event['chunk']['bytes'])
        except (json.JSONDecodeError, KeyError) as e:
            print(f"\n[Warning: Could not parse chunk: {e}]")
            continue
        
        # The structure of the chunk is model-specific and can vary by event type.
        # For Claude 3, we look for 'content_block_delta' events with 'text_delta'.
        # Other event types include: 'message_start', 'content_block_start', 
        # 'content_block_stop', 'message_delta', 'message_stop'
        
        chunk_type = chunk.get('type')
        
        if chunk_type == 'content_block_delta':
            # Safely navigate nested structure
            delta = chunk.get('delta', {})
            if delta.get('type') == 'text_delta':
                text = delta.get('text', '')
                print(text, end="", flush=True)
        
        elif chunk_type == 'message_start':
            # Optional: Handle message metadata
            pass
        
        elif chunk_type == 'message_delta':
            # Optional: Handle usage statistics or stop reason
            stop_reason = chunk.get('delta', {}).get('stop_reason')
            if stop_reason:
                print(f"\n[Stop reason: {stop_reason}]")
        
        elif chunk_type == 'message_stop':
            # Optional: Handle stream completion
            pass
    
    print("\n" + "-" * 80)
    print("Stream complete.")
    
except ClientError as e:
    error_code = e.response.get('Error', {}).get('Code', 'Unknown')
    error_message = e.response.get('Error', {}).get('Message', str(e))
    print(f"AWS Client Error ({error_code}): {error_message}")
    print("\nTroubleshooting:")
    print("- Verify model ID is correct and available in your region")
    print("- Check IAM permissions for bedrock:InvokeModelWithResponseStream")
    print("- Ensure the model supports streaming")
    
except Exception as e:
    print(f"An unexpected error occurred: {type(e).__name__}: {e}")
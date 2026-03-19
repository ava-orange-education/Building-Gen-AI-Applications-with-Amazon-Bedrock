# bedrock_caller_lambda.py
import boto3
import json
import os

bedrock_runtime = boto3.client('bedrock-runtime')
MODEL_ID = os.environ.get('MODEL_ID', 'anthropic.claude-3-sonnet-20240229-v1:0')

def handler(event, context):
    prompt = event.get('prompt')
    if not prompt:
        raise ValueError("Prompt is required")

    # Correct Claude 3 message format
    body = json.dumps({
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 1024,
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": prompt
                    }
                ]
            }
        ]
    })

    try:
        response = bedrock_runtime.invoke_model(
            body=body,
            modelId=MODEL_ID,
            accept='application/json',
            contentType='application/json'
        )
        response_body = json.loads(response.get('body').read())
        
        # Correct path to extract text from Claude 3 response
        result_text = response_body['content'][0]['text']
        
        return {
            "status": "SUCCESS",
            "response": result_text
        }
        
    except Exception as e:
        # Re-raise the exception to be caught by Step Functions
        error_message = str(e)
        print(f"Bedrock API call failed: {error_message}")
        raise e
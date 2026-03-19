import json
import boto3
import os
import urllib.parse
from datetime import datetime

# Initialize AWS clients
s3_client = boto3.client('s3')
dynamodb = boto3.resource('dynamodb')
bedrock_runtime = boto3.client('bedrock-runtime')

# Get the DynamoDB table name from environment variables
TABLE_NAME = os.environ['DYNAMODB_TABLE']
table = dynamodb.Table(TABLE_NAME)

# Configuration
MAX_CONTENT_LENGTH = 100000  # Limit document size to avoid token limits

def lambda_handler(event, context):
    # Get the bucket and key from the S3 event
    bucket = event['Records'][0]['s3']['bucket']['name']
    key = urllib.parse.unquote_plus(event['Records'][0]['s3']['object']['key'], encoding='utf-8')
    
    print(f"Processing file: {key} from bucket: {bucket}")
    
    try:
        # 1. Get the text content from the S3 object
        response = s3_client.get_object(Bucket=bucket, Key=key)
        document_content = response['Body'].read().decode('utf-8')
        
        # Check document size
        if len(document_content) > MAX_CONTENT_LENGTH:
            document_content = document_content[:MAX_CONTENT_LENGTH]
            print(f"Warning: Document truncated to {MAX_CONTENT_LENGTH} characters")
        
        # 2. Prepare the request for Bedrock (Claude 3 format)
        request_body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 1024,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": f"Please provide a concise summary of the following document.\n\n<document>\n{document_content}\n</document>"
                        }
                    ]
                }
            ]
        }
        
        # 3. Invoke the Bedrock model
        model_id = 'anthropic.claude-3-sonnet-20240229-v1:0'
        response = bedrock_runtime.invoke_model(
            body=json.dumps(request_body),
            modelId=model_id,
            accept='application/json',
            contentType='application/json'
        )
        
        response_body = json.loads(response.get('body').read())
        summary = response_body['content'][0]['text']
        
        print(f"Generated summary: {summary[:100]}...")  # Log first 100 chars
        
        # 4. Store the summary in DynamoDB with metadata
        table.put_item(
            Item={
                'DocumentKey': key,
                'Summary': summary,
                'Bucket': bucket,
                'ProcessedAt': datetime.utcnow().isoformat(),
                'DocumentSize': len(document_content),
                'ModelId': model_id
            }
        )
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'message': f'Successfully summarized {key}',
                'summaryLength': len(summary)
            })
        }
        
    except Exception as e:
        error_msg = str(e)
        print(f"Error processing file {key}: {error_msg}")
        
        # Optionally store error in DynamoDB for tracking
        try:
            table.put_item(
                Item={
                    'DocumentKey': key,
                    'Error': error_msg,
                    'ProcessedAt': datetime.utcnow().isoformat(),
                    'Status': 'FAILED'
                }
            )
        except:
            pass  # Don't fail if error logging fails
        
        return {
            'statusCode': 500,
            'body': json.dumps({
                'error': f'Error processing file {key}',
                'details': error_msg
            })
        }
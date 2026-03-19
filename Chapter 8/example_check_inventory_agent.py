# CheckInventoryFunction
import json

def lambda_handler(event, context):
    """
    Event format from Bedrock Agent:
    {
        "actionGroup": "CheckInventoryAction",
        "apiPath": "/checkInventory",
        "httpMethod": "POST",
        "parameters": [
            {
                "name": "ProductID",
                "type": "string",
                "value": "Product123"
            }
        ]
    }
    """
    
    # Extract ProductID from parameters
    product_id = None
    for param in event.get('parameters', []):
        if param['name'] == 'ProductID':
            product_id = param['value']
            break
    
    if not product_id:
        return {
            'messageVersion': '1.0',
            'response': {
                'actionGroup': event['actionGroup'],
                'apiPath': event['apiPath'],
                'httpMethod': event['httpMethod'],
                'httpStatusCode': 400,
                'responseBody': {
                    'application/json': {
                        'body': json.dumps({'error': 'ProductID required'})
                    }
                }
            }
        }
    
    # Simulate checking inventory (replace with real database lookup)
    inventory = {
        'Product123': 42,
        'Product456': 15,
        'Product789': 0
    }
    
    stock_count = inventory.get(product_id, 0)
    
    # Return response in Bedrock Agent format
    return {
        'messageVersion': '1.0',
        'response': {
            'actionGroup': event['actionGroup'],
            'apiPath': event['apiPath'],
            'httpMethod': event['httpMethod'],
            'httpStatusCode': 200,
            'responseBody': {
                'application/json': {
                    'body': json.dumps({
                        'ProductID': product_id,
                        'stockCount': stock_count
                    })
                }
            }
        }
    }
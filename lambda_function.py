import json
import boto3
import uuid
from datetime import datetime

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('LLM_Telemetry')

def lambda_handler(event, context):
    try:
        #AWS Function URLs wrap the payload in a 'body' string. We need to parse it!
        if 'body' in event:
            data = json.loads(event['body'])
        else:
            data = event #Fallback

        user_id = data.get('UserID', 'USER#UNKNOWN')
        session_id = data.get('SessionID', f"SESSION#{uuid.uuid4().hex[:8]}")
        prompt = data.get('PromptText', '')
        response = data.get('ResponseText', '')
        prompt_tokens = int(data.get('PromptTokens', 0))
        completion_tokens = int(data.get('CompletionTokens', 0))
        
        #Calculate Cost
        input_cost = (prompt_tokens / 1000000) * 5.00
        output_cost = (completion_tokens / 1000000) * 15.00
        total_cost = input_cost + output_cost
        timestamp = datetime.utcnow().isoformat()
        
        #Write to DynamoDB
        table.put_item(
            Item={
                'UserID': user_id,
                'SessionID': f"{session_id}#{timestamp}",
                'PromptText': prompt,
                'ResponseText': response,
                'TotalTokens': prompt_tokens + completion_tokens,
                'TotalCost': str(total_cost) 
            }
        )
        
        return {
            'statusCode': 200,
            'body': json.dumps({'message': 'Telemetry saved successfully!', 'cost': f"${total_cost}"})
        }
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return {'statusCode': 500, 'body': json.dumps({'error': str(e)})}
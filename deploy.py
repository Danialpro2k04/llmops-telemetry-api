import boto3
import json
import zipfile
import time

#Initializing Boto3 Clients
dynamodb = boto3.client('dynamodb', region_name='us-east-1')
iam = boto3.client('iam')
lambda_client = boto3.client('lambda', region_name='us-east-1')

def create_dynamodb_table():
    print("Creating DynamoDB Table: LLM_Telemetry...")
    try:
        dynamodb.create_table(
            TableName='LLM_Telemetry',
            KeySchema=[
                {'AttributeName': 'UserID', 'KeyType': 'HASH'},  
                {'AttributeName': 'SessionID', 'KeyType': 'RANGE'} 
            ],
            AttributeDefinitions=[
                {'AttributeName': 'UserID', 'AttributeType': 'S'},
                {'AttributeName': 'SessionID', 'AttributeType': 'S'},
            ],
            BillingMode='PAY_PER_REQUEST'
        )
        print("Table created successfully!")
    except dynamodb.exceptions.ResourceInUseException:
        print("Table already exists. Moving on...")

def create_iam_role():
    print("Creating IAM Role for Lambda...")
    role_name = 'LLM_Telemetry_Execution_Role'
    trust_policy = {
        "Version": "2012-10-17",
        "Statement": [{"Effect": "Allow", "Principal": {"Service": "lambda.amazonaws.com"}, "Action": "sts:AssumeRole"}]
    }
    
    try:
        response = iam.create_role(
            RoleName=role_name,
            AssumeRolePolicyDocument=json.dumps(trust_policy)
        )
        iam.attach_role_policy(RoleName=role_name, PolicyArn='arn:aws:iam::aws:policy/AmazonDynamoDBFullAccess')
        iam.attach_role_policy(RoleName=role_name, PolicyArn='arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole')
        
        print("Role created. Waiting 10 seconds for AWS to register it globally...")
        time.sleep(10)
        return response['Role']['Arn']
    except iam.exceptions.EntityAlreadyExistsException:
        print("Role already exists. Fetching ARN...")
        role = iam.get_role(RoleName=role_name)
        return role['Role']['Arn']

def deploy_lambda(role_arn):
    print("Packaging and Deploying Lambda Function...")
    with zipfile.ZipFile('function.zip', 'w') as z:
        z.write('lambda_function.py')
    
    with open('function.zip', 'rb') as f:
        zipped_code = f.read()

    try:
        lambda_client.create_function(
            FunctionName='ProcessLLMTelemetry',
            Runtime='python3.9',
            Role=role_arn,
            Handler='lambda_function.lambda_handler',
            Code={'ZipFile': zipped_code},
            Timeout=10,
            MemorySize=128
        )
        print("Lambda function deployed successfully!")
    except lambda_client.exceptions.ResourceConflictException:
        print("Lambda function already exists. Updating code instead...")
        lambda_client.update_function_code(
            FunctionName='ProcessLLMTelemetry',
            ZipFile=zipped_code
        )
        print("Lambda function code updated!")

def create_lambda_url():
    print("Configuring Public Function URL...")
    
    #Create the URL
    try:
        response = lambda_client.create_function_url_config(
            FunctionName='ProcessLLMTelemetry',
            AuthType='NONE'
        )
        url = response['FunctionUrl']
        print(f"Function URL created: {url}")
    except lambda_client.exceptions.ResourceConflictException:
        print("Function URL already exists. Fetching it...")
        response = lambda_client.get_function_url_config(FunctionName='ProcessLLMTelemetry')
        url = response['FunctionUrl']
        print(f"Function URL: {url}")

 
    try:
        lambda_client.add_permission(
            FunctionName='ProcessLLMTelemetry',
            StatementId='FunctionURLAllowPublicAccess',
            Action='lambda:InvokeFunctionUrl',
            Principal='*',
            FunctionUrlAuthType='NONE'
        )
        print("Public access permission granted!")
    except lambda_client.exceptions.ResourceConflictException:
        print("Public access permission already exists. Moving on...")
        
    return url

if __name__ == "__main__":
    create_dynamodb_table()
    role_arn = create_iam_role()
    deploy_lambda(role_arn)
    
    api_url = create_lambda_url()
    
    print("\n Full infrastructure deployed successfully!")
    print(f" YOUR API ENDPOINT: {api_url}")
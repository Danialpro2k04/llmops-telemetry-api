# Serverless LLMOps Telemetry API 🚀

A lightweight, fully serverless backend designed to solve a critical problem in AI applications: tracking exactly how much your Large Language Models (LLMs) are costing you. 



When building apps with APIs like OpenAI, Anthropic, or Gemini, you pay per token. This project acts as a silent observer (webhook) for your application. Every time a user chats with your AI, this API instantly:
* **Tracks Usage:** Logs the exact prompt, the AI's response, and the user's ID.
* **Calculates Cost:** Converts raw token counts into actual dollar amounts based on current pricing models.
* **Saves to Database:** Stores everything securely in a NoSQL database for future analytics, auditing, or debugging.

Built purely with Python and native AWS services, it requires absolutely zero server maintenance. It sleeps when nobody is using your app and scales instantly if your app goes viral, meaning you only pay for exactly what you use.

## 🏗️ Architecture
* **AWS Lambda:** Parses incoming telemetry payloads and calculates dynamic token costs (e.g., GPT-4 pricing).
* **Lambda Function URLs:** Acts as a secure, direct webhook/API endpoint (bypassing the need for API Gateway).
* **Amazon DynamoDB:** NoSQL database for ultra-fast, highly scalable storage of user sessions and prompts.
* **Boto3 (IaC):** 100% of the infrastructure is deployed automatically via a Python script using Idempotency principles.

## 📁 Project Structure
```text
.
├── deploy.py           # Automated AWS Infrastructure-as-Code
└── lambda_function.py  # Core business logic & cost calculator


```

## 🚀 How to Deploy

1. Ensure you have the AWS CLI configured with your credentials.
2. Clone this repository.
3. Run the deployment script:
   ```bash
   python deploy.py
   ```
4. The script will automatically create the DynamoDB table, IAM roles, package the Lambda function, configure the public URL, and bypass the AWS Public Access Block. It will print your secure API endpoint at the end.

## 💻 Usage (Simulating an LLM App)
Once deployed, your frontend or LLM backend can silently log usage by firing a POST request to your Lambda URL.

**cURL Example:**
```
curl -X POST "https://YOUR_LAMBDA_URL.lambda-url.us-east-1.on.aws" \
     -H "Content-Type: application/json" \
     -d '{
           "UserID": "user_001",
           "PromptText": "What is the fastest bird?",
           "ResponseText": "The Peregrine Falcon.",
           "PromptTokens": 8,
           "CompletionTokens": 5
         }'
```

**Expected Response:**
```
{"message": "Telemetry saved successfully!", "cost": "$0.000115"}
```


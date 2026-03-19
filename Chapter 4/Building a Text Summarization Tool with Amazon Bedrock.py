import boto3
import json

# Initialize the Amazon Bedrock runtime client
# Replace 'your-region' with your actual AWS region, e.g., 'us-east-1'
try:
    bedrock_runtime = boto3.client("bedrock-runtime", region_name="us-east-1")
    print("Successfully created Bedrock runtime client\n")
except Exception as e:
    print(f"Error creating Bedrock runtime client: {e}")
    exit()

# Common API parameters
accept = "application/json"
contentType = "application/json"

# Sample article text to be summarized (replace with your actual article)
article_text = """
Generative AI is rapidly transforming industries by enabling machines to create novel content, from text and images to code and music. At its core, generative AI models, particularly Large Language Models (LLMs), learn patterns and structures from vast amounts of data.This allows them to generate new, original outputs that mimic human creativity.Key applications include content creation for marketing, automated code generation for software development,personalized education, and drug discovery in pharmaceuticals. However, the rise of generative AI also presents challenges. Ensuring the accuracy and factual correctness of generated content,mitigating biases learned from training data, and addressing ethical concerns around misuse are critical areas of ongoing research and development. Businesses looking to leverage generative AI must also consider the computational costs, the need for skilled personnel to engineer effective prompts, and the importance of robust evaluation frameworks to ensure the reliability and safety of these powerful tools. The potential benefits are immense,but responsible development and deployment are paramount to harnessing this technology effectively.One significant risk is the potential for models to 'hallucinate' or generate plausible-sounding but incorrect information. Another concern is the propagation of societal biases if not carefully managed.Furthermore, the ease of generating synthetic media raises questions about authenticity and misinformation.Strategic investment in research, ethical guidelines, and robust validation processes will be crucial for navigating the complexities and unlocking the full positive potential of generative AI.
"""

# =============================================================================
# PROMPT A: "Summarize this article in one sentence."
# =============================================================================

print("="*80)
print("PROMPT A: One-sentence summary")
print("="*80 + "\n")

# -----------------------------------------------------------------------------
# Using Anthropic Claude (e.g., Claude 3 Sonnet via Messages API)
# -----------------------------------------------------------------------------
claude_model_id_sonnet = 'anthropic.claude-3-sonnet-20240229-v1:0'

claude_system_prompt_A = "You are an AI assistant specialized in creating concise summaries."
claude_user_message_A = f"Summarize this article in one sentence:\n\n<article>\n{article_text}\n</article>"

claude_body_A = json.dumps({
    "anthropic_version": "bedrock-2023-05-31",
    "max_tokens": 100,
    "system": claude_system_prompt_A,
    "messages": [{"role": "user", "content": [{"type": "text", "text": claude_user_message_A}]}]
})

try:
    response_claude_A = bedrock_runtime.invoke_model(
        body=claude_body_A,
        modelId=claude_model_id_sonnet,
        accept=accept,
        contentType=contentType
    )
    response_body_claude_A = json.loads(response_claude_A.get('body').read())
    summary_claude_A = response_body_claude_A['content'][0]['text']
    print(f"Claude Summary (Prompt A):\n{summary_claude_A}\n")
except Exception as e:
    print(f"Error invoking Claude model (Prompt A): {e}\n")

# -----------------------------------------------------------------------------
# Using Amazon Titan Text (e.g., Titan Text Express via Converse API)
# -----------------------------------------------------------------------------
titan_model_id_express = 'amazon.titan-text-express-v1'

titan_user_message_A = f"Summarize this article in one sentence:\n\n<article_text>\n{article_text}\n</article_text>"

titan_converse_request_A = {
    "modelId": titan_model_id_express,
    "messages": [{'role': 'user', 'content': [{'text': titan_user_message_A}]}],
    "inferenceConfig": {'maxTokens': 100, 'temperature': 0.2, 'topP': 0.9}
}

try:
    response_titan_A = bedrock_runtime.converse(
        modelId=titan_converse_request_A['modelId'],
        messages=titan_converse_request_A['messages'],
        inferenceConfig=titan_converse_request_A['inferenceConfig']
    )
    summary_titan_A = response_titan_A['output']['message']['content'][0]['text']
    print(f"Titan Summary (Prompt A - Converse API):\n{summary_titan_A.strip()}\n")
except Exception as e:
    print(f"Error invoking Titan model (Prompt A - Converse API): {e}\n")

# =============================================================================
# PROMPT B: "As a business analyst, summarize the key risks in three bullet points."
# =============================================================================

print("="*80)
print("PROMPT B: Key risks in three bullet points")
print("="*80 + "\n")

# -----------------------------------------------------------------------------
# Using Anthropic Claude (e.g., Claude 3 Sonnet via Messages API)
# -----------------------------------------------------------------------------
claude_system_prompt_B = "You are an expert business analyst. Your summaries should focus on identifying and clearly articulating business-relevant risks from the provided text. Respond with exactly three concise bullet points."
claude_user_message_B = f"Analyze the following article and summarize the key risks mentioned in three concise bullet points.\n\n<article>\n{article_text}\n</article>"

claude_body_B = json.dumps({
    "anthropic_version": "bedrock-2023-05-31",
    "max_tokens": 250,
    "system": claude_system_prompt_B,
    "messages": [{"role": "user", "content": [{"type": "text", "text": claude_user_message_B}]}]
})

try:
    response_claude_B = bedrock_runtime.invoke_model(
        body=claude_body_B,
        modelId=claude_model_id_sonnet,
        accept=accept,
        contentType=contentType
    )
    response_body_claude_B = json.loads(response_claude_B.get('body').read())
    summary_claude_B = response_body_claude_B['content'][0]['text']
    print(f"Claude Summary (Prompt B):\n{summary_claude_B}\n")
except Exception as e:
    print(f"Error invoking Claude model (Prompt B): {e}\n")

# -----------------------------------------------------------------------------
# Using Amazon Titan Text (e.g., Titan Text Express via Converse API)
# -----------------------------------------------------------------------------
titan_system_prompt_B = [{"text": "You are an expert business analyst. Your task is to identify and summarize key business-relevant risks from the provided text in exactly three concise bullet points."}]
titan_user_message_B = f"Analyze the following article and summarize the key risks mentioned in three concise bullet points.\n\n<article_text>\n{article_text}\n</article_text>"

titan_converse_request_B = {
    "modelId": titan_model_id_express,
    "messages": [{'role': 'user', 'content': [{'text': titan_user_message_B}]}],
    "system": titan_system_prompt_B,
    "inferenceConfig": {'maxTokens': 250, 'temperature': 0.2, 'topP': 0.9}
}

try:
    response_titan_B = bedrock_runtime.converse(
        modelId=titan_converse_request_B['modelId'],
        messages=titan_converse_request_B['messages'],
        system=titan_converse_request_B['system'],
        inferenceConfig=titan_converse_request_B['inferenceConfig']
    )
    summary_titan_B = response_titan_B['output']['message']['content'][0]['text']
    print(f"Titan Summary (Prompt B - Converse API):\n{summary_titan_B.strip()}\n")
except Exception as e:
    print(f"Error invoking Titan model (Prompt B - Converse API): {e}\n")

print("="*80)
print("Script completed")
print("="*80)
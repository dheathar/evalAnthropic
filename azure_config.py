"""
Azure AI Configuration
----------------------
Configuration for Azure OpenAI and Azure AI models used in evaluation

You have two models available:
1. GPT-4o (Azure OpenAI) - Best for complex reasoning
2. Llama 3.3 70B (Azure AI) - Open source alternative

Choose the model you want to use by setting USE_MODEL below.
"""

# Choose which model to use: "gpt-4o" or "llama-3.3-70b"
USE_MODEL = "gpt-4o"  # Change to "llama-3.3-70b" to use Llama

# Load API key from environment variable
import os
_API_KEY = os.environ.get("AZURE_API_KEY", "")

# Azure OpenAI Configuration (for GPT-4o)
AZURE_OPENAI_CONFIG = {
    "api_version": "2025-01-01-preview",
    "api_key": _API_KEY,
    "azure_endpoint": "https://ai-viennas5522ai344254808993.openai.azure.com/",
    "model": "gpt-4o"
}

# Azure AI Configuration (for Llama 3.3 70B)
AZURE_AI_CONFIG = {
    "api_version": "2024-05-01-preview",
    "api_key": _API_KEY,
    "azure_endpoint": "https://ai-vienna5522ai344254808993.services.ai.azure.com/models/chat/completions",
    "model": "Llama-3.3-70B-Instruct"
}

# Select active configuration based on USE_MODEL
if USE_MODEL == "llama-3.3-70b":
    AZURE_CONFIG = AZURE_AI_CONFIG
    print(f"[INFO] Using Llama 3.3 70B from Azure AI")
else:
    AZURE_CONFIG = AZURE_OPENAI_CONFIG
    print(f"[INFO] Using GPT-4o from Azure OpenAI")

# Set environment variables for subprocesses
import os
os.environ["AZURE_OPENAI_API_KEY"] = AZURE_CONFIG["api_key"]
os.environ["AZURE_OPENAI_ENDPOINT"] = AZURE_CONFIG["azure_endpoint"]
os.environ["AZURE_OPENAI_API_VERSION"] = AZURE_CONFIG["api_version"]

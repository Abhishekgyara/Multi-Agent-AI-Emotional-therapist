# list_models.py
import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

# Configure API
api_key = os.getenv('GOOGLE_API_KEY')
if not api_key:
    print("❌ GOOGLE_API_KEY not found in .env file")
    exit(1)

genai.configure(api_key=api_key)

# List all available models
print("📋 Available Models:\n")
print("=" * 60)

for model in genai.list_models():
    # Only show models that support generateContent
    if 'generateContent' in model.supported_generation_methods:
        print(f"✅ {model.name}")
        print(f"   Display Name: {model.display_name}")
        print(f"   Description: {model.description[:100]}..." if model.description else "   No description")
        print(f"   Supported Methods: {', '.join(model.supported_generation_methods)}")
        print("-" * 40)
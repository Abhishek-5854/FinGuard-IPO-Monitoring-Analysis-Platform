from openai import AzureOpenAI
import sys

print("Testing Azure OpenAI connection...")

try:
    client = AzureOpenAI(
        azure_endpoint="AZURE_OPENAI_ENDPOINT",
        api_key="AZURE_OPENAI_API_KEY",
        api_version="Version",
        timeout=30.0
    )
    
    print("Client created. Testing API call...")
    
    response = client.chat.completions.create(
        model="gpt4o",
        messages=[{"role": "user", "content": "Say hello"}],
        max_tokens=10
    )
    
    print("✅ SUCCESS! Response:", response.choices[0].message.content)
    
except Exception as e:
    print(f"❌ ERROR: {type(e).__name__}: {e}")
    sys.exit(1)

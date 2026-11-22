import os
from google import genai

# Read the key from environment variable (never hardcode it)
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="Say hello in one sentence."
)
print(response.text)
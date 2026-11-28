import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GOOGLE_API_KEY"),
    http_options={"api_version": "v1beta"}
)

print("Sending request to Gemini...")

response = client.interactions.create(
    model="gemini-3.5-flash-lite",
    input="Say Hello in one sentence.",
    timeout=30
)

print("Gemini response:")
print(response.output_text)
import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = genai.GenerativeModel("gemini-2.5-flash")

def generate(prompt: str) -> str:
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        error_msg = str(e)
        if "quota" in error_msg.lower() or "limit" in error_msg.lower():
            return "I apologize, but the AI service has reached its daily usage limit. Please try again later or contact the administrator to upgrade the service plan."
        else:
            return f"I'm sorry, I'm currently unable to process your request due to a technical issue: {error_msg}"

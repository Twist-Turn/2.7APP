import os
from dotenv import load_dotenv
import google.generativeai as genai

# Load .env file
load_dotenv()
API_KEY = os.environ.get("GEMINI_API_KEY")

MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

# Configure Gemini API
if API_KEY:
    genai.configure(api_key=API_KEY)
else:
    print("Error: GEMINI_API_KEY not found in .env file")

def gemini_insight(prompt: str) -> str:
    if not API_KEY:
        return "(Gemini Error: GEMINI_API_KEY not set in environment.)"
    try:
        # Create model instance
        model = genai.GenerativeModel(MODEL_NAME)

        # Generate response
        response = model.generate_content(prompt)

        # Return response text safely
        return response.text if hasattr(response, "text") else str(response)

    except Exception as e:
        return f"(Gemini Error: {e})"


# Example usage
if __name__ == "__main__":
    print(gemini_insight("Explain quantum computing in simple terms."))

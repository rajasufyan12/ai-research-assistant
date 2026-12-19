from dotenv import load_dotenv
import os
from google import genai
from google.genai import errors



def create_client():

    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or not api_key.strip():
        raise ValueError("api key not found")

    client = genai.Client(api_key = api_key)

    return client

def ask_gemini(client,prompt):
    try:
        response = client.models.generate_content(
            model ="gemini-3.5-flash-lite",
            contents = prompt
            )
        return response.text
    except errors.APIError as e:
        if e.code == 400:
            print("Invalid request.")
        elif e.code == 401:
            print(f"Authentication failed... {e.message}")
        elif e.code == 403:
            print("Permission denied.")
        elif e.code == 404:
            print("Requested resource not found.")
        elif e.code == 429:
            print("Rate limit or quota exceeded.")
        elif e.code == 500:
            print("Gemini server error.")
        elif e.code == 503:
            print("Gemini service temporarily unavailable.")
        else:
            print(f"Gemini API error: {e.message}")
    except Exception as e:
        print(f"something went wrong: {e}")
    return None
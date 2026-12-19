from dotenv import load_dotenv
import os
from tavily import TavilyClient
import json

def search_web(question):
    load_dotenv()
    api_key = os.getenv("TAVILY_API_KEY")
    client = TavilyClient(api_key=api_key)
    response = client.search(query=question)

    return response
"""
Gemini Service
--------------
Handles communication with Google's Gemini API with retry logic and error recovery.
"""

import os
import time
from typing import Optional

from dotenv import load_dotenv
from google import genai

from app.utils.constants import MODEL_NAME

# Load environment variables
load_dotenv()

# Read API Key
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env file.")

# Create Gemini Client
client = genai.Client(api_key=API_KEY)

# Retry configuration
MAX_RETRIES = 3
RETRY_DELAY = 2  # seconds


def generate_response(
    prompt: str,
    max_retries: int = MAX_RETRIES,
    temperature: float = 0.7
) -> str:
    """
    Sends a prompt to Gemini and returns the generated text.
    Implements retry logic with exponential backoff.
    
    Parameters:
    -----------
    prompt : str
        The prompt to send to Gemini
    max_retries : int
        Maximum number of retry attempts
    temperature : float
        Temperature for response generation (0.0 - 1.0)
    
    Returns:
    --------
    str
        Generated response text
    
    Raises:
    -------
    Exception
        After all retries are exhausted
    """

    last_error = None
    
    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt,
                config={
                    "temperature": temperature,
                    "max_output_tokens": 4000,
                }
            )

            if response.text:
                return response.text
            else:
                last_error = "Empty response from Gemini"
                
        except Exception as e:
            last_error = str(e)
            
            # If this isn't the last attempt, wait and retry
            if attempt < max_retries - 1:
                wait_time = RETRY_DELAY * (2 ** attempt)  # exponential backoff
                print(f"Attempt {attempt + 1}/{max_retries} failed: {last_error}")
                print(f"Retrying in {wait_time}s...")
                time.sleep(wait_time)
            else:
                print(f"All {max_retries} attempts failed")
    
    raise Exception(f"Gemini Error after {max_retries} retries: {last_error}")
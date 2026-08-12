
import os

from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


def explain_vulnerability(name, description):

    prompt = f"""
You are a cybersecurity expert.

Explain this vulnerability in simple English.

Vulnerability:
{name}

Description:
{description}

Return exactly in this format:

## What is it?

## Why is it dangerous?

## How to fix it?

## Example
"""

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash",
            contents=prompt
        )

        return response.text

    except Exception as e:
        print("Gemini Error:", e)
        return """
## What is it?

AI explanation is currently unavailable.

## Why is it dangerous?

The vulnerability was detected by OWASP ZAP, but the AI service could not generate an explanation at this time.

## How to fix it?

Please try again later or check your Gemini API connection.

## Example

No example available.
"""
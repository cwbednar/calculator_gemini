import os

from dotenv import load_dotenv
from google import genai

def main():
    load_dotenv()

    api_key = os.environ.get("GEMINI_API_KEY")

    if api_key is None:
        raise RuntimeError("No API key loaded!!")

    client = genai.Client(api_key=api_key)

    model = 'gemini-2.5-flash'
    contents = "Why is Boot.dev such a great place to learn backend development? Use one paragraph maximum."

    content_response = client.models.generate_content(model=model, contents=contents)

    print(f"User Prompt: {contents}")

    if content_response.usage_metadata is not None:
        print(f"Prompt tokens: {content_response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {content_response.usage_metadata.candidates_token_count}")
    else:
        raise RuntimeError("No metadata returned from API call!")

    print(content_response.text)


if __name__ == "__main__":
    main()

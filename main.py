import argparse
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from prompts import system_prompt
from call_function import available_functions, call_function

def main():
    load_dotenv()

    api_key = os.environ.get("GEMINI_API_KEY")

    if api_key is None:
        raise RuntimeError("No API key loaded!!")

    client = genai.Client(api_key=api_key)

    parser = argparse.ArgumentParser(description="Gemini-API")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    model = 'gemini-2.5-flash'
    # contents = "Why is Boot.dev such a great place to learn backend development? Use one paragraph maximum."
    # contents = args.user_prompt

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    for _ in range(20):
        content_response = client.models.generate_content(
            model=model, 
            contents=messages, 
            config=types.GenerateContentConfig(system_instruction=system_prompt, temperature=0, tools=[available_functions])
        )
        
        if content_response.usage_metadata is None:
            raise RuntimeError("No metadata returned from API call!")
        
        for candidate in content_response.candidates:
            messages.append(candidate.content)

        if args.verbose:
            if content_response.usage_metadata is not None:
                print(f"User prompt: {args.user_prompt}")
                print(f"Prompt tokens: {content_response.usage_metadata.prompt_token_count}")
                print(f"Response tokens: {content_response.usage_metadata.candidates_token_count}")
            
        if content_response.function_calls:
            function_responses = []
            for function_call_part in content_response.function_calls:
                function_call_result = call_function(function_call_part, args.verbose)
                if len(function_call_result.parts) == 0:
                    raise ValueError("No response!")
                elif function_call_result.parts[0].function_response is None:
                    raise ValueError("No response!")
                elif function_call_result.parts[0].function_response.response is None:
                    raise ValueError("No response!")
                else:
                    function_responses.append(function_call_result.parts[0])
                    if args.verbose:
                        print(function_call_result.parts[0].function_response.response)
            messages.append(types.Content(role="user", parts=function_responses))
                        
                
        else:
            print(content_response.text)
            break


if __name__ == "__main__":
    main()

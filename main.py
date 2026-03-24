import os
import sys
import argparse
from dotenv import load_dotenv
from google import genai
from prompts import system_prompt
from call_function import all_available_functions, call_function

def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    
    if not api_key:
        raise Exception("Couldn't find our API key?")

    client = genai.Client(api_key=api_key)

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    # Now we can access `args.user_prompt`
    
    # Primers
    model = 'gemini-2.5-flash'
    contents = args.user_prompt
    function_responses = []
    loops = 20
    messages = [genai.types.Content(role="user", parts=[genai.types.Part(text=args.user_prompt)])]

    # Loop de loop for agent feedback
    for _ in range(loops):

        # Generate content here!
        generated_content = client.models.generate_content(model=model, 
                                                        contents=messages,
                                                        config=genai.types.GenerateContentConfig(
                                                            tools=all_available_functions,
                                                            system_instruction=system_prompt)
                                                        )
        
        if len(generated_content.candidates) > 0:
            for candidate in generated_content.candidates:
                messages.append(candidate.content)

        if not generated_content.usage_metadata:
            raise Exception("No metadata found, failed API request?")
        if args.verbose:
            print(f'User prompt: {contents}')
            print(f'Prompt tokens: {generated_content.usage_metadata.prompt_token_count}')
            print(f'Response tokens: {generated_content.usage_metadata.candidates_token_count}')    

        if generated_content.function_calls is not None:
            for function_call in generated_content.function_calls:
                # print(f"Calling function: {function_call.name}({function_call.args})")
                function_call_result = call_function(function_call, args.verbose)
                if len(function_call_result.parts) == 0:
                    raise Exception('Function call result has empty "parts"?')
                if function_call_result.parts[0].function_response is None:
                    raise Exception('Function response for first part is None?')
                if function_call_result.parts[0].function_response.response is None:
                    raise Exception('Actual response for first part is None?')
                function_responses.append(function_call_result.parts[0])
                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
            messages.append(genai.types.Content(role="user", parts=function_responses))

        else:
            print('Final response:')
            print(generated_content.text)
            return
        
    print(f'Reached more than {loops} iterations :( the AI cooked it')
    sys.exit(1)

if __name__ == "__main__":
    main()

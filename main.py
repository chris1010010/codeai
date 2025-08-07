import sys
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.get_files_info import schema_get_files_info
from functions.get_files_info import schema_get_file_content
from functions.get_files_info import schema_run_python_file
from functions.get_files_info import schema_write_file
from functions.get_files_info import get_files_info
from functions.get_file_content import get_file_content
from functions.write_file import write_file
from functions.run_python import run_python_file

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)

system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
"""

executable_functions = {
    "get_files_info": get_files_info,
    "get_file_content": get_file_content,
    "run_python_file": run_python_file,
    "write_file": write_file,
}

def main():
    arg_count = len(sys.argv)
    if arg_count < 2 or arg_count > 3:
        print("Expected argument(s): <prompt> [--verbose]")
        sys.exit(1)
    prompt = sys.argv[1]
    verbose = "--verbose" in sys.argv

    if verbose:
        print(f"User prompt: {prompt}")

    available_functions = types.Tool(
        function_declarations=[
            schema_get_files_info,
            schema_get_file_content,
            schema_run_python_file,
            schema_write_file,
        ]
    )

    messages = [
        types.Content(role="user", parts=[types.Part(text=prompt)]),
    ]

    try:
        count = 0
        while(count < 20):
            count += 1

            response = client.models.generate_content(
                    model='gemini-2.0-flash-001', 
                    contents=messages,
                    config=types.GenerateContentConfig(
                        tools=[available_functions], 
                        system_instruction=system_prompt
                    ),
                )
            
            for candidate in response.candidates:
                messages.append(candidate.content)

            if response.function_calls != None:
                for call in response.function_calls:
                    print(f"Calling function: {call.name}({call.args})")
                    res = call_function(call, verbose)
                    if len(res.parts) == 0 or res.parts[0].function_response == None or res.parts[0].function_response.response == None:
                        raise Exception("Error: No function responese")
                    elif verbose:
                        print(f"-> {res.parts[0].function_response.response}")
                    
                    messages.append(
                        types.Content(role="tool", parts=res.parts),
                    )
            
            if response.text != None and (response.function_calls == None or len(response.function_calls) == 0):
                print(response.text)
                break



    except Exception as e:
        print(f"Error: {e}")        

    if verbose:
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")


def call_function(function_call_part, verbose=False):

    function_name = function_call_part.name

    if verbose:
        print(f"Calling function: {function_name}({function_call_part.args})")
    else:
        print(f" - Calling function: {function_name}")
    
    if function_name not in executable_functions:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )

    f = executable_functions[function_name]
    kwargs = function_call_part.args
    kwargs["working_directory"] = "./calculator"

    res = f(**kwargs)

    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_name,
                response={"result": res},
            )
        ],
    )



if __name__ == "__main__":
    main()

import os
from google import genai
from get_file_content import get_file_content
from get_files_info import get_files_info
from run_python_file import run_python_file
from write_file import write_file

def call_function(function_call, verbose=False):

    if verbose:
        print(f"Calling function: {function_call.name}({function_call.args})")
    else:
        print(f" - Calling function: {function_call.name}")
    
    function_map = {
        "get_file_content": get_file_content,
        "get_files_info": get_files_info,
        "run_python_file": run_python_file,
        "write_file": write_file
        }

    function_name = function_call.name or ""

    if function_name == "":
        return genai.types.Content(
            role="tool",
            parts=[
                genai.types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )

    args = dict(function_call.args) if function_call.args else {}
    args['working_directory'] = './calculator'
    
    function_result = function_map[function_name]()(**args)

    return genai.types.Content(
            role="tool",
            parts=[
                genai.types.Part.from_function_response(
                    name=function_name,
                    response={"result": function_result},
                )
            ],
        )
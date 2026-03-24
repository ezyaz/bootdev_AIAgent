from google import genai
from functions.get_file_content import available_functions as af1, get_file_content
from functions.get_files_info import available_functions as af2, get_files_info
from functions.write_file import available_functions as af3, write_file
from functions.run_python_file import available_functions as af4, run_python_file

all_available_functions = [af1, af2, af3, af4]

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
    
    function_result = function_map[function_name](**args)

    return genai.types.Content(
            role="tool",
            parts=[
                genai.types.Part.from_function_response(
                    name=function_name,
                    response={"result": function_result},
                )
            ],
        )
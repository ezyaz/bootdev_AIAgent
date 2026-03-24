import os
import subprocess
from google import genai

def run_python_file(working_directory, file_path, args=None):

    working_dir_abs = os.path.abspath(working_directory)
    target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))

    valid_target_dir = os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs

    if not valid_target_dir:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    
    if not os.path.isfile(target_file):
        return f'Error: "{file_path}" does not exist or is not a regular file'
    
    if not target_file.endswith('.py'):
        return f'Error: "{file_path}" is not a Python file'
    
    command = ["python", target_file]
    if args:
        command.extend(args)
    try:
        processed = subprocess.run(command, 
                               capture_output=True,
                               text=True,
                               input=target_file,
                               timeout=30
                               )
    except Exception as e:
        return f"Error: executing Python file: {e}"

    out_string = ''
    if processed.returncode != 0:
        out_string += f'Process exited with code {processed.returncode}'
    if not processed.stdout and not processed.stderr:
        out_string += f'No output produced'
    else:
        out_string += f'STDOUT: {processed.stdout} \nSTDERR: {processed.stderr}'
    
    return out_string

schema_run_python_file = genai.types.FunctionDeclaration(
    name="run_python_file",
    description="Run / Execute and actual python file",
    parameters=genai.types.Schema(
        type=genai.types.Type.OBJECT,
        required=['file_path'],
        properties={
            "file_path": genai.types.Schema(
                type=genai.types.Type.STRING,
                description="Relative file / file path to execute, must be a python file, this file is relative to the working directory (default is the working directory itself)",
            ),
            "args": genai.types.Schema(
                type=genai.types.Type.ARRAY,
                description="List of optional arguments that will be executed when calling the Python function if populated",
                items=genai.types.Schema(type=genai.types.Type.STRING)
            ),
        },
    ),
)

available_functions = genai.types.Tool(
    function_declarations=[schema_run_python_file],
)
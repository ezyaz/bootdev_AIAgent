import os
from google import genai

def get_file_content(working_directory, file_path):
    working_dir_abs = os.path.abspath(working_directory)
    target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))

    valid_target_dir = os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs

    if not valid_target_dir:
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    
    if not os.path.isfile(target_file):
        return f'Error: File not found or is not a regular file: "{file_path}"'
    
    MAX_CHARS = 10000

    with open(target_file, "r") as f:
        file_content_string = f.read(MAX_CHARS)
        if f.read(1):
            file_content_string += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
    
    return file_content_string

schema_get_file_content = genai.types.FunctionDeclaration(
    name="get_file_content",
    description="Gets the content of a file limited to 10000 characters",
    parameters=genai.types.Schema(
        type=genai.types.Type.OBJECT,
        required=['file_path'],
        properties={
            "file_path": genai.types.Schema(
                type=genai.types.Type.STRING,
                description="Relative file / file path to read contents from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)

available_functions = genai.types.Tool(
    function_declarations=[schema_get_file_content],
)
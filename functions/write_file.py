import os
from google import genai

def write_file(working_directory, file_path, content):
    
    working_dir_abs = os.path.abspath(working_directory)
    target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))

    valid_target_dir = os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs

    if not valid_target_dir:
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    
    if os.path.isdir(target_file):
        return f'Error: Cannot write to "{file_path}" as it is a directory'
    
    try:
        os.makedirs(os.path.dirname(target_file), exist_ok=True)
    except:
        return 'Could not run the os.makedirs(), did we do it right?'

    with open(target_file, 'w') as file:
        file.write(content)

    return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'

scehma_write_file = genai.types.FunctionDeclaration(
    name="write_file",
    description="Write to a specified file (file_path) the contents produced (content)",
    parameters=genai.types.Schema(
        type=genai.types.Type.OBJECT,
        required=['file_path', 'content'],
        properties={
            "file_path": genai.types.Schema(
                type=genai.types.Type.STRING,
                description="Relative file / file path to write too, this file is relative to the working directory (default is the working directory itself)",
            ),
            "content": genai.types.Schema(
                type=genai.types.Type.STRING,
                description="Content that will be written to the",
            ),
        },
    ),
)

available_functions = genai.types.Tool(
    function_declarations=[scehma_write_file],
)
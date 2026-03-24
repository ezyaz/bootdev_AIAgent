import os
from google import genai

def get_files_info(working_directory, directory="."):
    
    working_dir_abs = os.path.abspath(working_directory)
    target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))

    valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs

    if not valid_target_dir:
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
    
    if not os.path.isdir(target_dir):
        return f'Error: "{directory}" is not a directory'
    
    if directory == ".":
        file_info = [f"Result for current directory"]
    else:
        file_info = [f"Result for '{directory}' directory"]

    for file in os.listdir(target_dir):
        tgt_file_path_full = os.path.join(target_dir, file)
        try:
            file_info.append(f'- {file}: file_size={os.path.getsize(tgt_file_path_full)} bytes, is_dir={os.path.isdir(tgt_file_path_full)}')
        except:
            print(f'Error: Could not get all file info for {file}?')

    joined_files = '\n'.join(file_info)
    return joined_files

schema_get_files_info = genai.types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=genai.types.Schema(
        type=genai.types.Type.OBJECT,
        properties={
            "directory": genai.types.Schema(
                type=genai.types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)

available_functions = genai.types.Tool(
    function_declarations=[schema_get_files_info],
)
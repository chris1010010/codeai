import os
from google.genai import types

def get_files_info(working_directory, directory="."):
    try:
        joined = os.path.join(working_directory, directory)

        abs_working = os.path.abspath(working_directory)
        abs_joined = os.path.abspath(joined)

        if not abs_joined.startswith(abs_working):
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        if not os.path.isdir(abs_joined):
            return f'Error: "{directory}" is not a directory'
        
        content = ""
        files = os.listdir(joined)
        for name in files:
            if content != "":
                content += "\n"
            path = os.path.join(abs_joined, name)
            is_dir = os.path.isdir(path)
            size = os.path.getsize(path)
            content += f"- {name}: file_size={size} bytes, is_dir={is_dir}"
        return content
    except Exception as e:
        return f"Error: {e}"
    

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)
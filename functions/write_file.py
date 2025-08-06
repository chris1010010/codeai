import os

def write_file(working_directory, file_path, content):
    try:
        joined = os.path.join(working_directory, file_path)

        abs_working = os.path.abspath(working_directory)
        abs_joined = os.path.abspath(joined)

        if not abs_joined.startswith(abs_working):
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
        
        dirs = os.path.dirname(abs_joined)
        if not os.path.exists(dirs):
            os.makedirs(dirs)

        with open(abs_joined, "w") as f:
            chars_written = f.write(content)
            if chars_written > 0:
                return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
            else:
                return "Error: no chars written"
        
    except Exception as e:
        return f"Error: {e}"
import os
import subprocess

def run_python_file(working_directory, file_path, args=[]):

    try:
        joined = os.path.join(working_directory, file_path)

        abs_working = os.path.abspath(working_directory)
        abs_joined = os.path.abspath(joined)

        if not abs_joined.startswith(abs_working):
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.exists(abs_joined):
            return f'Error: File "{file_path}" not found.'
        if not abs_joined.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file.'
        
        args.insert(0, "python")
        args.insert(1, abs_joined)
        
        completed_process = subprocess.run(args, timeout=30, capture_output=True, cwd=abs_working, text=True)

        ret = ""
        ret += "STDOUT: " + completed_process.stdout + "\n"
        ret += "STDERR: " + completed_process.stderr + "\n"
        if completed_process.returncode != 0:
            ret += f"Process exited with code {completed_process.returncode}\n"
        if len(completed_process.stdout) + len(completed_process.stderr) == 0:
            ret += "No output produced."

        return ret
        
    except Exception as e:
        return f"Error: executing Python file: {e}"
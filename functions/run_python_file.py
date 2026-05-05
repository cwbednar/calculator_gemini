import os
import subprocess

from google.genai import types


def run_python_file(working_directory, file_path, args=None):
    working_dir_abs = os.path.abspath(working_directory)
    target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))

    # Validate
    valid_target = os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs

    if not valid_target:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

    if not os.path.isfile(target_file):
        return f'Error: "{file_path}" does not exist or is not a regular file'
    
    if not target_file.endswith('.py'):
        return f'Error: "{file_path}" is not a Python file'
    
    command = ["python", target_file]

    if args is not None:
        command.extend(args)

    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=30, cwd=working_dir_abs)

        msg = []

        if result.returncode != 0:
            msg.append(f'Process exited with code {result.returncode}')
        if result.stdout == '' and result.stderr == '':
            msg.append(f'No output produced')
        else:
            if result.stdout:
                msg.append(f'STDOUT: {result.stdout}')
            if result.stderr:
                msg.append(f'STDERR: {result.stderr}')

        return '\n'.join(msg)

    except Exception as e:
        return f'Error: executing Python file: {e}'
    

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Run a python script",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file to read, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="Optional arguments to pass to the Python file",
            ),
        },
        required=["file_path"]
    ),
)
#this fun will allow the ai agent to write python code in my computer
import os
import subprocess
from google.genai import types
def run_python_file(
    working_directory: str, file_path: str, args: list[str] | None = None) -> str:
    try:
        working_dir_abspath = os.path.abspath(working_directory)
        target_path = os.path.normpath(os.path.join(working_dir_abspath,file_path))
        valid_target_path = os.path.commonpath([working_dir_abspath,target_path]) == working_dir_abspath

        if not valid_target_path:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        
        # if it is directory or file is not found
        if not os.path.isfile(target_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        # if it's not a python file
        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        #we're going to use a subprocess to run the file, but first we need the command that makes it run a python file
        #command is a list of strings :command list will contain "python" and absolute_file_path
        # in addition to the additional args only if the user send them like --verbose
        command = ["python",target_path]
        #extend() to add list to a list
        if args:
            command.extend(args)

        #sub Process to run the command
        result =subprocess.run(command,cwd=working_dir_abspath,capture_output=True,text=True,timeout=30)
        output:str=""
        #If the process exited with a non-zero returncode
        if result.returncode !=0:
            output +=f"Process exited with code {result.returncode}\n"
        # If both stdout and stderr contained no output
        if not result.stdout and not result.stderr:
            output += "No output produced\n"
        if result.stdout:
            output += f"STDOUT: {result.stdout}\n"
        if result.stderr:
            output += f"STDERR: {result.stderr}"
        return output
        
    except Exception as e:
        return f"Error: executing Python file: {e}"
    
schema_run_python_file = types.FunctionDeclaration(
    name= "run_python_file",
    description= """ Runs a specific python file at a given path relative
      to the working directory using a subprocess""",
    parameters= types.Schema(
        type = types.Type.OBJECT,
        properties={
        "file_path": types.Schema(
            type= types.Type.STRING,
            description=""" The Path to the Python file to run, relative to the working 
            directory """
        ),
        "args":types.Schema(
            # ARRAY means list
            type=types.Type.ARRAY,
            # to specify the list args types
            items= types.Schema(
                type=types.Type.STRING
            ),
            description="""Optional list of additional command-line arguments to pass to the
              Python file, e.g. ['--verbose']"""
        )
        }
    )
)

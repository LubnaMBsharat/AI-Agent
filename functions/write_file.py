import os
from google.genai import types
def write_file(working_directory: str, file_path: str, content: str) -> str:
    try:
        working_dir_absapth = os.path.abspath(working_directory)
        target_path = os.path.normpath(os.path.join(working_dir_absapth,file_path))
        valid_target_path = os.path.commonpath([working_dir_absapth,target_path]) == working_dir_absapth
        #print(f"target_path= {target_path}")
        if not valid_target_path:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
        
        if os.path.isdir(target_path):
            return f'Error: Cannot write to "{file_path}" as it is a directory'
        
        #Make sure that all parent directories of the file_path exist. which means no missing dirs in the path
        #this will create any missing directories, but if they are already exist then ok (do nothing)
        # os.path.dirname : Get the parent directory of a given file path
        # os.path.dirname return the full path to the file without the file name
        os.makedirs(os.path.dirname(target_path),exist_ok=True)

        with open(target_path,"w") as f:
            f.write(content) 
        
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'

    except Exception as e:
        return f"Error: {str(e)}"
    
# ************ Function Declaration *****************
schema_write_file = types.FunctionDeclaration(
    name = "write_file",
    description= """ Writes content to a file at a given path relative to the
      working directory, creating any missing directories if needed""",
    parameters= types.Schema(
        type= types.Type.OBJECT,
        properties = {
            "file_path": types.Schema(
                type=types.Type.STRING,
                description=""" The Path to the file to write to, relative to the working 
            directory """
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description= """ The text content to write into the file """
            )
        }
    )
)
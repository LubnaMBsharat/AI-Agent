import os
from config import MAX_CHARS 
from google.genai import types
def get_file_content(working_directory: str, file_path: str) -> str:
    try:
        working_dir_abspath  = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir_abspath ,file_path))
        valid_target_dir = os.path.commonpath([working_dir_abspath ,target_file]) == working_dir_abspath

        if not valid_target_dir:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(path =target_file):
            return f'Error: File not found or is not a regular file: "{file_path}"'
        
        file_content:str
        #MAX_CHARS:int =10000
        # open a file in reading mode and automatically close it when you finish (this is the benefit of with)
        with open(target_file,"r") as f:
            #max chars num to read is 10000 which is the MAX_CHARS
           file_content=f.read(MAX_CHARS)
           #if the file is less that 10000 it will read it all and when you try to read another char it will be empty
           #if it more than 10000 then the curser now on 1001 position and when you try to read another it will actually
           #if it read one more then the file has been truncated at 10000
           if f.read(1):
               file_content += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'

        return file_content
    except Exception as e:
        return f"Error: {str(e)}"
    
# **************** Function Declaration ************

schema_get_file_content = types.FunctionDeclaration(
    name= "get_file_content",
    description= """Reads a specific file content at a given path relative
        to the working directory using a subprocess """,
    parameters= types.Schema(
        type= types.Type.OBJECT,
        properties= {
        "file_path": types.Schema(
            type=types.Type.STRING,
            description= """ The Path to the file to read, relative to the working 
            directory """
        )}
    )
)
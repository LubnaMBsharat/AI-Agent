import os
from google.genai import types
def get_files_info(working_directory: str, directory: str = ".") -> str:
    try:
        #final absolute path to the working dir
        working_dir_abspath : str= os.path.abspath(working_directory)
        #join the working dir absolute path with the directory and normalize it
        target_dir = os.path.normpath(os.path.join(working_dir_abspath,directory))
        #check if the target dir is on the working dir abspath
        valid_target_dir: bool = os.path.commonpath([working_dir_abspath, target_dir]) == working_dir_abspath

        if not valid_target_dir:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        
        #check if the directory is not a directory/ which means if it's maybe a file
        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'
        
        #now we are sure it's valid directory so we return a success string
        ###return f'Success: "{directory}" is within the working directory'
    
        # After the path validation succeeds, iterate over the items in the target directory.
        result: str = f"Result for {directory} directory:\n"
        for item in os.listdir(path=target_dir):
            item_path = os.path.join(target_dir,item)
            item_size=os.path.getsize(item_path)
            is_dir=os.path.isdir(item_path) 
            #"- README.md: file_size=1032 bytes, is_dir=False"
            result += f"- {item}: file_size={item_size} bytes, is_dir={is_dir}\n"
        return result

    #try-catch so any error will happen it will be printed as string on the CLI
    except Exception as e:
        return f"Error: {str(e)}"
    
# *************** Function Declaration  **********************
#this basically just tells the LLM how the function should be called
# schema_get_files_info  is a variable from FunctionDeclaration type
schema_get_files_info = types.FunctionDeclaration(
    name = "get_files_info",
    description= """Lists files in a specified directory relative to the working directory,
       providing file size and directory status""",
    #  types.Schema() to describe the schema for the parameter of this function
    parameters= types.Schema(
        # parameter almost always will be type OBJECT because it's like dictionary 
        type = types.Type.OBJECT,
        # properties it's a dictionary to go through each parameter schema 
        properties = {
            #first parameter name and schema 
            "directory" : types.Schema(
                type= types.Type.STRING,
                description= """Directory path to list files from, relative to the working directory
                  (default is the working directory itself)"""
            )
        }

    )
    
)
    





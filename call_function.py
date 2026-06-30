from google.genai import types
from functions.get_files_info import schema_get_files_info ,get_files_info
from functions.get_file_content import schema_get_file_content,get_file_content
from functions.run_python_file import schema_run_python_file,run_python_file
from functions.write_file  import schema_write_file ,write_file
from collections.abc import Callable

available_functions = types.Tool(
    function_declarations = [schema_get_files_info , schema_get_file_content,
                             schema_run_python_file,schema_write_file  ]
)

def call_function(function_call: types.FunctionCall,verbose: bool = False)-> types.Content:
    #if verbose True then print a lot of information 
    if verbose:
        print(f"Calling function: {function_call.name}({function_call.args})")
    else:
        print(f" - Calling function: {function_call.name}")
    
    # to determine which of the four functions to call, we create this dict 
    # to map the function names to actual functions
    function_map: dict[str,Callable[...,str]] ={
        "get_files_info":get_files_info,
        "get_file_content":get_file_content,
        "run_python_file":run_python_file,
        "write_file":write_file
    }

    #get the name of the function the agent wants to call from the FunctionCall Object
    function_name = function_call.name or ""

    #if function name is not in the functions list then we need to tell the agent that
    if  function_name not in function_map:
        # when we send from user ro Agent role is user,
        #  now it's response to agent, then role = tool
        return types.Content(
            role="tool",
            # response parts to the agent
            parts=[
                types.Part.from_function_response(
                    name = function_name,
                    response = {"error": f"Unknown function: {function_name}"},
            )]
        )
    
    # now we want to update the function_call.args which is the args sent by the agent
    # update them to add the working directory that we have to set by our selves 
    # so we first need to copy the function_call.args to a new dict so we can update it
    # copy of the args and if function_call.args is None, we get an empty dictionary
    args = dict(function_call.args) if function_call.args else {}
    args["working_directory"] = "./calculator"

    # *********** the actual function call *************
    #To pass a whole dictionary to a function as keyword arguments is= function_name(**some_args).
    function_result=function_map[function_name](**args)
    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name= function_name,
                #Because from_function_response requires the response to be a dictionary,
                # we just added the string result into a "result" field.
                response = {"result": function_result},
            )
        ]
    )
        
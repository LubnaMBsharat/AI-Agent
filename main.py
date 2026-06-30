import os
from dotenv import load_dotenv
from google import genai
import argparse
from google.genai import types
from prompts import system_prompt
from call_function import available_functions ,call_function
import sys
def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key==None:
        raise Exception("api key not found")
    client = genai.Client(api_key= api_key)

    parser = argparse.ArgumentParser(description="chatbot")
    parser.add_argument("user_prompt",type=str,help="Add your text to Gemini")
    parser.add_argument("--verbose",action="store_true",help="Enable verbose output")
    args = parser.parse_args()
    messages: list[types.Content] = [types.Content(role ="user", parts=[
            types.Part(text= args.user_prompt)
        ])]
    
    #Wrap the entirety of your model-calling logic in a loop, so the agent can iterate
    # on a task until it's done working and has a final response for the user
    for _ in range(20):
        # to pass the system prompt to the model we need to pass an config object with  system_instruction parameter 
        # so we set the  system_instruction parameter to the system prompt we want
        response =client.models.generate_content(
            model='gemini-2.5-flash', contents=messages,
            config= types.GenerateContentConfig(
                tools =[available_functions],
                system_instruction=system_prompt,temperature=0 )
            )
        # To make sure in each iteration of the loop, the model is aware of all the messages 
        # and tool requests that it has generated so far, so we 
        # add a list of the model's response(s) conversation history, so the model can see them in future iterations.
        if response.candidates:
            for candidate in response.candidates:
                messages.append(candidate.content)

        verbose= False
        if(args.verbose):
            verbose = True
            #print(f'role="user": {args.user_prompt}')
            print(f"User prompt: {args.user_prompt}")
            if(response.usage_metadata == None):
                raise RuntimeError("There is no metadata usage in the response")
            else:
                print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
                print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

        # if there is any function calls in the response from the LLM print them : the first request
        # the second request is to actually call them for him
        function_results = []
        if response.function_calls:
            for function_call in response.function_calls:
                #print(f"Calling function: {function_call.name}({function_call.args})")
                function_call_result: types.Content =call_function(function_call,verbose)
                if not function_call_result.parts:
                    raise Exception("Empty .parts list from the types.Content object that return from call_function")
                if not isinstance(function_call_result.parts[0].function_response,types.FunctionResponse):
                    raise Exception("function_call_result.parts[0].function_response is not an instance from FunctionResponse")
                #This is where the actual function result must be
                if not function_call_result.parts[0].function_response.response:
                    raise Exception("The function_call_result.parts[0].function_response.response is None")
                function_results.append(function_call_result.parts[0])
                if verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
            #        
            messages.append(types.Content(role="user", parts=function_results))

        else:
            #The loop ends when the model doesn't request any more function calls
            print(f"Response:\n{response.text}")
            return
    else:
    # for .. else: If the maximum number of iterations is reached and the model still hasn't produced
        print("Error: Maximum iterations reached without a final response.")
        sys.exit(1)
    
if __name__ == "__main__":
    main()

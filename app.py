import os
import google.generativeai as genai
from dotenv import load_dotenv
import json

load_dotenv()

genai.configure(api_key=os.getenv('GOOGLE_API_KEY'))

def weather_in(city):
    simulated_responses = {
        "montevideo": {
            "temperature": 30,
            "condition": "sunny"
        },
        "porto alegre": {
            "temperature": 34,
            "condition": "windy"
        },
        "buenos aires": {
            "temperature": 29,
            "condition": "cloudy"
        },
        "santiago": {
            "temperature": 27,
            "condition": "raining"
        }
    }

    return simulated_responses.get(city.lower(), {"temperature":20, "condition": "unknown"})


def add_two_numbers(a,b):
    return a + b

ai_functions_declarations = [
    {
        "name": "weather_in",
        "description": "allow you to get the current weather on a given city",
        "parameters": {
            "type": "object",
            "properties": {
                "city": {
                    "type": "string",
                    "description": "city name to get the weather"
                }
            },
            "required": ["city"]
        }
    },
    {
        "name": "add_two_numbers",
       "description": "add two numbers",
        "parameters": {
            "type": "object",
            "properties": {
                "a": {
                    "type": "number",
                    "description": "first number to add"
                },
                "b": {
                    "type": "number",
                    "description": "second number to add"
                }
            },
            "required": ["a", "b"]
        }
    }
] 

ai_functions_mapping = {
    "weather_in": weather_in,
    "add_two_numbers": add_two_numbers
}

def start_conversation(message):
    model = genai.GenerativeModel(
        model_name='gemini-2.5-flash',
        tools=ai_functions_declarations
    )
    
    chat = model.start_chat()
    
    response = chat.send_message(message)
    
    if response.candidates[0].content.parts[0].function_call:
        function_call = response.candidates[0].content.parts[0].function_call
        
        print(f"\nLa IA quiere usar la función: {function_call.name}")
        print(f"Con los parámetros: {dict(function_call.args)}")
        
        function_name = function_call.name
        arguments = dict(function_call.args)
        
        if function_name in ai_functions_mapping:
            res = ai_functions_mapping[function_name](**arguments)
            print(f"Resultado de la función: {res}")
            
            response = chat.send_message(
                genai.protos.Content(
                    parts=[genai.protos.Part(
                        function_response=genai.protos.FunctionResponse(
                            name=function_name,
                            response={"result": res}
                        )
                    )]
                )
            )
    
    print(f"\nRespuesta final: {response.text}")
    return response.text

def main():
    print("Bienvenido FunctionGemma")
    
    examples = [
        "¿Qué clima hay en Montevideo?",
        "¿Cuánto es 15 más 27?"
    ]
    
    print("\nEjemplos de preguntas que puedes hacer:")
    for i, example_question in enumerate(examples, 1):
        print(f"  {i}. {example_question}")
    
    print("\n" + "-" * 60)
    
    while True:
        print("\n")
        user_input = input("Tu pregunta (o 'salir' para terminar): ").strip()
        
        if user_input.lower() in ['salir', 'exit', 'quit']:
            print("\n¡Hasta luego!")
            break
        
        if not user_input:
            continue
        
        try:
            start_conversation(user_input)
        except Exception as e:
            print(f"\nError: {e}")
            print(type(e))
            print("Por favor, intenta de nuevo más tarde.")

if __name__ == "__main__":
    main()

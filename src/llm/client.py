import json
import re
import litellm
from litellm import completion

litellm.drop_params = True

def generate_json(model: str, prompt: str, **kwargs) -> dict:
    """
    Generic LLM call forcing a JSON response via LiteLLM.
    Includes fallback logic to clean markdown formatting if the model 
    doesn't support native JSON formatting.
    """
    print(f"Routing request to {model} via LiteLLM...")
    
    response = completion(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        **kwargs
    )
    
    raw_response = response.choices[0].message.content
    
    # Clean the response in case the LLM returned markdown blocks (e.g., ```json ... ```)
    cleaned_response = raw_response.strip()
    if cleaned_response.startswith("```json"):
        cleaned_response = cleaned_response[7:]
    if cleaned_response.startswith("```"):
        cleaned_response = cleaned_response[3:]
    if cleaned_response.endswith("```"):
        cleaned_response = cleaned_response[:-3]
        
    cleaned_response = cleaned_response.strip()
    
    try:
        return json.loads(cleaned_response)
    except json.JSONDecodeError as e:
        print(f"Failed to parse JSON from {model}. Raw output:\n{raw_response}")
        raise e

def generate_text(model: str, prompt: str, **kwargs) -> str:
    """
    Standard text generation.
    """
    response = completion(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        **kwargs
    )
    return response.choices[0].message.content
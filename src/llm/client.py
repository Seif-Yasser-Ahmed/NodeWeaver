import json
from litellm import completion

def generate_json(model: str, prompt: str, **kwargs) -> dict:
    """
    Generic LLM call forcing a JSON response via LiteLLM.
    Used during ingestion for structured entity extraction.
    """
    print(f"Routing request to {model} via LiteLLM...")
    
    response = completion(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        **kwargs
    )
    # print(response)
    raw_json = response.choices[0].message.content
    # print(f"Raw JSON response: {raw_json}")
    if not raw_json.strip():
        raise ValueError("Received empty response from LLM.")
    # if not raw_json.strip().startswith("{"):
    #     raise ValueError("Expected a JSON object but got: " + raw_json)
    if raw_json.count("{") != raw_json.count("}"):
        raise ValueError("Mismatched braces in JSON response: " + raw_json)
    if raw_json.count("[") != raw_json.count("]"):
        raise ValueError("Mismatched brackets in JSON response: " + raw_json)
    if raw_json.strip().startswith("```json"):
        if raw_json.strip().endswith("```"):
            raw_json = raw_json.strip()[7:-3].strip()
        else:
            raise ValueError("Expected closing ``` in JSON response: " + raw_json)
        
    return json.loads(raw_json)

def generate_text(model: str, prompt: str, **kwargs) -> str:
    """
    Standard text generation.
    You will use this later in the inference/query phase.
    """
    response = completion(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        **kwargs
    )
    return response.choices[0].message.content
import json

def parse_llm_response(response_text):
    """Safely extracts and parses JSON from the LLM response."""
    text = response_text.strip()
    
    # Remove markdown code blocks if the LLM adds them
    if text.startswith("```json"):
        text = text[7:]
    elif text.startswith("```"):
        text = text[3:]
        
    if text.endswith("```"):
        text = text[:-3]
        
    text = text.strip()
    
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        print(f"Failed to parse JSON: {e}")
        print(f"Raw Text: {text}")
        return None

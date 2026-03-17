import random
import json

def get_ai_json_output(description: str) -> str:
    """
    Simulated LLM returning structured JSON.
    In real usage, use: `response = openai.chat.completions.create(...)`
    """
    desc_lower = description.lower()
    
    if any(word in desc_lower for word in ["fire", "accident", "bleeding"]):
        return '{"category": "emergency", "priority": "high"}'
    elif any(word in desc_lower for word in ["water", "pipe", "flooding", "leak", "pani"]):
        return '{"category": "water", "priority": "high"}'
    elif any(word in desc_lower for word in ["electricity", "power", "wire", "lights", "bijli", "current"]):
        return '{"category": "electricity", "priority": "high"}'
    elif any(word in desc_lower for word in ["garbage", "trash", "waste", "cleaning", "dump", "kachra"]):
        return '{"category": "garbage", "priority": "normal"}'
    elif any(word in desc_lower for word in ["pothole", "road", "street", "traffic", "sadak"]):
        return '{"category": "road", "priority": "normal"}'
    else:
        return '{"category": "other", "priority": "normal"}'

def classify_complaint(description: str) -> dict:
    """
    Simulates calling an LLM and formatting the output.
    Ensures categories and priorities match systemic enums.
    """
    VALID_CATEGORIES = ["road", "water", "electricity", "garbage", "emergency", "other"]
    VALID_PRIORITIES = ["high", "normal"]
    
    raw_output = get_ai_json_output(description)
    
    # 1. Safe JSON parsing with robust fallback
    try:
        parsed_json = json.loads(raw_output)
    except json.JSONDecodeError:
        # Guarantee no crash if AI hallucinates string format
        desc_lower = description.lower()
        cat = "other"
        pri = "normal"
        if "water" in desc_lower or "flood" in desc_lower: cat, pri = "water", "high"
        elif "road" in desc_lower or "pothole" in desc_lower: cat = "road"
        elif "fire" in desc_lower or "accident" in desc_lower: cat, pri = "emergency", "high"
        elif "electric" in desc_lower or "wire" in desc_lower: cat, pri = "electricity", "high"
        elif "garbage" in desc_lower or "trash" in desc_lower: cat = "garbage"
        parsed_json = {"category": cat, "priority": pri}
    
    # 2. Extract values or fallback
    category = parsed_json.get("category", "other").lower().strip()
    priority = parsed_json.get("priority", "normal").lower().strip()
    
    # 3. Final Rule-based Enforcement (Guardrails)
    if category not in VALID_CATEGORIES:
        category = "other"
    if priority not in VALID_PRIORITIES:
        priority = "normal"
        
    return {
        "category": category,
        "priority": priority,
        "confidence_score": round(random.uniform(0.85, 0.99), 2)
    }

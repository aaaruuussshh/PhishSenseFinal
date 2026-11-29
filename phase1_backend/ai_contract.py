"""Shared provider response validation before any risk score is calculated."""
import math
from copy import deepcopy

AI_RESULT_SCHEMA = {
    "type": "object",
    "properties": {
        "is_phishing": {"type": "boolean"},
        "confidence": {"type": "integer", "minimum": 0, "maximum": 100},
        "brand_impersonated": {"type": ["string", "null"]},
        "red_flags": {"type": "array", "items": {"type": "string"}, "maxItems": 6},
        "reasoning": {"type": "string"},
    },
    "required": ["is_phishing", "confidence", "brand_impersonated", "red_flags", "reasoning"],
    "additionalProperties": False,
}

# Make the local decoder enforce agreement between the boolean decision and
# brand/flag fields, rather than relying on prose instructions alone.
_positive_schema = deepcopy(AI_RESULT_SCHEMA)
_positive_schema['properties']['is_phishing'] = {'type': 'boolean', 'enum': [True]}
_negative_schema = deepcopy(AI_RESULT_SCHEMA)
_negative_schema['properties']['is_phishing'] = {'type': 'boolean', 'enum': [False]}
_negative_schema['properties']['brand_impersonated'] = {'type': 'null'}
_negative_schema['properties']['red_flags']['maxItems'] = 0
LOCAL_RESULT_SCHEMA = {'oneOf': [_positive_schema, _negative_schema]}


def validate_ai_result(value):
    if not isinstance(value, dict) or not set(AI_RESULT_SCHEMA["required"]).issubset(value):
        raise ValueError("AI response is missing required decision fields")
    if type(value["is_phishing"]) is not bool:
        raise ValueError("AI response requires a boolean phishing decision")
    confidence = value["confidence"]
    if (type(confidence) not in (int, float) or not 0 <= confidence <= 100
            or not math.isfinite(confidence)):
        raise ValueError("AI confidence must be a finite number from 0 to 100")
    brand = value["brand_impersonated"]
    if brand is not None and not isinstance(brand, str):
        raise ValueError("AI brand must be a string or null")
    flags = value["red_flags"]
    if (not isinstance(flags, list) or len(flags) > 20
            or any(not isinstance(flag, str) or not flag.strip() or len(flag) > 1000 for flag in flags)):
        raise ValueError("AI flags must be a bounded array of nonempty strings")
    reason = value["reasoning"]
    if not isinstance(reason, str) or not reason.strip():
        raise ValueError("AI reasoning must be nonempty text")
    normalized_brand = None if brand is None or brand.strip() in ("", "null", "none", "None") else brand.strip()[:200]
    if value['is_phishing'] is False and (normalized_brand is not None or flags):
        raise ValueError("Negative AI decision contradicts its impersonated brand or phishing flags")
    return {
        "is_phishing": value["is_phishing"], "confidence": confidence,
        "brand_impersonated": normalized_brand,
        "red_flags": list(dict.fromkeys(flag.strip() for flag in flags)),
        "reasoning": reason.strip()[:1200],
    }


def unavailable(reason, provider=None, mode="url_text_only", fallback=False):
    return {
        "ai_available": False, "is_phishing": None, "confidence": None,
        "brand_impersonated": None, "red_flags": [], "reasoning": reason,
        "analysisProvider": provider, "analysisMode": mode, "fallbackUsed": fallback,
    }


def provider_outcome(value, provider, mode, fallback=False):
    if isinstance(value, dict) and value.get("ai_available") is False:
        reason = value.get("reasoning")
        return unavailable(reason if isinstance(reason, str) and reason.strip() else "AI provider is unavailable.", provider, mode, fallback)
    try:
        result = validate_ai_result(value)
    except ValueError:
        return unavailable("AI provider did not return a valid structured decision. No AI verdict was produced.", provider, mode, fallback)
    if mode == "url_text_only":
        limitation = "Page could not be inspected; assessment uses URL/domain evidence only. "
        if not result["reasoning"].startswith(limitation):
            result["reasoning"] = limitation + result["reasoning"]
    return {**result, "ai_available": True, "analysisProvider": provider,
            "analysisMode": mode, "fallbackUsed": fallback}

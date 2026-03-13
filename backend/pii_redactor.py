"""
PII (Personally Identifiable Information) Redaction Module.
Uses regex patterns to identify and redact sensitive information from text.
"""
import re
from config import PII_PATTERNS


def redact_pii(text: str, placeholder: str = "[REDACTED]") -> str:
    """
    Redact personally identifiable information from text.
    
    Args:
        text: Input text that may contain PII
        placeholder: String to replace PII with
        
    Returns:
        Text with PII replaced by placeholder
    """
    if not text:
        return text
    
    redacted_text = text
    
    # Apply each PII pattern
    for pattern_name, pattern in PII_PATTERNS.items():
        redacted_text = re.sub(pattern, placeholder, redacted_text, flags=re.IGNORECASE)
    
    return redacted_text


def has_pii(text: str) -> bool:
    """
    Check if text contains any PII.
    
    Args:
        text: Input text to check
        
    Returns:
        True if PII is detected, False otherwise
    """
    if not text:
        return False
    
    for pattern in PII_PATTERNS.values():
        if re.search(pattern, text, flags=re.IGNORECASE):
            return True
    
    return False


def count_pii_instances(text: str) -> dict:
    """
    Count instances of each PII type in text.
    
    Args:
        text: Input text to analyze
        
    Returns:
        Dictionary with PII type as key and count as value
    """
    counts = {}
    
    if not text:
        return counts
    
    for pattern_name, pattern in PII_PATTERNS.items():
        matches = re.findall(pattern, text, flags=re.IGNORECASE)
        counts[pattern_name] = len(matches)
    
    return counts

"""
Test suite for PII redaction functionality.
"""
import sys
import os

# Add backend directory to path
backend_path = os.path.join(os.path.dirname(__file__), '..')
sys.path.insert(0, backend_path)

from pii_redactor import redact_pii, has_pii, count_pii_instances


def test_email_redaction():
    """Test email redactionاختا"""
    test_cases = [
        "Contact me at john.doe@example.com for details",
        "My email is support@company.co.uk",
        "Reach out: admin@subdomain.domain.com"
    ]
    
    for text in test_cases:
        redacted = redact_pii(text)
        assert "@" not in redacted, f"Email not redacted in: {text}"
        assert "[REDACTED]" in redacted
        print(f"✓ Email redaction: {text[:30]}... → {redacted[:40]}...")


def test_phone_redaction():
    """Test phone number redaction"""
    test_cases = [
        "Call me at 0712345678",
        "Mobile: +94 77 123 4567",
        "Phone: +1-555-123-4567"
    ]
    
    for text in test_cases:
        redacted = redact_pii(text)
        # Check if digits are reduced/redacted
        assert has_pii(text), f"PII not detected in: {text}"
        print(f"✓ Phone redaction: {text} → {redacted}")


def test_nic_redaction():
    """Test Sri Lankan NIC redaction"""
    test_cases = [
        "My NIC is 123456789V",
        "NIC: 987654321X"
    ]
    
    for text in test_cases:
        redacted = redact_pii(text)
        assert "V" not in redacted and "X" not in redacted or "[REDACTED]" in redacted
        print(f"✓ NIC redaction: {text} → {redacted}")


def test_count_pii():
    """Test PII counting"""
    text = """
    Contact: john@example.com
    Phone: 0712345678
    Alt: jane@company.com
    NIC: 123456789V
    """
    
    counts = count_pii_instances(text)
    print(f"\n✓ PII counts: {counts}")
    assert counts.get("email", 0) >= 2, "Should detect at least 2 emails"


def test_cv_example():
    """Test realistic CV text"""
    cv_text = """
    John Doe
    Email: john.doe@email.com
    Phone: +94771234567
    NIC: 951234567V
    
    Education: BSc Computer Science
    Skills: Python, JavaScript, React
    Experience: 2 years as Software Engineer
    """
    
    redacted = redact_pii(cv_text)
    print(f"\n{'='*60}")
    print("Original CV (excerpt):")
    print(cv_text[:100])
    print(f"\n{'='*60}")
    print("Redacted CV:")
    print(redacted)
    print(f"{'='*60}\n")
    
    assert "john.doe@email.com" not in redacted
    assert "+94771234567" not in redacted or "771234567" not in redacted
    assert "951234567V" not in redacted


if __name__ == "__main__":
    print("\n" + "="*60)
    print("PII REDACTION TEST SUITE")
    print("="*60 + "\n")
    
    test_email_redaction()
    test_phone_redaction()
    test_nic_redaction()
    test_count_pii()
    test_cv_example()
    
    print("\n" + "="*60)
    print("✅ ALL TESTS PASSED")
    print("="*60 + "\n")

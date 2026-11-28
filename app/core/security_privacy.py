"""Security and Privacy Hardening: PII Masking and Input Sanitization."""

import re
from typing import Any, Dict


class PrivacyGuard:
    """Masks Personally Identifiable Information (PII) before storing or logging."""

    AADHAAR_PATTERN = re.compile(r"\b(\d{4})\s?(\d{4})\s?(\d{4})\b")
    MOBILE_PATTERN = re.compile(r"\b([6-9]\d{2})\d{4}(\d{3})\b")
    EMAIL_PATTERN = re.compile(r"\b([a-zA-Z0-9_.+-]{1,2})[a-zA-Z0-9_.+-]*(@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+)\b")

    @classmethod
    def mask_pii(cls, text: str) -> str:
        """Mask Aadhaar, Mobile numbers, and emails in text."""
        if not text:
            return ""

        # Mask Aadhaar -> XXXX-XXXX-1234
        text = cls.AADHAAR_PATTERN.sub(r"XXXX-XXXX-\3", text)
        # Mask Mobile -> 987XXXX123
        text = cls.MOBILE_PATTERN.sub(r"\1XXXX\2", text)
        # Mask Email -> j***@gmail.com
        text = cls.EMAIL_PATTERN.sub(r"\1***\2", text)

        return text

    @classmethod
    def sanitize_input(cls, text: str) -> str:
        """Strip dangerous characters and excessive whitespace."""
        if not text:
            return ""
        # Remove null bytes and non-printable control chars except \n, \t
        sanitized = re.sub(r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]", "", text)
        return sanitized.strip()

"""Multilingual language detection service for Gujarati, Hindi, and English."""

import re
from typing import Tuple
from app.core.logging import get_logger

logger = get_logger("gsssb.lang_detect")


class LanguageDetector:
    """Detects primary language and explicit language switch requests."""

    # Explicit switch regex
    GUJARATI_SWITCH = re.compile(r"(?:ગુજરાતીમાં|in gujarati|speak gujarati|switch to gujarati)", re.IGNORECASE)
    HINDI_SWITCH = re.compile(r"(?:हिंदी में|in hindi|speak hindi|switch to hindi|हिंदी में समझाइए)", re.IGNORECASE)
    ENGLISH_SWITCH = re.compile(r"(?:in english|speak english|switch to english|explain in english)", re.IGNORECASE)

    # Unicode ranges
    GUJARATI_RANGE = re.compile(r"[\u0A80-\u0AFF]")
    DEVANAGARI_RANGE = re.compile(r"[\u0900-\u097F]")
    LATIN_RANGE = re.compile(r"[a-zA-Z]")

    def detect(self, text: str, current_language: str = "gu") -> Tuple[str, bool]:
        """
        Detect text language.
        Returns: (detected_language_code, is_explicit_switch_request)
        """
        if not text or not text.strip():
            return current_language, False

        text_clean = text.strip()

        # Check explicit switch requests first
        if self.GUJARATI_SWITCH.search(text_clean):
            logger.info("Explicit switch to Gujarati requested.")
            return "gu", True
        if self.HINDI_SWITCH.search(text_clean):
            logger.info("Explicit switch to Hindi requested.")
            return "hi", True
        if self.ENGLISH_SWITCH.search(text_clean):
            logger.info("Explicit switch to English requested.")
            return "en", True

        # Script character counting
        gu_chars = len(self.GUJARATI_RANGE.findall(text_clean))
        hi_chars = len(self.DEVANAGARI_RANGE.findall(text_clean))
        en_chars = len(self.LATIN_RANGE.findall(text_clean))

        total_indic = gu_chars + hi_chars
        if gu_chars > 0 and gu_chars >= hi_chars:
            return "gu", False
        if hi_chars > 0 and hi_chars > gu_chars:
            return "hi", False
        if en_chars > 0 and total_indic == 0:
            return "en", False

        # Fallback to current session language
        return current_language, False


_detector_singleton = LanguageDetector()


def get_language_detector() -> LanguageDetector:
    return _detector_singleton

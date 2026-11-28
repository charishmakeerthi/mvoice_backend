"""Recruitment query intent classification service."""

from dataclasses import dataclass
import re
from typing import Optional, Tuple
from app.core.logging import get_logger

logger = get_logger("gsssb.intent")


@dataclass
class IntentResult:
    """Classified intent with confidence score."""

    intent: str
    confidence: float
    matched_keyword: Optional[str] = None


class IntentDetector:
    """Multi-lingual intent classification engine for GSSSB recruitment."""

    INTENT_RULES = {
        "HUMAN_ESCALATION": [
            r"(?:human|agent|operator|representative|talk to person|helpdesk|માનવ|ઓપરેટર|પ્રતિનિધિ|વાત કરવી છે|માનવ સહાયક|એજન્ટ|एजेंट|ऑपरेटर|अधिकारी|बात करनी है)",
            r"(?:complaint|dispute|fraud|problem with payment|double fee|પૈસા કપાઈ ગયા|પેમેન્ટ સમસ્યા)",
        ],
        "CUT_OFF": [
            r"(?:cut off|cutoff|cut-off|qualifying marks|previous year cut off|કટ ઓફ|કટ-ઓફ|કટઓફ|મેરિટ અટક્યું|કેટલા માર્ક્સ|कटऑफ|कट ऑफ|कट-ऑफ)",
        ],
        "APPLICATION_DEADLINE": [
            r"(?:last date|deadline|closing date|end date|when does the application|window close|ક્યારે પૂરી થશે|છેલ્લી તારીખ|અંતિમ તારીખ|લાસ્ટ ડેટ|અંતિમ તિથિ|अंतिम तिथि|अंतिम तारीख|आखिरी तारीख|लास्ट डेट)",
        ],
        "APPLICATION_FEE": [
            r"(?:application fee|examination fee|exam fee|fees|fee payment|charges|exempted from fee|ચલણ|કેટલી ફી|ફી ભરવી|પરીક્ષા ફી|કેટલી ફી ભરવાની|शुल्क|परीक्षा शुल्क|फीस कितनी|फीस)",
        ],
        "RESERVATION": [
            r"(?:age relaxation|non creamy layer|nclc|sebc|sc\b|st\b|ews|women reservation|upper age relaxation|વય છૂટછાટ|કેટલી છૂટછાટ|નોન ક્રિમિલિયર|મહિલા અનામત|અનામત વર્ગ|आरक्षण|आयु में कितनी छूट|आयु में छूट|आयु छूट|छूट)",
            r"(?<!બિન\s)(?<!બિન-)અનામત",
        ],
        "REQUIRED_DOCUMENTS": [
            r"(?:documents required|photo and signature|specifications|photo and signature file size|photo size|signature|upload documents|જરૂરી દસ્તાવેજો|કયા પુરાવા|સર્ટિફિકેટ|ફોટો અને સહી|ફોટો સાઇઝ|દસ્તાવેજ|દસ્તાવેજો|दस्तावेज|कागजात|प्रमाण पत्र|फोटो और हस्ताक्षर|हस्ताक्षर)",
        ],
        "EXAM_CENTER": [
            r"(?:exam center|centers|venue|city for exam|cities|પરીક્ષા કેન્દ્ર|સેન્ટર ક્યાં|કયા શહેરમાં|કયા કેન્દ્રો|परीक्षा केंद्र|सेंटर कहाँ|किन-किन शहरों|शहरों में)",
        ],
        "APPLICATION_PROCESS": [
            r"(?:how to apply|apply online|how can i apply|registration process|form filling|અરજી કેવી રીતે કરવી|ફોર્મ ભરવું|ઓનલાઇન અરજી|आवेदन कैसे करें|फॉर्म कैसे भरें|रजिस्ट्रेशन)",
        ],
        "STATUS_QUERY": [
            r"(?:application status|check status|confirmation status|અરજીની સ્થિતિ|અરજી સ્થિતિ|સ્ટેટસ તપાસો|आवेदन स्थिति|स्टेटस)",
        ],
        "GENERAL_FAQ": [
            r"(?:other states|outside gujarat|outside|residing outside|helpline|official website|બીજા રાજ્યના|બીજા રાજ્ય|અન્ય રાજ્યો|ઓજસ|સહાયતા|अन्य राज्य|दूसरे राज्यों|दूसरे राज्य)",
        ],
        "ADMIT_CARD": [
            r"(?:admit card|call letter|hall ticket|download admit|કોલલેટર|હોલ ટિકિટ|કોલ લેટર ડાઉનલોડ|કોલ લેટર|एडमिट કાર્ડ|एडमिट कार्ड|कॉल लेटर|हॉल टिकट)",
        ],
        "EXAM_DATE": [
            r"(?:exam date|exam schedule|when is exam|exam timing|પરીક્ષા ક્યારે છે|પરીક્ષા તારીખ|ક્યારે લેવાશે|તારીખ કઈ છે|परीक्षा कब है|परीक्षा तिथि)",
        ],
        "SYLLABUS": [
            r"(?:syllabus|exam pattern|scheme of exam|topics|marks distribution|નેગેટિવ માર્કિંગ|negative marking|નેગેટિવ|સિલેબસ|અભ્યાસક્રમ|પરીક્ષા પદ્ધતિ|ગુણભાર|કયા વિષયો|કેટલા માર્ક્સ|पाठ्यक्रम|पैटर्न|सिलेबस|नेगेटिव)",
        ],
        "EDUCATIONAL_QUALIFICATION": [
            r"(?:qualification|degree|eligibility criteria|graduate|education required|b\.com|bachelor|લાયકાત|શૈક્ષણિક લાયકાત|ડિગ્રી|ગ્રેજ્યુએશન|ભણેલા|યોગ્યતા|શૈક્ષણિક|યોગ્ય|पात्रता|योग्यता|शैक्षणिक योग्यता|न्यूनतम शैक्षणिक योग्यता|डिग्री|स्नातक)",
        ],
        "AGE_LIMIT": [
            r"(?:\bage\b|age limit|maximum age|minimum age|how old|age criteria|વયમર્યાદા|ઉંમરની મર્યાદા|વય મર્યાદા|કેટલી ઉંમર|વય|ઉંમર|आयु सीमा|उम्र कितनी|आयु क्या|उम्र|आयु)",
        ],
        "RESULT": [
            r"(?:result|merit list|selection list|when result|પરિણામ|મેરિટ યાદી|રિઝલ્ટ ક્યારે|પરિણામ ક્યારે|रिजल्ट|परिणाम|मेरिट लिस्ट)",
        ],
        "ADVERTISEMENT_DETAILS": [
            r"(?:advertisement|adverstidemner|notification|total post|total vacancies|vacancies|posts|advt|જાહેરાત 212|જાહેરાત 213|જાહેરાતમાં કુલ|કેટલી જગ્યા|કેટલા પદ|ભરતી વિગત|પોસ્ટ|વિશે જણાવો|विज्ञापन|कुल पद|कुल कितने पद|भर्ती)",
        ],
    }

    OUT_OF_SCOPE_KEYWORDS = [
        "railway", "રેલવે", "रेलवे", "delhi", "embassy", "london", "ministry of external",
        "आयकर", "income tax", "ટ્રાન્સફર", "transfer", "બદલી", "પાસપોર્ટ ઓફિસ"
    ]

    def detect_intent(self, query: str) -> IntentResult:
        """Classify user query text into recruitment intent."""
        if not query or not query.strip():
            return IntentResult(intent="UNKNOWN", confidence=0.0)

        q_clean = query.strip()
        q_lower = q_clean.lower()

        # Check for explicit out-of-scope keywords
        for kw in self.OUT_OF_SCOPE_KEYWORDS:
            if kw in q_lower:
                logger.info(f"Out-of-scope keyword matched: {kw} -> UNKNOWN")
                return IntentResult(intent="UNKNOWN", confidence=0.95, matched_keyword=kw)

        # Iterate over specific intent rules
        for intent, patterns in self.INTENT_RULES.items():
            for pattern in patterns:
                match = re.search(pattern, q_clean, re.IGNORECASE)
                if match:
                    logger.info(f"Intent classified: {intent} (matched: '{match.group(0)}')")
                    return IntentResult(
                        intent=intent,
                        confidence=0.95,
                        matched_keyword=match.group(0),
                    )

        # Fallback to general recruitment query or unknown
        if len(q_clean.split()) > 1:
            return IntentResult(intent="ADVERTISEMENT_DETAILS", confidence=0.60)

        return IntentResult(intent="UNKNOWN", confidence=0.30)


_intent_singleton = IntentDetector()


def get_intent_detector() -> IntentDetector:
    return _intent_singleton

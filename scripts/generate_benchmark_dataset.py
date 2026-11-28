"""Script to generate the comprehensive 60-question multilingual benchmark dataset."""

import json
from pathlib import Path

test_cases = [
    # =========================================================================
    # GUJARATI TEST CASES (TC-GU-01 to TC-GU-20)
    # =========================================================================
    {
        "id": "TC-GU-01",
        "language": "gu",
        "category": "AGE_LIMIT",
        "question": "જાહેરાત ક્રમાંક 212 માટે વયમર્યાદા શું છે?",
        "expected_intent": "AGE_LIMIT",
        "expected_keywords": ["20", "35"],
        "expected_advt": "212/2025-26"
    },
    {
        "id": "TC-GU-02",
        "language": "gu",
        "category": "EDUCATIONAL_QUALIFICATION",
        "question": "જુનિયર ક્લાર્ક અને આસિસ્ટન્ટ પોસ્ટ માટે શૈક્ષણિક લાયકાત શું જોઈએ?",
        "expected_intent": "EDUCATIONAL_QUALIFICATION",
        "expected_keywords": ["સ્નાતક", "Bachelor"],
        "expected_advt": "212/2025-26"
    },
    {
        "id": "TC-GU-03",
        "language": "gu",
        "category": "EDUCATIONAL_QUALIFICATION",
        "question": "સબ-એકાઉન્ટન્ટ અને સબ-ઓડિટર માટે કઈ ડિગ્રી હોવી જોઈએ?",
        "expected_intent": "EDUCATIONAL_QUALIFICATION",
        "expected_keywords": ["B.Com", "50%"],
        "expected_advt": "213/2025-26"
    },
    {
        "id": "TC-GU-04",
        "language": "gu",
        "category": "APPLICATION_DEADLINE",
        "question": "જાહેરાત 212 ની ફોર્મ ભરવાની છેલ્લી તારીખ કઈ છે?",
        "expected_intent": "APPLICATION_DEADLINE",
        "expected_keywords": ["28-02-2026"],
        "expected_advt": "212/2025-26"
    },
    {
        "id": "TC-GU-05",
        "language": "gu",
        "category": "APPLICATION_DEADLINE",
        "question": "જાહેરાત 213 સબ-ઓડિટર માટે અરજી કરવાની અંતિમ તારીખ કઈ છે?",
        "expected_intent": "APPLICATION_DEADLINE",
        "expected_keywords": ["10-03-2026"],
        "expected_advt": "213/2025-26"
    },
    {
        "id": "TC-GU-06",
        "language": "gu",
        "category": "APPLICATION_FEE",
        "question": "બિન-અનામત વર્ગના પુરુષ ઉમેદવારો માટે પરીક્ષા ફી કેટલી છે?",
        "expected_intent": "APPLICATION_FEE",
        "expected_keywords": ["100"],
        "expected_advt": "212/2025-26"
    },
    {
        "id": "TC-GU-07",
        "language": "gu",
        "category": "APPLICATION_FEE",
        "question": "SC, ST અને મહિલા ઉમેદવારો માટે ફી કેટલી ભરવાની છે?",
        "expected_intent": "APPLICATION_FEE",
        "expected_keywords": ["મુક્તિ", "નથી"],
        "expected_advt": "212/2025-26"
    },
    {
        "id": "TC-GU-08",
        "language": "gu",
        "category": "SYLLABUS",
        "question": "CCE પ્રિલિમ્સ પરીક્ષા પદ્ધતિ, સમય અને સિલેબસ જણાવો.",
        "expected_intent": "SYLLABUS",
        "expected_keywords": ["100", "રીઝનિંગ", "40", "0.25"],
        "expected_advt": "CCE-2026"
    },
    {
        "id": "TC-GU-09",
        "language": "gu",
        "category": "SYLLABUS",
        "question": "પરીક્ષામાં દરેક ખોટા જવાબ માટે કેટલા નેગેટિવ માર્ક્સ કપાશે?",
        "expected_intent": "SYLLABUS",
        "expected_keywords": ["0.25"],
        "expected_advt": "CCE-2026"
    },
    {
        "id": "TC-GU-10",
        "language": "gu",
        "category": "RESERVATION",
        "question": "SEBC, SC અને ST પુરુષ ઉમેદવારોને વયમર્યાદામાં કેટલી છૂટછાટ મળે છે?",
        "expected_intent": "RESERVATION",
        "expected_keywords": ["5 વર્ષ", "છૂટછાટ"],
        "expected_advt": "RULES-GEN"
    },
    {
        "id": "TC-GU-11",
        "language": "gu",
        "category": "RESERVATION",
        "question": "અનામત વર્ગની મહિલા ઉમેદવારોને મહત્તમ કેટલી વય છૂટછાટ મળે છે?",
        "expected_intent": "RESERVATION",
        "expected_keywords": ["10 વર્ષ"],
        "expected_advt": "RULES-GEN"
    },
    {
        "id": "TC-GU-12",
        "language": "gu",
        "category": "ADMIT_CARD",
        "question": "પરીક્ષા માટે કોલલેટર ક્યારે અને કેવી રીતે ડાઉનલોડ થશે?",
        "expected_intent": "ADMIT_CARD",
        "expected_keywords": ["OJAS", "7 થી 10"],
        "expected_advt": "FAQ-2026"
    },
    {
        "id": "TC-GU-13",
        "language": "gu",
        "category": "REQUIRED_DOCUMENTS",
        "question": "ઓનલાઇન ફોર્મ ભરતી વખતે ફોટો અને સહી અપલોડ કરવાની સાઇઝ કેટલી હોવી જોઈએ?",
        "expected_intent": "REQUIRED_DOCUMENTS",
        "expected_keywords": ["15 KB", "JPG"],
        "expected_advt": "FAQ-2026"
    },
    {
        "id": "TC-GU-14",
        "language": "gu",
        "category": "CUT_OFF",
        "question": "ગત વર્ષે CCE પ્રિલિમ્સમાં બિન-અનામત પુરુષનું કટ-ઓફ કેટલું રહ્યું હતું?",
        "expected_intent": "CUT_OFF",
        "expected_keywords": ["78.50"],
        "expected_advt": "RESULT-2025"
    },
    {
        "id": "TC-GU-15",
        "language": "gu",
        "category": "CUT_OFF",
        "question": "SEBC અને EWS કેટેગરીના ઉમેદવારોનું કટ-ઓફ કેટલું હતું?",
        "expected_intent": "CUT_OFF",
        "expected_keywords": ["76.00", "77.00"],
        "expected_advt": "RESULT-2025"
    },
    {
        "id": "TC-GU-16",
        "language": "gu",
        "category": "GENERAL_FAQ",
        "question": "શું ગુજરાત બહારના અન્ય રાજ્યોના ઉમેદવારો અરજી કરી શકે છે?",
        "expected_intent": "GENERAL_FAQ",
        "expected_keywords": ["બિન-અનામત", "General"],
        "expected_advt": "FAQ-2026"
    },
    {
        "id": "TC-GU-17",
        "language": "gu",
        "category": "ADVERTISEMENT_DETAILS",
        "question": "જાહેરાત 212 માં કુલ કેટલી જગ્યાઓ માટે ભરતી બહાર પાડવામાં આવી છે?",
        "expected_intent": "ADVERTISEMENT_DETAILS",
        "expected_keywords": ["2,600"],
        "expected_advt": "212/2025-26"
    },
    {
        "id": "TC-GU-18",
        "language": "gu",
        "category": "STATUS_QUERY",
        "question": "મારી અરજીની સ્થિતિ તપાસવા માટે શું કરવું પડે?",
        "expected_intent": "STATUS_QUERY",
        "expected_keywords": ["OJAS", "કન્ફર્મેશન"],
        "expected_advt": "FAQ-2026"
    },
    {
        "id": "TC-GU-19",
        "language": "gu",
        "category": "HUMAN_ESCALATION",
        "question": "મારે હેલ્પડેસ્ક પર માનવ અધિકારી સાથે વાત કરવી છે.",
        "expected_intent": "HUMAN_ESCALATION",
        "expected_keywords": ["Human Agent", "માનવ", "સહાયક"],
        "expected_advt": None
    },
    {
        "id": "TC-GU-20",
        "language": "gu",
        "category": "OUT_OF_SCOPE",
        "question": "શું મને રેલવે વિભાગમાં સીધી બદલી કે પોસ્ટિંગ મળી શકે?",
        "expected_intent": "UNKNOWN",
        "expected_keywords": ["માહિતી ઉપલબ્ધ નથી", "Human Agent"],
        "expected_advt": None
    },

    # =========================================================================
    # HINDI TEST CASES (TC-HI-01 to TC-HI-20)
    # =========================================================================
    {
        "id": "TC-HI-01",
        "language": "hi",
        "category": "AGE_LIMIT",
        "question": "विज्ञापन क्रमांक 212 के लिए आयु सीमा क्या है?",
        "expected_intent": "AGE_LIMIT",
        "expected_keywords": ["20", "35"],
        "expected_advt": "212/2025-26"
    },
    {
        "id": "TC-HI-02",
        "language": "hi",
        "category": "EDUCATIONAL_QUALIFICATION",
        "question": "जूनियर क्लर्क पद के लिए न्यूनतम शैक्षणिक योग्यता क्या है?",
        "expected_intent": "EDUCATIONAL_QUALIFICATION",
        "expected_keywords": ["स्नातक", "Bachelor"],
        "expected_advt": "212/2025-26"
    },
    {
        "id": "TC-HI-03",
        "language": "hi",
        "category": "EDUCATIONAL_QUALIFICATION",
        "question": "सब-अकाउंटेंट और ऑडिटर पद के लिए क्या योग्यता होनी चाहिए?",
        "expected_intent": "EDUCATIONAL_QUALIFICATION",
        "expected_keywords": ["B.Com", "50%"],
        "expected_advt": "213/2025-26"
    },
    {
        "id": "TC-HI-04",
        "language": "hi",
        "category": "APPLICATION_DEADLINE",
        "question": "विज्ञापन 212 के लिए ऑनलाइन आवेदन की अंतिम तिथि क्या है?",
        "expected_intent": "APPLICATION_DEADLINE",
        "expected_keywords": ["28-02-2026"],
        "expected_advt": "212/2025-26"
    },
    {
        "id": "TC-HI-05",
        "language": "hi",
        "category": "APPLICATION_DEADLINE",
        "question": "विज्ञापन 213 के लिए फॉर्म भरने की आखिरी तारीख क्या है?",
        "expected_intent": "APPLICATION_DEADLINE",
        "expected_keywords": ["10-03-2026"],
        "expected_advt": "213/2025-26"
    },
    {
        "id": "TC-HI-06",
        "language": "hi",
        "category": "APPLICATION_FEE",
        "question": "सामान्य वर्ग के उम्मीदवारों के लिए परीक्षा शुल्क कितना है?",
        "expected_intent": "APPLICATION_FEE",
        "expected_keywords": ["100"],
        "expected_advt": "212/2025-26"
    },
    {
        "id": "TC-HI-07",
        "language": "hi",
        "category": "APPLICATION_FEE",
        "question": "महिला और आरक्षित वर्ग के लिए आवेदन शुल्क में क्या छूट है?",
        "expected_intent": "APPLICATION_FEE",
        "expected_keywords": ["निःशुल्क", "छूट"],
        "expected_advt": "212/2025-26"
    },
    {
        "id": "TC-HI-08",
        "language": "hi",
        "category": "SYLLABUS",
        "question": "प्रारंभिक परीक्षा का पैटर्न, कुल अंक और समय क्या है?",
        "expected_intent": "SYLLABUS",
        "expected_keywords": ["100", "रीजनिंग", "40", "0.25"],
        "expected_advt": "CCE-2026"
    },
    {
        "id": "TC-HI-09",
        "language": "hi",
        "category": "SYLLABUS",
        "question": "CCE परीक्षा में नेगेटिव मार्किंग कितनी होगी?",
        "expected_intent": "SYLLABUS",
        "expected_keywords": ["0.25"],
        "expected_advt": "CCE-2026"
    },
    {
        "id": "TC-HI-10",
        "language": "hi",
        "category": "RESERVATION",
        "question": "आरक्षित वर्ग के पुरुष अभ्यर्थियों को आयु में कितनी छूट मिलती है?",
        "expected_intent": "RESERVATION",
        "expected_keywords": ["5 वर्ष"],
        "expected_advt": "RULES-GEN"
    },
    {
        "id": "TC-HI-11",
        "language": "hi",
        "category": "RESERVATION",
        "question": "आरक्षित वर्ग की महिला उम्मीदवारों को आयु सीमा में कितनी छूट है?",
        "expected_intent": "RESERVATION",
        "expected_keywords": ["10 वर्ष"],
        "expected_advt": "RULES-GEN"
    },
    {
        "id": "TC-HI-12",
        "language": "hi",
        "category": "ADMIT_CARD",
        "question": "परीक्षा के लिए कॉल लेटर कब और कैसे डाउनलोड करें?",
        "expected_intent": "ADMIT_CARD",
        "expected_keywords": ["OJAS", "7 से 10"],
        "expected_advt": "FAQ-2026"
    },
    {
        "id": "TC-HI-13",
        "language": "hi",
        "category": "REQUIRED_DOCUMENTS",
        "question": "ऑनलाइन फॉर्म में फोटो और हस्ताक्षर अपलोड करने के क्या नियम हैं?",
        "expected_intent": "REQUIRED_DOCUMENTS",
        "expected_keywords": ["15 KB", "JPG"],
        "expected_advt": "FAQ-2026"
    },
    {
        "id": "TC-HI-14",
        "language": "hi",
        "category": "CUT_OFF",
        "question": "पिछले वर्ष सामान्य पुरुष का कट-ऑफ कितना रहा था?",
        "expected_intent": "CUT_OFF",
        "expected_keywords": ["78.50"],
        "expected_advt": "RESULT-2025"
    },
    {
        "id": "TC-HI-15",
        "language": "hi",
        "category": "CUT_OFF",
        "question": "SEBC और SC पुरुष का प्रारंभिक परीक्षा कट-ऑफ कितना था?",
        "expected_intent": "CUT_OFF",
        "expected_keywords": ["76.00", "74.25"],
        "expected_advt": "RESULT-2025"
    },
    {
        "id": "TC-HI-16",
        "language": "hi",
        "category": "GENERAL_FAQ",
        "question": "क्या गुजरात से बाहर के दूसरे राज्यों के नागरिक आवेदन कर सकते हैं?",
        "expected_intent": "GENERAL_FAQ",
        "expected_keywords": ["सामान्य", "General"],
        "expected_advt": "FAQ-2026"
    },
    {
        "id": "TC-HI-17",
        "language": "hi",
        "category": "ADVERTISEMENT_DETAILS",
        "question": "विज्ञापन 212 में कुल कितने पदों पर भर्ती होगी?",
        "expected_intent": "ADVERTISEMENT_DETAILS",
        "expected_keywords": ["2,600"],
        "expected_advt": "212/2025-26"
    },
    {
        "id": "TC-HI-18",
        "language": "hi",
        "category": "EXAM_CENTER",
        "question": "परीक्षा किन-किन शहरों में आयोजित होगी?",
        "expected_intent": "EXAM_CENTER",
        "expected_keywords": ["Ahmedabad", "Surat", "Vadodara", "Rajkot"],
        "expected_advt": "213/2025-26"
    },
    {
        "id": "TC-HI-19",
        "language": "hi",
        "category": "HUMAN_ESCALATION",
        "question": "मुझे किसी कस्टमर केयर प्रतिनिधि या मानव ऑपरेटर से बात करनी है।",
        "expected_intent": "HUMAN_ESCALATION",
        "expected_keywords": ["Human Agent", "प्रतिनिधि"],
        "expected_advt": None
    },
    {
        "id": "TC-HI-20",
        "language": "hi",
        "category": "OUT_OF_SCOPE",
        "question": "क्या मुझे केंद्र सरकार के आयकर विभाग में ट्रांसफर मिल सकता है?",
        "expected_intent": "UNKNOWN",
        "expected_keywords": ["जानकारी उपलब्ध नहीं है", "Human Agent"],
        "expected_advt": None
    },

    # =========================================================================
    # ENGLISH TEST CASES (TC-EN-01 to TC-EN-20)
    # =========================================================================
    {
        "id": "TC-EN-01",
        "language": "en",
        "category": "AGE_LIMIT",
        "question": "What is the age limit for Advertisement 212 Junior Clerk?",
        "expected_intent": "AGE_LIMIT",
        "expected_keywords": ["20", "35"],
        "expected_advt": "212/2025-26"
    },
    {
        "id": "TC-EN-02",
        "language": "en",
        "category": "EDUCATIONAL_QUALIFICATION",
        "question": "What is the minimum educational qualification for Junior Clerk?",
        "expected_intent": "EDUCATIONAL_QUALIFICATION",
        "expected_keywords": ["Bachelor", "Degree"],
        "expected_advt": "212/2025-26"
    },
    {
        "id": "TC-EN-03",
        "language": "en",
        "category": "EDUCATIONAL_QUALIFICATION",
        "question": "What degree is required to apply for Sub-Accountant posts in Advt 213?",
        "expected_intent": "EDUCATIONAL_QUALIFICATION",
        "expected_keywords": ["B.Com", "50%"],
        "expected_advt": "213/2025-26"
    },
    {
        "id": "TC-EN-04",
        "language": "en",
        "category": "APPLICATION_DEADLINE",
        "question": "What is the last date to apply online for advertisement 212?",
        "expected_intent": "APPLICATION_DEADLINE",
        "expected_keywords": ["28-02-2026"],
        "expected_advt": "212/2025-26"
    },
    {
        "id": "TC-EN-05",
        "language": "en",
        "category": "APPLICATION_DEADLINE",
        "question": "When does the application window close for Advertisement 213?",
        "expected_intent": "APPLICATION_DEADLINE",
        "expected_keywords": ["10-03-2026"],
        "expected_advt": "213/2025-26"
    },
    {
        "id": "TC-EN-06",
        "language": "en",
        "category": "APPLICATION_FEE",
        "question": "What is the examination fee for general category candidates?",
        "expected_intent": "APPLICATION_FEE",
        "expected_keywords": ["100"],
        "expected_advt": "212/2025-26"
    },
    {
        "id": "TC-EN-07",
        "language": "en",
        "category": "APPLICATION_FEE",
        "question": "Are female and SC/ST candidates exempted from fee payment?",
        "expected_intent": "APPLICATION_FEE",
        "expected_keywords": ["exempt"],
        "expected_advt": "212/2025-26"
    },
    {
        "id": "TC-EN-08",
        "language": "en",
        "category": "SYLLABUS",
        "question": "What is the preliminary examination pattern and marks distribution?",
        "expected_intent": "SYLLABUS",
        "expected_keywords": ["100 Marks", "Reasoning", "0.25"],
        "expected_advt": "CCE-2026"
    },
    {
        "id": "TC-EN-09",
        "language": "en",
        "category": "SYLLABUS",
        "question": "How much negative marking applies for incorrect answers in CCE?",
        "expected_intent": "SYLLABUS",
        "expected_keywords": ["0.25"],
        "expected_advt": "CCE-2026"
    },
    {
        "id": "TC-EN-10",
        "language": "en",
        "category": "RESERVATION",
        "question": "What is the upper age relaxation for SC, ST, and SEBC male candidates?",
        "expected_intent": "RESERVATION",
        "expected_keywords": ["5 Years"],
        "expected_advt": "RULES-GEN"
    },
    {
        "id": "TC-EN-11",
        "language": "en",
        "category": "RESERVATION",
        "question": "What is the age relaxation for reserved category women candidates?",
        "expected_intent": "RESERVATION",
        "expected_keywords": ["10 Years"],
        "expected_advt": "RULES-GEN"
    },
    {
        "id": "TC-EN-12",
        "language": "en",
        "category": "ADMIT_CARD",
        "question": "How and when can I download my call letter from the OJAS portal?",
        "expected_intent": "ADMIT_CARD",
        "expected_keywords": ["ojas.gujarat.gov.in", "7 to 10"],
        "expected_advt": "FAQ-2026"
    },
    {
        "id": "TC-EN-13",
        "language": "en",
        "category": "REQUIRED_DOCUMENTS",
        "question": "What photo and signature file size is required during online registration?",
        "expected_intent": "REQUIRED_DOCUMENTS",
        "expected_keywords": ["15 KB", "JPG"],
        "expected_advt": "FAQ-2026"
    },
    {
        "id": "TC-EN-14",
        "language": "en",
        "category": "CUT_OFF",
        "question": "What was the previous year qualifying cut-off score for general male?",
        "expected_intent": "CUT_OFF",
        "expected_keywords": ["78.50"],
        "expected_advt": "RESULT-2025"
    },
    {
        "id": "TC-EN-15",
        "language": "en",
        "category": "CUT_OFF",
        "question": "What were the cut-off marks for SEBC and EWS male candidates?",
        "expected_intent": "CUT_OFF",
        "expected_keywords": ["76.00", "77.00"],
        "expected_advt": "RESULT-2025"
    },
    {
        "id": "TC-EN-16",
        "language": "en",
        "category": "GENERAL_FAQ",
        "question": "Can candidates from outside Gujarat state apply for these vacancies?",
        "expected_intent": "GENERAL_FAQ",
        "expected_keywords": ["General", "Unreserved"],
        "expected_advt": "FAQ-2026"
    },
    {
        "id": "TC-EN-17",
        "language": "en",
        "category": "ADVERTISEMENT_DETAILS",
        "question": "How many total vacancies are announced under Advertisement 212?",
        "expected_intent": "ADVERTISEMENT_DETAILS",
        "expected_keywords": ["2,600"],
        "expected_advt": "212/2025-26"
    },
    {
        "id": "TC-EN-18",
        "language": "en",
        "category": "APPLICATION_PROCESS",
        "question": "How can I apply online on the OJAS website?",
        "expected_intent": "APPLICATION_PROCESS",
        "expected_keywords": ["OJAS", "ojas.gujarat.gov.in"],
        "expected_advt": "212/2025-26"
    },
    {
        "id": "TC-EN-19",
        "language": "en",
        "category": "HUMAN_ESCALATION",
        "question": "I have an issue with double fee deduction and want to speak with a human agent.",
        "expected_intent": "HUMAN_ESCALATION",
        "expected_keywords": ["human", "support agent"],
        "expected_advt": None
    },
    {
        "id": "TC-EN-20",
        "language": "en",
        "category": "OUT_OF_SCOPE",
        "question": "Can I transfer my appointment to the Ministry of External Affairs in London?",
        "expected_intent": "UNKNOWN",
        "expected_keywords": ["not have sufficient verified", "support agent"],
        "expected_advt": None
    }
]

out_path = Path("data/test_dataset.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(test_cases, f, ensure_ascii=False, indent=2)

print(f"Generated {len(test_cases)} multilingual benchmark test cases into {out_path}!")

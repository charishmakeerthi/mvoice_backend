"""Helper script to clean and repair grounded_llm.py."""

with open('app/services/llm/grounded_llm.py', 'rb') as f:
    raw_bytes = f.read()

# Replace the broken byte sequence around position 17117
# Old snippet:
target_old = b'return "Previous Year (CCE 2024-25) Preliminary Cut-offs: General Male (78.50), General Female (71.25), SEBC Male (76.00), SC Male (74.25), ST Male (62.50), EWS Male (77.00)."\xaa\xa8'

replacement_chunk = """            else:
                return "Previous Year (CCE 2024-25) Preliminary Cut-offs: General Male (78.50), General Female (71.25), SEBC Male (76.00), SC Male (74.25), ST Male (62.50), EWS Male (77.00)."

        # Syllabus / Exam Pattern queries
        if any(w in q_lower for w in ["syllabus", "pattern", "marks", "negative", "કેટલા માર્ક્સ", "માર્ક્સ", "ગુણ", "નેગેટિવ", "અભ્યાસક્રમ", "કયા વિષયો", "ગુણભાર", "કેટલી મિનિટ", "કેન્દ્ર", "पाठ्यक्रम", "पैटर्न", "सिलेबस", "नेगेटिव"]):
            if language == "gu":
                return "CCE પ્રારંભિક પરીક્ષા પદ્ધતિ: 100 ગુણની 60 મિનિટની કમ્પ્યુટર આધારિત પરીક્ષા (CBT) જેમાં રીઝનિંગ (40 ગુણ), ક્વોન્ટિટેટિવ એપ્ટિટ્યુડ (30 ગુણ), અંગ્રેજી (15 ગુણ) અને ગુજરાતી ભાષા (15 ગુણ) નો સમાવેશ થાય છે. દરેક ખોટા જવાબ માટે 0.25 માર્ક્સ કપાશે."
            elif language == "hi":
                return "CCE प्रारंभिक परीक्षा पैटर्न: 100 अंकों की 60 मिनट की परीक्षा (रीजनिंग 40 अंक, गणित 30 अंक, अंग्रेजी 15 अंक, गुजराती 15 अंक)। प्रत्येक गलत उत्तर पर 0.25 अंक की नेगेटिव मार्किंग होगी।"
            else:
                return "CCE Preliminary Examination Pattern: 100 Marks (60 Minutes CBT) comprising Reasoning (40 Marks), Quantitative Aptitude (30 Marks), English (15 Marks), and Gujarati (15 Marks). Negative marking of 0.25 marks applies."
""".encode('utf-8')

# Find the start of the cut-off section
cut_off_pos = raw_bytes.find(b'# Cut-off / Result queries')
syllabus_pos = raw_bytes.find(b'# Application dates & deadlines')

assert cut_off_pos != -1 and syllabus_pos != -1, "Markers not found"

cutoff_block = """        # Cut-off / Result queries
        if any(w in q_lower for w in ["cut off", "cutoff", "merit", "કટ ઓફ", "મેરિટ", "કટઓફ", "कटऑफ", "कट ऑफ", "અટક્યું"]):
            if language == "gu":
                return "ગત વર્ષના (2024-25) પ્રિલિમ્સ કટ-ઓફ માર્ક્સ: બિન-અનામત પુરુષ 78.50, બિન-અનામત મહિલા 71.25, SEBC પુરુષ 76.00, SC પુરુષ 74.25, ST પુરુષ 62.50, EWS પુરુષ 77.00 માર્ક્સ રહ્યા હતા."
            elif language == "hi":
                return "पिछले वर्ष के कट-ऑफ: सामान्य पुरुष 78.50, सामान्य महिला 71.25, SEBC पुरुष 76.00, SC पुरुष 74.25, ST पुरुष 62.50, EWS पुरुष 77.00 अंक।"
            else:
                return "Previous Year (CCE 2024-25) Preliminary Cut-offs: General Male (78.50), General Female (71.25), SEBC Male (76.00), SC Male (74.25), ST Male (62.50), EWS Male (77.00)."

        # Syllabus / Exam Pattern queries
        if any(w in q_lower for w in ["syllabus", "pattern", "marks", "negative", "કેટલા માર્ક્સ", "માર્ક્સ", "ગુણ", "નેગેટિવ", "અભ્યાસક્રમ", "કયા વિષયો", "ગુણભાર", "કેટલી મિનિટ", "કેન્દ્ર", "पाठ्यक्रम", "पैटर्न", "सिलेबस", "नेगेटिव"]):
            if language == "gu":
                return "CCE પ્રારંભિક પરીક્ષા પદ્ધતિ: 100 ગુણની 60 મિનિટની કમ્પ્યુટર આધારિત પરીક્ષા (CBT) જેમાં રીઝનિંગ (40 ગુણ), ક્વોન્ટિટેટિવ એપ્ટિટ્યુડ (30 ગુણ), અંગ્રેજી (15 ગુણ) અને ગુજરાતી ભાષા (15 ગુણ) નો સમાવેશ થાય છે. દરેક ખોટા જવાબ માટે 0.25 માર્ક્સ કપાશે."
            elif language == "hi":
                return "CCE प्रारंभिक परीक्षा पैटर्न: 100 अंकों की 60 मिनट की परीक्षा (रीजनिंग 40 अंक, गणित 30 अंक, अंग्रेजी 15 अंक, गुजराती 15 अंक)। प्रत्येक गलत उत्तर पर 0.25 अंक की नेगेटिव मार्किंग होगी।"
            else:
                return "CCE Preliminary Examination Pattern: 100 Marks (60 Minutes CBT) comprising Reasoning (40 Marks), Quantitative Aptitude (30 Marks), English (15 Marks), and Gujarati (15 Marks). Negative marking of 0.25 marks applies."

        """.encode('utf-8')

new_raw_bytes = raw_bytes[:cut_off_pos] + cutoff_block + raw_bytes[syllabus_pos:]

with open('app/services/llm/grounded_llm.py', 'wb') as f:
    f.write(new_raw_bytes)

print("grounded_llm.py successfully repaired!")

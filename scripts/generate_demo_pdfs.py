"""Script to generate realistic, clearly marked synthetic demo recruitment PDFs for GSSSB."""

import os
from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

WATERMARK_TEXT = "DEMO DATA ONLY — NOT OFFICIAL GSSSB DATA — FOR INNOVATION CHALLENGE PROTOTYPE"


def create_pdf(filename: str, title: str, content_blocks: list, category_dir: str):
    """Generate a clean PDF document with header and watermark."""
    output_path = DATA_DIR / category_dir / filename
    output_path.parent.mkdir(parents=True, exist_ok=True)

    doc = SimpleDocTemplate(str(output_path), pagesize=letter, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=18,
        leading=22,
        textColor=colors.HexColor('#003366'),
        alignment=1,  # Center
    )
    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Heading2'],
        fontSize=12,
        leading=16,
        textColor=colors.HexColor('#C0392B'),
        alignment=1,
    )
    heading_style = ParagraphStyle(
        'SectionHeading',
        parent=styles['Heading2'],
        fontSize=14,
        leading=18,
        textColor=colors.HexColor('#003366'),
        spaceBefore=12,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['Normal'],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#1A1A1A'),
    )

    story = []

    # Header
    story.append(Paragraph("GUJARAT SUBORDINATE SERVICE SELECTION BOARD (GSSSB)", title_style))
    story.append(Paragraph("ગુજરાત ગૌણ સેવા પસંદગી મંડળ, ગાંધીનગર", subtitle_style))
    story.append(Spacer(1, 4))
    story.append(Paragraph(f"<b>[ {WATERMARK_TEXT} ]</b>", ParagraphStyle('Notice', parent=body_style, textColor=colors.red, alignment=1, fontSize=8)))
    story.append(Spacer(1, 12))

    story.append(Paragraph(title, ParagraphStyle('AdvtTitle', parent=styles['Heading2'], fontSize=13, alignment=1, textColor=colors.HexColor('#2C3E50'))))
    story.append(Spacer(1, 10))

    for block_type, text in content_blocks:
        if block_type == 'heading':
            story.append(Paragraph(text, heading_style))
        elif block_type == 'body':
            story.append(Paragraph(text, body_style))
            story.append(Spacer(1, 4))
        elif block_type == 'table':
            t = Table(text, colWidths=[180, 320])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#EAEDED')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#1A1A1A')),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#BDC3C7')),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('TOPPADDING', (0, 0), (-1, -1), 4),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ]))
            story.append(t)
            story.append(Spacer(1, 8))

    doc.build(story)
    print(f"[OK] Generated demo PDF: {output_path}")


def generate_all_demo_pdfs():
    """Create all 6 demo documents."""
    # 1. Advt 212/2025-26
    create_pdf(
        filename="advt_212_junior_clerk_2026.pdf",
        title="RECRUITMENT NOTIFICATION NO. 212/2025-26 (Junior Clerk & Assistant)",
        category_dir="advertisements",
        content_blocks=[
            ('heading', '1. Overview and Advertisement Details'),
            ('body', 'Gujarat Subordinate Service Selection Board (GSSSB) invites online applications for recruitment to 2,600 Class-III posts including Junior Clerk, Senior Clerk, and Office Assistant across Gujarat state departments under Advertisement No. 212/2025-26.'),
            ('table', [
                ['Advertisement Number', '212/2025-26'],
                ['Total Vacancies', '2,600 Posts'],
                ['Designations', 'Junior Clerk, Senior Clerk, Office Assistant'],
                ['Application Start Date', '01-02-2026'],
                ['Application Last Date', '28-02-2026 (11:59 PM)'],
                ['Official Portal', 'https://ojas.gujarat.gov.in'],
                ['Tentative Exam Date', '15-05-2026 (Preliminary CBT)']
            ]),
            ('heading', '2. Educational Qualification'),
            ('body', 'Candidates must possess a Bachelor’s Degree in any discipline (Arts, Science, Commerce, Agriculture, Engineering, Law, etc.) from any recognized University established by law in India, or an equivalent qualification recognized by the Government of Gujarat. Basic computer knowledge certificate (CCC/equivalent) is mandatory.'),
            ('heading', '3. Age Limit and Eligibility Criteria'),
            ('body', 'A candidate must have attained the age of 20 years and must not be more than 35 years of age on 28-02-2026. Age relaxations apply as per Gujarat State Government rules for reserved categories.'),
            ('heading', '4. Examination Fee Details'),
            ('body', 'General (Unreserved) category candidates are required to pay an examination fee of Rs. 100/- plus bank service charges. Candidates belonging to SC, ST, SEBC, EWS, Women, and Ex-Servicemen categories are exempt from paying the application fee.')
        ]
    )

    # 2. Advt 213/2025-26
    create_pdf(
        filename="advt_213_sub_accountant_2026.pdf",
        title="RECRUITMENT NOTIFICATION NO. 213/2025-26 (Sub-Accountant / Sub-Auditor)",
        category_dir="advertisements",
        content_blocks=[
            ('heading', '1. Advertisement Summary'),
            ('body', 'GSSSB Advertisement No. 213/2025-26 is published for the recruitment of 450 vacancies of Sub-Accountant / Sub-Auditor (Class-III) in the Directorate of Accounts and Treasuries, Gujarat.'),
            ('table', [
                ['Advertisement Number', '213/2025-26'],
                ['Total Vacancies', '450 Posts'],
                ['Pay Scale', 'Rs. 26,000/- Fixed Pay for first 5 years (Level-5 Matrix)'],
                ['Online Application Window', '10-02-2026 to 10-03-2026'],
                ['Exam Centers', 'Ahmedabad, Gandhinagar, Surat, Vadodara, Rajkot']
            ]),
            ('heading', '2. Eligibility and Qualifications'),
            ('body', 'A candidate must hold a Bachelor of Commerce (B.Com), BBA, BCA, or Bachelor of Science in Mathematics/Statistics, or Master of Commerce (M.Com) with at least 50% marks from a recognized University.'),
            ('heading', '3. Age Criteria'),
            ('body', 'Age limit: Minimum 21 years and Maximum 35 years as on the last date of application.')
        ]
    )

    # 3. Syllabus
    create_pdf(
        filename="syllabus_cce_combined_exam.pdf",
        title="SCHEME AND SYLLABUS OF COMBINED COMPETITIVE EXAMINATION (CCE)",
        category_dir="syllabus",
        content_blocks=[
            ('heading', '1. Preliminary Examination Pattern (Stage-I CBT)'),
            ('body', 'The Preliminary Exam consists of 100 multiple-choice questions for 100 marks with a duration of 60 minutes. Negative marking of 0.25 marks applies for every incorrect answer.'),
            ('table', [
                ['Reasoning and Data Interpretation', '40 Questions (40 Marks)'],
                ['Quantitative Aptitude & Mathematics', '30 Questions (30 Marks)'],
                ['English Language Proficiency', '15 Questions (15 Marks)'],
                ['Gujarati Language Proficiency', '15 Questions (15 Marks)'],
                ['Total', '100 Questions (100 Marks) - 60 Minutes']
            ]),
            ('heading', '2. Main Examination Structure (Stage-II)'),
            ('body', 'Group A Posts (Junior Clerk, Office Assistant): Descriptive examination comprising Gujarati Language (100 Marks), English Language (100 Marks), and General Studies (150 Marks). Total 350 Marks.\nGroup B Posts: MCQ test comprising General Studies, Current Affairs, Constitution, and Applied Computer Knowledge (200 Marks).')
        ]
    )

    # 4. Rules & Age Relaxation
    create_pdf(
        filename="recruitment_rules_age_relaxation.pdf",
        title="GENERAL RECRUITMENT RULES & UPPER AGE RELAXATION NORMS",
        category_dir="rules",
        content_blocks=[
            ('heading', '1. Upper Age Limit Relaxations'),
            ('body', 'As per General Administration Department (GAD) notifications of the Government of Gujarat, the upper age relaxation rules for GSSSB recruitment are as follows:'),
            ('table', [
                ['SC / ST / SEBC / EWS (Male Candidates)', '+5 Years Relaxation (Max Age: 40 Years)'],
                ['General (Unreserved) Women Candidates', '+5 Years Relaxation (Max Age: 40 Years)'],
                ['Reserved Category Women (SC/ST/SEBC/EWS)', '+10 Years Relaxation (Max Age: 45 Years)'],
                ['Persons with Benchmark Disabilities (PwD)', '+10 Years Relaxation (Max Age: 45 Years)'],
                ['Ex-Servicemen', 'Defense Service Period + 3 Years']
            ]),
            ('heading', '2. Category Certificate & Non-Creamy Layer Validity'),
            ('body', 'SEBC candidates must possess a valid Non-Creamy Layer Certificate (NCLC) issued in Gujarati (Parishisht-K) or English (Annexure-A) for the relevant financial year. EWS candidates must submit a valid Economically Weaker Section certificate.')
        ]
    )

    # 5. FAQ
    create_pdf(
        filename="recruitment_faq_multilingual.pdf",
        title="FREQUENTLY ASKED QUESTIONS (FAQ) ON GSSSB RECRUITMENT",
        category_dir="faq",
        content_blocks=[
            ('heading', '1. Admit Card and Call Letter Download'),
            ('body', 'Question: How and when can I download my examination Call Letter?\nAnswer: Call letters are released on the OJAS portal (https://ojas.gujarat.gov.in) approximately 7 to 10 days prior to the scheduled examination date. Applicants need their 8-digit Confirmation Number and Date of Birth to download and print the call letter.'),
            ('heading', '2. Required Documents during Online Application'),
            ('body', 'Question: What documents do I need to upload while filling the online form?\nAnswer: 1. Recent passport-sized color photograph (size less than 15 KB in JPG format).\n2. Signature on white paper with dark blue/black ink (size less than 15 KB in JPG format).\nNo educational certificates need to be uploaded initially; they will be verified during Document Verification.'),
            ('heading', '3. Other States Candidates Eligibility'),
            ('body', 'Question: Are candidates from states outside Gujarat eligible to apply?\nAnswer: Yes, citizens of India residing outside Gujarat may apply, but their applications will be treated under the General (Unreserved) category without reservation benefits.')
        ]
    )

    # 6. Results & Cut-off
    create_pdf(
        filename="cutoff_previous_year_analysis.pdf",
        title="PREVIOUS YEAR QUALIFYING CUT-OFF MARKS (CCE 2024-25)",
        category_dir="results",
        content_blocks=[
            ('heading', '1. Historical Preliminary Examination Cut-Off Marks'),
            ('body', 'For candidate reference, the category-wise preliminary examination qualifying cut-off marks for the preceding CCE cycle (out of 100 marks) were:'),
            ('table', [
                ['General (Unreserved) Male', '78.50 Marks'],
                ['General (Unreserved) Female', '71.25 Marks'],
                ['SEBC (OBC) Male', '76.00 Marks'],
                ['SEBC (OBC) Female', '69.50 Marks'],
                ['SC Male', '74.25 Marks'],
                ['SC Female', '67.00 Marks'],
                ['ST Male', '62.50 Marks'],
                ['ST Female', '58.00 Marks'],
                ['EWS Male', '77.00 Marks'],
                ['EWS Female', '70.00 Marks']
            ]),
            ('heading', '2. Note on Qualifying Standards'),
            ('body', 'Cut-off marks fluctuate based on question paper difficulty, total vacancies, and candidate performance.')
        ]
    )


if __name__ == "__main__":
    generate_all_demo_pdfs()

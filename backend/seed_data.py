"""
seed_data.py
────────────
Populates the database with sample mentors and a demo HR policy PDF
when the application starts with an empty database.
"""

import logging
import os

from sqlalchemy.orm import Session

from backend.config import settings
from backend.database.models import Mentor
from rag.document_processor import process_and_index_pdf

logger = logging.getLogger(__name__)

SAMPLE_MENTORS = [
    {
        "mentor_name": "Sarah Chen",
        "email": "sarah.chen@company.com",
        "department": "Engineering",
        "skills": "Python, Machine Learning, TensorFlow, MLOps, Azure ML, Deep Learning",
        "experience": 10,
        "availability": "Available",
    },
    {
        "mentor_name": "James Rodriguez",
        "email": "james.rodriguez@company.com",
        "department": "Engineering",
        "skills": "JavaScript, React, Node.js, System Design, Docker, Kubernetes",
        "experience": 8,
        "availability": "Available",
    },
    {
        "mentor_name": "Priya Sharma",
        "email": "priya.sharma@company.com",
        "department": "Data Science",
        "skills": "Python, SQL, Statistics, Machine Learning, NLP, Data Visualization",
        "experience": 7,
        "availability": "Available",
    },
    {
        "mentor_name": "Michael O'Brien",
        "email": "michael.obrien@company.com",
        "department": "DevOps",
        "skills": "Docker, Kubernetes, Terraform, Azure DevOps, CI/CD, Linux",
        "experience": 12,
        "availability": "Busy",
    },
    {
        "mentor_name": "Emily Watson",
        "email": "emily.watson@company.com",
        "department": "Engineering",
        "skills": "LangChain, Azure OpenAI, RAG, FastAPI, Python, Prompt Engineering",
        "experience": 6,
        "availability": "Available",
    },
]

DEMO_POLICY_TEXT = """
COMPANY HR POLICY HANDBOOK — DEMO DOCUMENT

LEAVE POLICY
Employees are entitled to 15 days of annual leave per calendar year.
Sick leave: 10 days per year with medical certificate required after 3 consecutive days.
Personal leave: 3 days per year for personal emergencies.

WORKING HOURS
Standard working hours are 9:00 AM to 6:00 PM, Monday through Friday.
Flexible working is available with manager approval (core hours: 10 AM – 4 PM).
Remote work: up to 3 days per week with department head approval.

BENEFITS
Health insurance coverage for employee and dependents from day one.
401(k) retirement plan with 4% company match after 90 days.
Annual learning budget of $2,000 per employee for courses and certifications.

REIMBURSEMENT PROCESS
Submit expense claims via the HR portal within 30 days of purchase.
Attach receipts and manager approval for amounts over $100.
Reimbursements are processed within 14 business days.

SECURITY POLICIES
All employees must complete security awareness training within the first week.
Use company-approved devices and enable MFA on all accounts.
Do not share credentials or access company data on personal devices.

CODE OF CONDUCT
Treat all colleagues with respect and professionalism.
Report harassment or discrimination to HR immediately.
Conflicts of interest must be disclosed to your manager and HR.
"""


def _create_demo_pdf() -> str:
    """Create a demo HR policy PDF if it does not exist."""
    pdf_path = os.path.join(settings.UPLOAD_DIR, "HR_Policy_Handbook_Demo.pdf")
    if os.path.exists(pdf_path):
        return pdf_path

    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas

        c = canvas.Canvas(pdf_path, pagesize=letter)
        width, height = letter
        y = height - 50
        c.setFont("Helvetica-Bold", 14)
        c.drawString(50, y, "Company HR Policy Handbook (Demo)")
        y -= 30
        c.setFont("Helvetica", 10)
        for line in DEMO_POLICY_TEXT.strip().split("\n"):
            line = line.strip()
            if not line:
                y -= 10
                continue
            if y < 50:
                c.showPage()
                c.setFont("Helvetica", 10)
                y = height - 50
            c.drawString(50, y, line[:90])
            y -= 14
        c.save()
        logger.info("Created demo HR policy PDF.")
        return pdf_path
    except Exception as e:
        logger.warning(f"Could not create demo PDF: {e}")
        return ""


def seed_if_empty(db: Session) -> None:
    """Seed mentors and demo documents when database is empty."""
    mentor_count = db.query(Mentor).count()
    if mentor_count == 0:
        for m in SAMPLE_MENTORS:
            db.add(Mentor(**m))
        db.commit()
        logger.info(f"Seeded {len(SAMPLE_MENTORS)} sample mentors.")

    pdf_path = _create_demo_pdf()
    if pdf_path and os.path.exists(pdf_path):
        from backend.database.models import Document
        existing = db.query(Document).filter(
            Document.file_name == "HR_Policy_Handbook_Demo.pdf"
        ).first()
        if not existing:
            result = process_and_index_pdf(pdf_path, "HR_Policy_Handbook_Demo.pdf")
            doc = Document(
                file_name="HR_Policy_Handbook_Demo.pdf",
                file_path=pdf_path,
                uploaded_by="system",
            )
            db.add(doc)
            db.commit()
            logger.info(
                f"Indexed demo HR policy ({result.get('chunks', 0)} chunks)."
            )

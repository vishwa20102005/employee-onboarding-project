"""
email_service.py
─────────────────
SMTP-based email notification service.
Sends: welcome emails, weekly progress reminders, mentor assignment emails.
Falls back to console logging if SMTP is not configured.
"""

import smtplib
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from backend.config import settings

logger = logging.getLogger(__name__)


def _send_email(to_email: str, subject: str, html_body: str) -> bool:
    """Core send function. Returns True on success, False on failure."""
    if not settings.SMTP_PASSWORD:
        logger.info(f"[MOCK EMAIL] To: {to_email} | Subject: {subject}")
        return True  # graceful no-op

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = settings.SMTP_FROM_EMAIL
        msg["To"] = to_email
        msg.attach(MIMEText(html_body, "html"))

        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.sendmail(settings.SMTP_FROM_EMAIL, to_email, msg.as_string())

        logger.info(f"Email sent to {to_email}: {subject}")
        return True
    except Exception as e:
        logger.error(f"Failed to send email to {to_email}: {e}")
        return False


def send_welcome_email(to_email: str, employee_name: str, department: str) -> bool:
    subject = f"🎉 Welcome to the Team, {employee_name}!"
    body = f"""
    <html><body style="font-family: Arial, sans-serif; color: #333;">
    <div style="background: #1E3A5F; padding: 20px; border-radius: 8px; text-align: center;">
      <h1 style="color: white;">Welcome Aboard! 🚀</h1>
    </div>
    <div style="padding: 24px;">
      <p>Hi <strong>{employee_name}</strong>,</p>
      <p>We're thrilled to have you join the <strong>{department}</strong> team!</p>
      <p>Your AI Onboarding Copilot is ready to help you:</p>
      <ul>
        <li>📄 Browse HR Policies and Company Handbook</li>
        <li>🗺️ Get your personalized 30-60-90 day plan</li>
        <li>📚 Discover learning resources tailored to your role</li>
        <li>🤝 Find the perfect mentor</li>
      </ul>
      <p style="margin-top: 20px;">Log in to get started and explore everything we've prepared for you.</p>
      <p>Best wishes,<br><strong>HR & Onboarding Team</strong></p>
    </div>
    </body></html>
    """
    return _send_email(to_email, subject, body)


def send_mentor_assignment_email(
    mentee_email: str,
    mentee_name: str,
    mentor_name: str,
    mentor_email: str,
    department: str,
) -> bool:
    subject = f"🤝 Your Mentor Has Been Assigned — {mentor_name}"
    body = f"""
    <html><body style="font-family: Arial, sans-serif; color: #333;">
    <div style="background: #2E86AB; padding: 20px; border-radius: 8px; text-align: center;">
      <h1 style="color: white;">Mentor Assigned! 🤝</h1>
    </div>
    <div style="padding: 24px;">
      <p>Hi <strong>{mentee_name}</strong>,</p>
      <p>Great news! We've matched you with a mentor who will guide you through your onboarding journey:</p>
      <div style="background: #f0f4f8; padding: 16px; border-radius: 8px; margin: 16px 0;">
        <p><strong>Mentor:</strong> {mentor_name}</p>
        <p><strong>Department:</strong> {department}</p>
        <p><strong>Email:</strong> <a href="mailto:{mentor_email}">{mentor_email}</a></p>
      </div>
      <p>We recommend reaching out within your first week to schedule an introductory meeting.</p>
      <p>Best wishes,<br><strong>HR Team</strong></p>
    </div>
    </body></html>
    """
    return _send_email(mentee_email, subject, body)


def send_weekly_progress_email(
    to_email: str,
    employee_name: str,
    day_number: int,
    completed_tasks: int,
    pending_tasks: int,
) -> bool:
    subject = f"📊 Your Weekly Onboarding Progress — Day {day_number}"
    body = f"""
    <html><body style="font-family: Arial, sans-serif; color: #333;">
    <div style="background: #1E3A5F; padding: 20px; border-radius: 8px; text-align: center;">
      <h1 style="color: white;">Weekly Progress Report 📊</h1>
    </div>
    <div style="padding: 24px;">
      <p>Hi <strong>{employee_name}</strong>,</p>
      <p>Here's your onboarding progress update for <strong>Day {day_number}</strong>:</p>
      <table style="width: 100%; border-collapse: collapse; margin: 16px 0;">
        <tr style="background: #2E86AB; color: white;">
          <th style="padding: 10px; text-align: left;">Metric</th>
          <th style="padding: 10px; text-align: center;">Count</th>
        </tr>
        <tr style="background: #f0f4f8;">
          <td style="padding: 10px;">✅ Completed Tasks</td>
          <td style="padding: 10px; text-align: center;">{completed_tasks}</td>
        </tr>
        <tr>
          <td style="padding: 10px;">⏳ Pending Tasks</td>
          <td style="padding: 10px; text-align: center;">{pending_tasks}</td>
        </tr>
      </table>
      <p>Keep up the great work! Log in to your onboarding dashboard to track your full progress.</p>
      <p>Best wishes,<br><strong>AI Onboarding Copilot</strong></p>
    </div>
    </body></html>
    """
    return _send_email(to_email, subject, body)

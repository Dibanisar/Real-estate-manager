"""Email router for sending complaints and maintenance requests."""

import logging
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Union

import aiosmtplib

from src.models.submission import Complaint, MaintenanceRequest, EmailResult
from src.email_service.emailjs_client import EmailJSClient

try:
    from src.observability import observe
except ImportError:
    def observe(name=None, **kwargs):
        def decorator(func):
            return func
        return decorator

logger = logging.getLogger(__name__)


class EmailRouter:
    """Routes complaints and maintenance requests via email (EmailJS or SMTP)."""
    
    def __init__(
        self,
        use_emailjs: bool = True,
        smtp_host: str = None,
        smtp_port: int = None,
        smtp_username: str = None,
        smtp_password: str = None,
        management_email: str = None,
        maintenance_email: str = None
    ):
        """
        Initialize email router with EmailJS and SMTP configuration.
        
        Args:
            use_emailjs: Whether to use EmailJS (default: True)
            smtp_host: SMTP host (fallback)
            smtp_port: SMTP port (fallback)
            smtp_username: SMTP username (fallback)
            smtp_password: SMTP password (fallback)
            management_email: Management email address
            maintenance_email: Maintenance email address
        """
        self.use_emailjs = use_emailjs
        
        # Initialize EmailJS client
        self.emailjs_client = EmailJSClient()
        
        # Only use EmailJS if it's configured
        self.use_emailjs = use_emailjs and self.emailjs_client.is_configured()
        
        # SMTP configuration (fallback)
        self.smtp_host = smtp_host or os.getenv("SMTP_HOST", "smtp.gmail.com")
        self.smtp_port = smtp_port or int(os.getenv("SMTP_PORT", "587"))
        self.smtp_username = smtp_username or os.getenv("SMTP_USERNAME", "")
        self.smtp_password = smtp_password or os.getenv("SMTP_PASSWORD", "")
        self.management_email = management_email or os.getenv("MANAGEMENT_EMAIL", "management@example.com")
        self.maintenance_email = maintenance_email or os.getenv("MAINTENANCE_EMAIL", "maintenance@example.com")
        
        # Check if SMTP credentials are placeholders
        if self.smtp_password and ("your_" in self.smtp_password.lower() or "password_here" in self.smtp_password.lower()):
            self.smtp_username = ""
            self.smtp_password = ""
        
        # Log configuration
        if self.use_emailjs and self.emailjs_client.is_configured():
            logger.info("Email router initialized with EmailJS")
        elif self.smtp_username and self.smtp_password:
            logger.info("Email router initialized with SMTP fallback")
        else:
            logger.warning("Email router not configured - emails will be simulated")
    
    @observe(as_type="span", name="email_send_complaint")
    async def send_complaint(self, complaint: Complaint) -> EmailResult:
        """
        Send complaint via email (EmailJS or SMTP fallback).
        
        Args:
            complaint: Complaint object with details
            
        Returns:
            EmailResult with success status and message
        """
        # Try EmailJS first
        if self.use_emailjs and self.emailjs_client.is_configured():
            logger.info("Sending complaint via EmailJS")
            result = await self.emailjs_client.send_complaint(complaint)
            if result.success:
                return result
            else:
                logger.warning("EmailJS failed, falling back to SMTP")
        
        # Check if SMTP is configured
        if not self.smtp_username or not self.smtp_password:
            logger.info("EmailJS and SMTP not configured - simulating email send")
            return EmailResult(
                success=True,
                message="Email simulated (no email service configured)"
            )
        
        # Fallback to SMTP
        try:
            subject = f"[COMPLAINT] {complaint.category.upper()}"
            body = self._format_complaint_email(complaint)
            
            result = await self._send_email(
                to_email=self.management_email,
                subject=subject,
                body=body
            )
            
            if result:
                logger.info(f"Complaint sent successfully via SMTP for tenant {complaint.tenant_id}")
                return EmailResult(
                    success=True,
                    message=f"Complaint sent to {self.management_email}"
                )
            else:
                logger.error(f"Failed to send complaint for tenant {complaint.tenant_id}")
                return EmailResult(
                    success=False,
                    message="Failed to send complaint",
                    error="SMTP send failed"
                )
                
        except Exception as e:
            logger.error(f"Error sending complaint: {e}")
            return EmailResult(
                success=False,
                message="Failed to send complaint",
                error=str(e)
            )
    
    @observe(as_type="span", name="email_send_maintenance_request")
    async def send_maintenance_request(self, request: MaintenanceRequest) -> EmailResult:
        """
        Send maintenance request via email (EmailJS or SMTP fallback).
        
        Args:
            request: MaintenanceRequest object with details
            
        Returns:
            EmailResult with success status and message
        """
        # Try EmailJS first
        if self.use_emailjs and self.emailjs_client.is_configured():
            logger.info("Sending maintenance request via EmailJS")
            result = await self.emailjs_client.send_maintenance_request(request)
            if result.success:
                return result
            else:
                logger.warning("EmailJS failed, falling back to SMTP")
        
        # Check if SMTP is configured
        if not self.smtp_username or not self.smtp_password:
            logger.info("EmailJS and SMTP not configured - simulating email send")
            return EmailResult(
                success=True,
                message="Email simulated (no email service configured)"
            )
        
        # Fallback to SMTP
        try:
            subject = f"[MAINTENANCE] {request.issue_type.upper()}"
            body = self._format_maintenance_email(request)
            
            result = await self._send_email(
                to_email=self.maintenance_email,
                subject=subject,
                body=body
            )
            
            if result:
                logger.info(f"Maintenance request sent successfully via SMTP for tenant {request.tenant_id}")
                return EmailResult(
                    success=True,
                    message=f"Maintenance request sent to {self.maintenance_email}"
                )
            else:
                logger.error(f"Failed to send maintenance request for tenant {request.tenant_id}")
                return EmailResult(
                    success=False,
                    message="Failed to send maintenance request",
                    error="SMTP send failed"
                )
                
        except Exception as e:
            logger.error(f"Error sending maintenance request: {e}")
            return EmailResult(
                success=False,
                message="Failed to send maintenance request",
                error=str(e)
            )
    
    def _format_complaint_email(self, complaint: Complaint) -> str:
        """Format complaint details into email body."""
        return f"""
COMPLAINT SUBMISSION
{'=' * 50}

Tenant ID: {complaint.tenant_id}
Category: {complaint.category.upper()}
Urgency: {complaint.urgency.upper()}
Timestamp: {complaint.timestamp.strftime('%Y-%m-%d %H:%M:%S')}

DESCRIPTION:
{complaint.description}

{'=' * 50}
This is an automated message from the Real Estate Management Chatbot.
"""
    
    def _format_maintenance_email(self, request: MaintenanceRequest) -> str:
        """Format maintenance request details into email body."""
        return f"""
MAINTENANCE REQUEST
{'=' * 50}

Tenant ID: {request.tenant_id}
Issue Type: {request.issue_type.upper()}
Location: {request.location}
Urgency: {request.urgency.upper()}
Timestamp: {request.timestamp.strftime('%Y-%m-%d %H:%M:%S')}

DESCRIPTION:
{request.description}

{'=' * 50}
This is an automated message from the Real Estate Management Chatbot.
"""
    
    @observe(as_type="span", name="email_smtp_send")
    async def _send_email(self, to_email: str, subject: str, body: str) -> bool:
        """
        Send email via SMTP.
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            body: Email body content
            
        Returns:
            True if sent successfully, False otherwise
        """
        try:
            # Create message
            message = MIMEMultipart()
            message["From"] = self.smtp_username
            message["To"] = to_email
            message["Subject"] = subject
            message.attach(MIMEText(body, "plain"))
            
            # Send via SMTP
            await aiosmtplib.send(
                message,
                hostname=self.smtp_host,
                port=self.smtp_port,
                username=self.smtp_username,
                password=self.smtp_password,
                start_tls=True
            )
            
            return True
            
        except Exception as e:
            logger.error(f"SMTP error: {e}")
            return False

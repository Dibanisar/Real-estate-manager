"""EmailJS client for sending emails via EmailJS REST API."""

import logging
import os
from typing import Dict, Any
import httpx

from src.models.submission import Complaint, MaintenanceRequest, EmailResult

try:
    from src.observability import observe
except ImportError:
    def observe(name=None, **kwargs):
        def decorator(func):
            return func
        return decorator

logger = logging.getLogger(__name__)


class EmailJSClient:
    """Client for sending emails via EmailJS REST API."""
    
    EMAILJS_API_URL = "https://api.emailjs.com/api/v1.0/email/send"
    EMAILJS_FORM_URL = "https://api.emailjs.com/api/v1.0/email/send-form"
    
    def __init__(
        self,
        service_id: str = None,
        template_id_complaint: str = None,
        template_id_maintenance: str = None,
        public_key: str = None,
        private_key: str = None,
        to_email: str = None
    ):
        """
        Initialize EmailJS client.
        
        Args:
            service_id: EmailJS service ID
            template_id_complaint: Template ID for complaints (optional)
            template_id_maintenance: Template ID for maintenance requests (optional)
            public_key: EmailJS public key
            private_key: EmailJS private key (optional, for rate limiting)
            to_email: Default recipient email address
        """
        self.service_id = service_id or os.getenv("EMAILJS_SERVICE_ID", "")
        self.template_id_complaint = template_id_complaint or os.getenv("EMAILJS_TEMPLATE_COMPLAINT", "")
        self.template_id_maintenance = template_id_maintenance or os.getenv("EMAILJS_TEMPLATE_MAINTENANCE", "")
        self.public_key = public_key or os.getenv("EMAILJS_PUBLIC_KEY", "")
        self.private_key = private_key or os.getenv("EMAILJS_PRIVATE_KEY", "")
        self.to_email = to_email or os.getenv("EMAILJS_TO_EMAIL", os.getenv("MANAGEMENT_EMAIL", ""))
        
        # Determine mode: template or dynamic
        self.use_templates = bool(self.template_id_complaint and self.template_id_maintenance)
        
        # Validate configuration
        if not self.service_id or not self.public_key:
            logger.warning("EmailJS not configured - emails will not be sent")
        elif not self.use_templates and not self.to_email:
            logger.warning("EmailJS: No templates or recipient email configured")
        else:
            mode = "template-based" if self.use_templates else "dynamic"
            logger.info(f"EmailJS configured in {mode} mode")
    
    def is_configured(self) -> bool:
        """Check if EmailJS is properly configured."""
        has_basics = bool(self.service_id and self.public_key and self.to_email)
        has_template = bool(self.template_id_complaint or self.template_id_maintenance)
        
        return has_basics and has_template
    
    @observe(as_type="span", name="emailjs_send_complaint")
    async def send_complaint(self, complaint: Complaint) -> EmailResult:
        """
        Send complaint via EmailJS (uses universal template with dynamic content).
        
        Args:
            complaint: Complaint object with details
            
        Returns:
            EmailResult with success status and message
        """
        if not self.is_configured():
            logger.warning("EmailJS not configured - simulating email send")
            return EmailResult(
                success=True,
                message="Email simulated (EmailJS not configured)"
            )
        
        try:
            # Format email content
            subject = f"[COMPLAINT] {complaint.category.upper()}"
            message = self._format_complaint_email(complaint)
            
            # Use template (universal template that just passes through content)
            template_params = {
                "to_email": self.to_email,
                "subject": subject,
                "message": message
            }
            
            # Use complaint template if available, otherwise use maintenance template
            template_id = self.template_id_complaint or self.template_id_maintenance
            
            result = await self._send_email_template(
                template_id=template_id,
                template_params=template_params
            )
            
            if result:
                logger.info(f"Complaint sent successfully via EmailJS for tenant {complaint.tenant_id}")
                return EmailResult(
                    success=True,
                    message=f"Complaint sent successfully to {self.to_email}"
                )
            else:
                logger.error(f"Failed to send complaint via EmailJS for tenant {complaint.tenant_id}")
                return EmailResult(
                    success=False,
                    message="Failed to send complaint via EmailJS",
                    error="EmailJS API request failed"
                )
                
        except Exception as e:
            logger.error(f"Error sending complaint via EmailJS: {e}")
            return EmailResult(
                success=False,
                message="Failed to send complaint via EmailJS",
                error=str(e)
            )
    
    @observe(as_type="span", name="emailjs_send_maintenance")
    async def send_maintenance_request(self, request: MaintenanceRequest) -> EmailResult:
        """
        Send maintenance request via EmailJS (uses universal template with dynamic content).
        
        Args:
            request: MaintenanceRequest object with details
            
        Returns:
            EmailResult with success status and message
        """
        if not self.is_configured():
            logger.warning("EmailJS not configured - simulating email send")
            return EmailResult(
                success=True,
                message="Email simulated (EmailJS not configured)"
            )
        
        try:
            # Format email content
            subject = f"[MAINTENANCE] {request.issue_type.upper()}"
            message = self._format_maintenance_email(request)
            
            # Use template (universal template that just passes through content)
            template_params = {
                "to_email": self.to_email,
                "subject": subject,
                "message": message
            }
            
            # Use maintenance template if available, otherwise use complaint template
            template_id = self.template_id_maintenance or self.template_id_complaint
            
            result = await self._send_email_template(
                template_id=template_id,
                template_params=template_params
            )
            
            if result:
                logger.info(f"Maintenance request sent successfully via EmailJS for tenant {request.tenant_id}")
                return EmailResult(
                    success=True,
                    message=f"Maintenance request sent successfully to {self.to_email}"
                )
            else:
                logger.error(f"Failed to send maintenance request via EmailJS for tenant {request.tenant_id}")
                return EmailResult(
                    success=False,
                    message="Failed to send maintenance request via EmailJS",
                    error="EmailJS API request failed"
                )
                
        except Exception as e:
            logger.error(f"Error sending maintenance request via EmailJS: {e}")
            return EmailResult(
                success=False,
                message="Failed to send maintenance request via EmailJS",
                error=str(e)
            )
    
    def _format_complaint_email(self, complaint: Complaint) -> str:
        """Format complaint details into email body."""
        return f"""COMPLAINT SUBMISSION
{'=' * 50}

Tenant ID: {complaint.tenant_id}
Category: {complaint.category.upper()}
Urgency: {complaint.urgency.upper()}
Timestamp: {complaint.timestamp.strftime('%Y-%m-%d %H:%M:%S')}

DESCRIPTION:
{complaint.description}

{'=' * 50}
This is an automated message from MARK - Real Estate Management Assistant.
"""
    
    def _format_maintenance_email(self, request: MaintenanceRequest) -> str:
        """Format maintenance request details into email body."""
        return f"""MAINTENANCE REQUEST
{'=' * 50}

Tenant ID: {request.tenant_id}
Issue Type: {request.issue_type.upper()}
Location: {request.location}
Urgency: {request.urgency.upper()}
Timestamp: {request.timestamp.strftime('%Y-%m-%d %H:%M:%S')}

DESCRIPTION:
{request.description}

{'=' * 50}
This is an automated message from MARK - Real Estate Management Assistant.
"""
    
    @observe(as_type="span", name="emailjs_api_call_template")
    async def _send_email_template(self, template_id: str, template_params: Dict[str, Any]) -> bool:
        """
        Send email via EmailJS REST API using templates.
        
        Args:
            template_id: EmailJS template ID
            template_params: Template parameters
            
        Returns:
            True if sent successfully, False otherwise
        """
        try:
            # Prepare request payload
            payload = {
                "service_id": self.service_id,
                "template_id": template_id,
                "user_id": self.public_key,
                "template_params": template_params
            }
            
            # Add private key if available (for rate limiting bypass)
            if self.private_key:
                payload["accessToken"] = self.private_key
            
            # Send POST request to EmailJS API
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.EMAILJS_API_URL,
                    json=payload,
                    headers={"Content-Type": "application/json"},
                    timeout=10.0
                )
                
                if response.status_code == 200:
                    logger.info("Email sent successfully via EmailJS (template)")
                    return True
                else:
                    logger.error(f"EmailJS API error: {response.status_code} - {response.text}")
                    return False
                    
        except httpx.TimeoutException:
            logger.error("EmailJS API request timed out")
            return False
        except Exception as e:
            logger.error(f"EmailJS API error: {e}")
            return False
    
    @observe(as_type="span", name="emailjs_api_call_dynamic")
    async def _send_email_dynamic(self, to_email: str, subject: str, message: str) -> bool:
        """
        Send email via EmailJS REST API without templates (dynamic content).
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            message: Email body content
            
        Returns:
            True if sent successfully, False otherwise
        """
        try:
            # Prepare request payload for dynamic sending
            payload = {
                "service_id": self.service_id,
                "template_id": "template_default",  # EmailJS requires this but won't use it
                "user_id": self.public_key,
                "template_params": {
                    "to_email": to_email,
                    "subject": subject,
                    "message": message,
                    "from_name": "MARK - Real Estate Assistant",
                    "reply_to": to_email
                }
            }
            
            # Add private key if available
            if self.private_key:
                payload["accessToken"] = self.private_key
            
            # Send POST request to EmailJS API
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.EMAILJS_API_URL,
                    json=payload,
                    headers={"Content-Type": "application/json"},
                    timeout=10.0
                )
                
                if response.status_code == 200:
                    logger.info(f"Email sent successfully via EmailJS (dynamic) to {to_email}")
                    return True
                else:
                    logger.error(f"EmailJS API error: {response.status_code} - {response.text}")
                    return False
                    
        except httpx.TimeoutException:
            logger.error("EmailJS API request timed out")
            return False
        except Exception as e:
            logger.error(f"EmailJS API error: {e}")
            return False

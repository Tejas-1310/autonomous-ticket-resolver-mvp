"""
Notification Manager - Handles stakeholder notifications and communications
"""

import logging
import smtplib
import time
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, List
import aiohttp
import json


class NotificationManager:
    """Manages notifications to stakeholders about ticket progress."""
    
    def __init__(self, config: Dict):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.enabled = config.get('enabled', False)
        
        # Email configuration
        self.email_config = config.get('email', {})
        self.smtp_server = self.email_config.get('smtp_server')
        self.smtp_port = self.email_config.get('smtp_port', 587)
        self.email_username = self.email_config.get('username')
        self.email_password = self.email_config.get('password')
        
        # Slack configuration
        self.slack_config = config.get('slack', {})
        self.slack_webhook = self.slack_config.get('webhook_url')
        
        # Stakeholder lists
        self.stakeholders = config.get('stakeholders', [])
        self.update_frequency = config.get('update_frequency', 'hourly')
        
    async def send_progress_update(self, ticket_id: str, progress: Dict) -> bool:
        """Send progress update to configured stakeholders."""
        if not self.enabled:
            return True
        
        try:
            message = self._format_progress_message(ticket_id, progress)
            
            # Send via configured channels
            success = True
            
            if self.email_config.get('enabled'):
                success &= await self._send_email_notification(ticket_id, message)
            
            if self.slack_config.get('enabled'):
                success &= await self._send_slack_notification(ticket_id, message)
            
            return success
            
        except Exception as e:
            self.logger.error(f"Failed to send progress update: {e}")
            return False
    
    async def send_status_change(self, ticket_id: str, old_status: str, new_status: str) -> bool:
        """Send notification about status change."""
        if not self.enabled:
            return True
        
        try:
            message = f"Ticket {ticket_id} status changed from '{old_status}' to '{new_status}'"
            
            success = True
            
            if self.email_config.get('enabled'):
                success &= await self._send_email_notification(
                    ticket_id, 
                    message, 
                    subject=f"Status Update: {ticket_id}"
                )
            
            if self.slack_config.get('enabled'):
                success &= await self._send_slack_notification(ticket_id, message)
            
            return success
            
        except Exception as e:
            self.logger.error(f"Failed to send status change notification: {e}")
            return False
    
    async def send_work_summary(self, ticket_id: str, summary: Dict) -> bool:
        """Send work summary at end of session."""
        if not self.enabled:
            return True
        
        try:
            message = self._format_work_summary(ticket_id, summary)
            
            success = True
            
            if self.email_config.get('enabled'):
                success &= await self._send_email_notification(
                    ticket_id, 
                    message, 
                    subject=f"Work Summary: {ticket_id}"
                )
            
            if self.slack_config.get('enabled'):
                success &= await self._send_slack_notification(ticket_id, message)
            
            return success
            
        except Exception as e:
            self.logger.error(f"Failed to send work summary: {e}")
            return False
    
    def _format_progress_message(self, ticket_id: str, progress: Dict) -> str:
        """Format progress information into readable message."""
        try:
            message_parts = [
                f"Progress Update for {ticket_id}",
                f"Time: {progress.get('timestamp', 'Unknown')}",
                "",
                f"Summary: {progress.get('summary', 'Work in progress')}",
                f"Progress Score: {progress.get('progress_score', 0)}/10"
            ]
            
            # Add file details if available
            file_details = progress.get('details', {}).get('files', {})
            if file_details.get('files_modified', 0) > 0:
                message_parts.extend([
                    "",
                    "File Activity:",
                    f"- Files modified: {file_details.get('files_modified', 0)}",
                    f"- Total changes: {file_details.get('total_changes', 0)}"
                ])
            
            # Add commit details if available
            commit_details = progress.get('details', {}).get('commits', {})
            if commit_details.get('commit_count', 0) > 0:
                message_parts.extend([
                    "",
                    "Git Activity:",
                    f"- Commits: {commit_details.get('commit_count', 0)}",
                    f"- Files in commits: {commit_details.get('total_files_changed', 0)}"
                ])
                
                commit_types = commit_details.get('commit_types', {})
                if commit_types:
                    message_parts.append("- Commit types: " + ", ".join(f"{k}({v})" for k, v in commit_types.items()))
            
            return "\n".join(message_parts)
            
        except Exception as e:
            self.logger.error(f"Failed to format progress message: {e}")
            return f"Progress update for {ticket_id} - details unavailable"
    
    def _format_work_summary(self, ticket_id: str, summary: Dict) -> str:
        """Format work summary into readable message."""
        try:
            message_parts = [
                f"Work Session Summary for {ticket_id}",
                "",
                f"Duration: {summary.get('duration_hours', 0):.1f} hours",
                f"Files modified: {summary.get('files_modified', 0)}",
                f"Total changes: {summary.get('total_changes', 0)}",
                f"Commits made: {summary.get('commits', 0)}"
            ]
            
            if summary.get('final_status'):
                message_parts.append(f"Final status: {summary['final_status']}")
            
            if summary.get('notes'):
                message_parts.extend(["", "Notes:", summary['notes']])
            
            return "\n".join(message_parts)
            
        except Exception as e:
            self.logger.error(f"Failed to format work summary: {e}")
            return f"Work session completed for {ticket_id}"
    
    async def _send_email_notification(self, ticket_id: str, message: str, subject: str = None) -> bool:
        """Send email notification."""
        try:
            if not self.stakeholders:
                return True
            
            if not subject:
                subject = f"Progress Update: {ticket_id}"
            
            # Create message
            msg = MIMEMultipart()
            msg['From'] = self.email_username
            msg['To'] = ", ".join(self.stakeholders)
            msg['Subject'] = subject
            
            msg.attach(MIMEText(message, 'plain'))
            
            # Send email
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.email_username, self.email_password)
            
            text = msg.as_string()
            server.sendmail(self.email_username, self.stakeholders, text)
            server.quit()
            
            self.logger.info(f"Email notification sent for {ticket_id}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to send email notification: {e}")
            return False
    
    async def _send_slack_notification(self, ticket_id: str, message: str) -> bool:
        """Send Slack notification."""
        try:
            if not self.slack_webhook:
                return True
            
            payload = {
                'text': f"JIRA Automation Update",
                'attachments': [
                    {
                        'color': 'good',
                        'title': f"Ticket {ticket_id}",
                        'text': message,
                        'footer': 'JIRA Automation Agent',
                        'ts': int(time.time())
                    }
                ]
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    self.slack_webhook,
                    data=json.dumps(payload),
                    headers={'Content-Type': 'application/json'}
                ) as response:
                    if response.status == 200:
                        self.logger.info(f"Slack notification sent for {ticket_id}")
                        return True
                    else:
                        self.logger.error(f"Slack notification failed: {response.status}")
                        return False
                        
        except Exception as e:
            self.logger.error(f"Failed to send Slack notification: {e}")
            return False

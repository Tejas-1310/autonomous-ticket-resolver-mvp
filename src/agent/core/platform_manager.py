"""
Platform Manager - Unified interface for different project management platforms
"""

import logging
from typing import Dict, List, Optional, Union
from agent.core.jira_client import JiraClient
from agent.core.trello_client import TrelloClient


class PlatformManager:
    """Unified interface for different project management platforms."""
    
    def __init__(self, config: Dict):
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Determine which platform to use
        self.platform_type = config.get('platform', {}).get('type', 'trello').lower()
        
        if self.platform_type == 'jira':
            self.client = JiraClient(config.get('jira', {}))
            self.logger.info("Using JIRA platform")
        elif self.platform_type == 'trello':
            self.client = TrelloClient(config.get('trello', {}))
            self.logger.info("Using Trello platform")
        else:
            raise ValueError(f"Unsupported platform: {self.platform_type}")
    
    async def get_ticket(self, ticket_id: str) -> Optional[Dict]:
        """Get ticket/card information."""
        if self.platform_type == 'jira':
            return await self.client.get_ticket(ticket_id)
        elif self.platform_type == 'trello':
            return await self.client.get_card(ticket_id)
    
    async def transition_ticket(self, ticket_id: str, status: str) -> bool:
        """Transition ticket/card to new status."""
        if self.platform_type == 'jira':
            return await self.client.transition_ticket(ticket_id, status)
        elif self.platform_type == 'trello':
            # Map common statuses to Trello lists
            status_mapping = {
                'to do': 'To Do',
                'in progress': 'In Progress', 
                'code review': 'Code Review',
                'testing': 'Testing',
                'done': 'Done'
            }
            trello_list = status_mapping.get(status.lower(), status)
            return await self.client.move_card_to_list(ticket_id, trello_list)
    
    async def add_comment(self, ticket_id: str, comment: str) -> bool:
        """Add comment to ticket/card."""
        return await self.client.add_comment(ticket_id, comment)
    
    async def log_work(self, ticket_id: str, hours: float, description: str = None) -> bool:
        """Log work time."""
        if self.platform_type == 'jira':
            return await self.client.log_work(ticket_id, hours, description)
        elif self.platform_type == 'trello':
            # For Trello, add time tracking as a label/comment
            success = await self.client.add_time_tracking_label(ticket_id, hours)
            if description:
                await self.client.add_comment(ticket_id, f"Work completed: {description}")
            return success
    
    async def add_progress_update(self, ticket_id: str, progress_text: str) -> bool:
        """Add progress update (platform-specific implementation)."""
        if self.platform_type == 'jira':
            return await self.client.add_comment(ticket_id, progress_text)
        elif self.platform_type == 'trello':
            # Add as both comment and checklist item for better visibility
            comment_success = await self.client.add_comment(ticket_id, progress_text)
            checklist_success = await self.client.add_checklist_item(
                ticket_id, 
                f"✅ {progress_text[:50]}..." if len(progress_text) > 50 else f"✅ {progress_text}"
            )
            return comment_success or checklist_success
    
    async def search_tickets(self, query: str) -> List[Dict]:
        """Search for tickets/cards."""
        if self.platform_type == 'jira':
            return await self.client.search_tickets(query)
        elif self.platform_type == 'trello':
            return await self.client.search_cards(query)
    
    async def test_connection(self) -> bool:
        """Test platform connection."""
        return await self.client.test_connection()
    
    def get_platform_info(self) -> Dict:
        """Get information about the current platform."""
        return {
            'type': self.platform_type,
            'name': 'JIRA' if self.platform_type == 'jira' else 'Trello',
            'supports_time_tracking': self.platform_type == 'jira',
            'supports_status_transitions': True,
            'supports_comments': True,
            'supports_search': True
        }

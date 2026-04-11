"""
JIRA Client - Interface for JIRA API operations
"""

import logging
from typing import Dict, List, Optional
import aiohttp
import base64
import json
from datetime import datetime


class JiraClient:
    """Client for interacting with JIRA REST API."""
    
    def __init__(self, config: Dict):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.base_url = config.get('server_url', '').rstrip('/')
        self.username = config.get('username')
        self.api_token = config.get('api_token')
        self.project_key = config.get('project_key')
        
        # Create auth header
        auth_string = f"{self.username}:{self.api_token}"
        auth_bytes = auth_string.encode('ascii')
        auth_b64 = base64.b64encode(auth_bytes).decode('ascii')
        self.headers = {
            'Authorization': f'Basic {auth_b64}',
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
    
    async def get_ticket(self, ticket_id: str) -> Optional[Dict]:
        """Get ticket information from JIRA."""
        try:
            url = f"{self.base_url}/rest/api/3/issue/{ticket_id}"
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=self.headers) as response:
                    if response.status == 200:
                        ticket_data = await response.json()
                        self.logger.debug(f"Retrieved ticket {ticket_id}")
                        return ticket_data
                    elif response.status == 404:
                        self.logger.warning(f"Ticket {ticket_id} not found")
                        return None
                    else:
                        self.logger.error(f"Failed to get ticket {ticket_id}: {response.status}")
                        return None
                        
        except Exception as e:
            self.logger.error(f"Error getting ticket {ticket_id}: {e}")
            return None
    
    async def transition_ticket(self, ticket_id: str, status: str) -> bool:
        """Transition ticket to a new status."""
        try:
            # First, get available transitions
            transitions_url = f"{self.base_url}/rest/api/3/issue/{ticket_id}/transitions"
            
            async with aiohttp.ClientSession() as session:
                async with session.get(transitions_url, headers=self.headers) as response:
                    if response.status != 200:
                        self.logger.error(f"Failed to get transitions for {ticket_id}")
                        return False
                    
                    transitions_data = await response.json()
                    transitions = transitions_data.get('transitions', [])
                    
                    # Find the transition ID for the target status
                    transition_id = None
                    for transition in transitions:
                        if transition['to']['name'].lower() == status.lower():
                            transition_id = transition['id']
                            break
                    
                    if not transition_id:
                        self.logger.warning(f"No transition to '{status}' available for {ticket_id}")
                        return False
                    
                    # Perform the transition
                    transition_data = {
                        'transition': {'id': transition_id}
                    }
                    
                    async with session.post(
                        transitions_url, 
                        headers=self.headers, 
                        data=json.dumps(transition_data)
                    ) as response:
                        if response.status == 204:
                            self.logger.info(f"Transitioned {ticket_id} to {status}")
                            return True
                        else:
                            self.logger.error(f"Failed to transition {ticket_id}: {response.status}")
                            return False
                            
        except Exception as e:
            self.logger.error(f"Error transitioning ticket {ticket_id}: {e}")
            return False
    
    async def add_comment(self, ticket_id: str, comment: str) -> bool:
        """Add a comment to a JIRA ticket."""
        try:
            url = f"{self.base_url}/rest/api/3/issue/{ticket_id}/comment"
            
            comment_data = {
                'body': {
                    'type': 'doc',
                    'version': 1,
                    'content': [
                        {
                            'type': 'paragraph',
                            'content': [
                                {
                                    'type': 'text',
                                    'text': comment
                                }
                            ]
                        }
                    ]
                }
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    url, 
                    headers=self.headers, 
                    data=json.dumps(comment_data)
                ) as response:
                    if response.status == 201:
                        self.logger.info(f"Added comment to {ticket_id}")
                        return True
                    else:
                        self.logger.error(f"Failed to add comment to {ticket_id}: {response.status}")
                        return False
                        
        except Exception as e:
            self.logger.error(f"Error adding comment to {ticket_id}: {e}")
            return False
    
    async def log_work(self, ticket_id: str, hours: float, description: str = None) -> bool:
        """Log work time to a JIRA ticket."""
        try:
            url = f"{self.base_url}/rest/api/3/issue/{ticket_id}/worklog"
            
            # Convert hours to seconds
            time_spent_seconds = int(hours * 3600)
            
            worklog_data = {
                'timeSpentSeconds': time_spent_seconds,
                'started': datetime.now().strftime('%Y-%m-%dT%H:%M:%S.000+0000')
            }
            
            if description:
                worklog_data['comment'] = {
                    'type': 'doc',
                    'version': 1,
                    'content': [
                        {
                            'type': 'paragraph',
                            'content': [
                                {
                                    'type': 'text',
                                    'text': description
                                }
                            ]
                        }
                    ]
                }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    url, 
                    headers=self.headers, 
                    data=json.dumps(worklog_data)
                ) as response:
                    if response.status == 201:
                        self.logger.info(f"Logged {hours:.1f} hours to {ticket_id}")
                        return True
                    else:
                        self.logger.error(f"Failed to log work to {ticket_id}: {response.status}")
                        return False
                        
        except Exception as e:
            self.logger.error(f"Error logging work to {ticket_id}: {e}")
            return False
    
    async def search_tickets(self, jql: str) -> List[Dict]:
        """Search for tickets using JQL."""
        try:
            url = f"{self.base_url}/rest/api/3/search"
            
            search_data = {
                'jql': jql,
                'maxResults': 50,
                'fields': ['summary', 'status', 'assignee', 'created', 'updated']
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    url, 
                    headers=self.headers, 
                    data=json.dumps(search_data)
                ) as response:
                    if response.status == 200:
                        search_results = await response.json()
                        return search_results.get('issues', [])
                    else:
                        self.logger.error(f"Failed to search tickets: {response.status}")
                        return []
                        
        except Exception as e:
            self.logger.error(f"Error searching tickets: {e}")
            return []
    
    async def test_connection(self) -> bool:
        """Test connection to JIRA."""
        try:
            url = f"{self.base_url}/rest/api/3/myself"
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=self.headers) as response:
                    if response.status == 200:
                        user_data = await response.json()
                        self.logger.info(f"Connected to JIRA as {user_data.get('displayName')}")
                        return True
                    else:
                        self.logger.error(f"JIRA connection failed: {response.status}")
                        return False
                        
        except Exception as e:
            self.logger.error(f"JIRA connection error: {e}")
            return False

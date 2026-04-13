"""
Trello Client - Interface for Trello API operations
"""

import logging
from typing import Dict, List, Optional
import aiohttp
import json
from datetime import datetime


class TrelloClient:
    """Client for interacting with Trello REST API."""
    
    def __init__(self, config: Dict):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.base_url = "https://api.trello.com/1"
        self.api_key = config.get('api_key')
        self.token = config.get('token')
        self.board_id = config.get('board_id')
        
        # Common parameters for all requests
        self.auth_params = {
            'key': self.api_key,
            'token': self.token
        }
    
    async def get_card(self, card_id: str) -> Optional[Dict]:
        """Get card information from Trello."""
        try:
            url = f"{self.base_url}/cards/{card_id}"
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=self.auth_params) as response:
                    if response.status == 200:
                        card_data = await response.json()
                        self.logger.debug(f"Retrieved card {card_id}")
                        return card_data
                    elif response.status == 404:
                        self.logger.warning(f"Card {card_id} not found")
                        return None
                    else:
                        self.logger.error(f"Failed to get card {card_id}: {response.status}")
                        return None
                        
        except Exception as e:
            self.logger.error(f"Error getting card {card_id}: {e}")
            return None
    
    async def move_card_to_list(self, card_id: str, list_name: str) -> bool:
        """Move card to a specific list (equivalent to status transition)."""
        try:
            # First, get the target list ID
            list_id = await self._get_list_id_by_name(list_name)
            if not list_id:
                self.logger.error(f"List '{list_name}' not found")
                return False
            
            url = f"{self.base_url}/cards/{card_id}"
            data = {
                'idList': list_id,
                **self.auth_params
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.put(url, data=data) as response:
                    if response.status == 200:
                        self.logger.info(f"Moved card {card_id} to {list_name}")
                        return True
                    else:
                        self.logger.error(f"Failed to move card {card_id}: {response.status}")
                        return False
                        
        except Exception as e:
            self.logger.error(f"Error moving card {card_id}: {e}")
            return False
    
    async def add_comment(self, card_id: str, comment: str) -> bool:
        """Add a comment to a Trello card."""
        try:
            url = f"{self.base_url}/cards/{card_id}/actions/comments"
            data = {
                'text': comment,
                **self.auth_params
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(url, data=data) as response:
                    if response.status == 200:
                        self.logger.info(f"Added comment to card {card_id}")
                        return True
                    else:
                        self.logger.error(f"Failed to add comment to card {card_id}: {response.status}")
                        return False
                        
        except Exception as e:
            self.logger.error(f"Error adding comment to card {card_id}: {e}")
            return False
    
    async def add_checklist_item(self, card_id: str, item_text: str, checklist_name: str = "Progress") -> bool:
        """Add an item to a checklist (used for progress tracking)."""
        try:
            # Get or create checklist
            checklist_id = await self._get_or_create_checklist(card_id, checklist_name)
            if not checklist_id:
                return False
            
            url = f"{self.base_url}/checklists/{checklist_id}/checkItems"
            data = {
                'name': item_text,
                **self.auth_params
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(url, data=data) as response:
                    if response.status == 200:
                        self.logger.info(f"Added checklist item to card {card_id}")
                        return True
                    else:
                        self.logger.error(f"Failed to add checklist item: {response.status}")
                        return False
                        
        except Exception as e:
            self.logger.error(f"Error adding checklist item: {e}")
            return False
    
    async def update_card_description(self, card_id: str, description: str) -> bool:
        """Update card description (used for work logs)."""
        try:
            url = f"{self.base_url}/cards/{card_id}"
            data = {
                'desc': description,
                **self.auth_params
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.put(url, data=data) as response:
                    if response.status == 200:
                        self.logger.info(f"Updated description for card {card_id}")
                        return True
                    else:
                        self.logger.error(f"Failed to update card description: {response.status}")
                        return False
                        
        except Exception as e:
            self.logger.error(f"Error updating card description: {e}")
            return False
    
    async def add_time_tracking_label(self, card_id: str, hours: float) -> bool:
        """Add a time tracking label to the card."""
        try:
            # Create or get time tracking label
            label_name = f"⏱️ {hours:.1f}h"
            
            # For simplicity, we'll add this as a comment since labels are more complex
            time_comment = f"🕐 Time logged: {hours:.1f} hours ({datetime.now().strftime('%Y-%m-%d %H:%M')})"
            return await self.add_comment(card_id, time_comment)
                        
        except Exception as e:
            self.logger.error(f"Error adding time tracking: {e}")
            return False
    
    async def search_cards(self, query: str) -> List[Dict]:
        """Search for cards in the board."""
        try:
            url = f"{self.base_url}/search"
            params = {
                'query': f'board:{self.board_id} {query}',
                'cards_limit': 50,
                **self.auth_params
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        search_results = await response.json()
                        return search_results.get('cards', [])
                    else:
                        self.logger.error(f"Failed to search cards: {response.status}")
                        return []
                        
        except Exception as e:
            self.logger.error(f"Error searching cards: {e}")
            return []
    
    async def get_card_comments(self, card_id: str) -> List[Dict]:
        """Get all comments on a card, newest first."""
        try:
            url = f"{self.base_url}/cards/{card_id}/actions"
            params = {**self.auth_params, "filter": "commentCard"}
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        return await response.json()
                    return []
        except Exception as e:
            self.logger.error(f"Error getting comments for {card_id}: {e}")
            return []

    async def test_connection(self) -> bool:
        """Test connection to Trello."""
        try:
            url = f"{self.base_url}/members/me"
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=self.auth_params) as response:
                    if response.status == 200:
                        user_data = await response.json()
                        self.logger.info(f"Connected to Trello as {user_data.get('fullName')}")
                        return True
                    else:
                        self.logger.error(f"Trello connection failed: {response.status}")
                        return False
                        
        except Exception as e:
            self.logger.error(f"Trello connection error: {e}")
            return False
    
    async def _get_list_id_by_name(self, list_name: str) -> Optional[str]:
        """Get list ID by name with flexible matching."""
        try:
            url = f"{self.base_url}/boards/{self.board_id}/lists"
            
            # Map standard names to possible variations
            list_name_mapping = {
                "To Do": ["To Do", "To-do", "Todo", "Backlog"],
                "In Progress": ["In Progress", "Doing", "In-Progress", "Working", "Active"],
                "Code Review": ["Code Review", "Review", "Testing", "QA"],
                "Done": ["Done", "Done 🎉", "Completed", "Complete", "Finished"]
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=self.auth_params) as response:
                    if response.status == 200:
                        lists = await response.json()
                        
                        # First try exact match
                        for lst in lists:
                            if lst['name'] == list_name:
                                return lst['id']
                        
                        # Then try mapped variations
                        possible_names = list_name_mapping.get(list_name, [list_name])
                        for lst in lists:
                            if lst['name'] in possible_names:
                                self.logger.info(f"Mapped '{list_name}' to '{lst['name']}'")
                                return lst['id']
                        
                        self.logger.warning(f"List '{list_name}' not found. Available lists: {[lst['name'] for lst in lists]}")
                        return None
                    else:
                        self.logger.error(f"Failed to get lists: {response.status}")
                        return None
                        
        except Exception as e:
            self.logger.error(f"Error getting list ID: {e}")
            return None
    
    async def _get_or_create_checklist(self, card_id: str, checklist_name: str) -> Optional[str]:
        """Get existing checklist or create new one."""
        try:
            # Get existing checklists
            url = f"{self.base_url}/cards/{card_id}/checklists"
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=self.auth_params) as response:
                    if response.status == 200:
                        checklists = await response.json()
                        for checklist in checklists:
                            if checklist['name'] == checklist_name:
                                return checklist['id']
                    
                    # Create new checklist
                    create_url = f"{self.base_url}/cards/{card_id}/checklists"
                    data = {
                        'name': checklist_name,
                        **self.auth_params
                    }
                    
                    async with session.post(create_url, data=data) as create_response:
                        if create_response.status == 200:
                            new_checklist = await create_response.json()
                            return new_checklist['id']
                        else:
                            return None
                            
        except Exception as e:
            self.logger.error(f"Error with checklist: {e}")
            return None

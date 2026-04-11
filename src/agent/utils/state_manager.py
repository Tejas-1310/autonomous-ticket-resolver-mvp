"""
State Manager - Handles persistent state storage for the agent
"""

import json
import logging
import os
from datetime import datetime
from typing import Dict, Any, Optional
from pathlib import Path


class StateManager:
    """Manages persistent state storage for the agent."""
    
    def __init__(self, state_file: str = "data/state.json"):
        self.state_file = state_file
        self.logger = logging.getLogger(__name__)
        self._ensure_data_directory()
    
    def _ensure_data_directory(self) -> None:
        """Ensure the data directory exists."""
        try:
            data_dir = os.path.dirname(self.state_file)
            if data_dir:
                os.makedirs(data_dir, exist_ok=True)
        except Exception as e:
            self.logger.error(f"Failed to create data directory: {e}")
    
    async def save_state(self, state: Dict[str, Any]) -> bool:
        """Save state to persistent storage."""
        try:
            # Add timestamp
            state['last_updated'] = datetime.now().isoformat()
            
            with open(self.state_file, 'w') as file:
                json.dump(state, file, indent=2, default=str)
            
            self.logger.debug(f"State saved to {self.state_file}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to save state: {e}")
            return False
    
    async def load_state(self) -> Optional[Dict[str, Any]]:
        """Load state from persistent storage."""
        try:
            if not os.path.exists(self.state_file):
                self.logger.debug("No existing state file found")
                return None
            
            with open(self.state_file, 'r') as file:
                state = json.load(file)
            
            self.logger.debug(f"State loaded from {self.state_file}")
            return state
            
        except Exception as e:
            self.logger.error(f"Failed to load state: {e}")
            return None
    
    async def clear_state(self) -> bool:
        """Clear persistent state."""
        try:
            if os.path.exists(self.state_file):
                os.remove(self.state_file)
                self.logger.info("State cleared")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to clear state: {e}")
            return False
    
    async def update_state(self, updates: Dict[str, Any]) -> bool:
        """Update specific state values."""
        try:
            current_state = await self.load_state() or {}
            current_state.update(updates)
            return await self.save_state(current_state)
            
        except Exception as e:
            self.logger.error(f"Failed to update state: {e}")
            return False

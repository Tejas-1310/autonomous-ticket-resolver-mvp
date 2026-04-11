#!/usr/bin/env python3
"""
Check Trello board structure and list names
"""

import asyncio
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

from agent.core.config_manager import ConfigManager
from agent.core.trello_client import TrelloClient

async def check_board_structure():
    """Check the current board structure and list names."""
    
    print("🔍 Checking Trello board structure...")
    
    # Load configuration
    config_manager = ConfigManager()
    config = config_manager.load_config()
    
    # Initialize Trello client
    trello_client = TrelloClient(config['trello'])
    
    board_id = config['trello']['board_id']
    
    # Get board information
    url = f"{trello_client.base_url}/boards/{board_id}/lists"
    
    import aiohttp
    async with aiohttp.ClientSession() as session:
        async with session.get(url, params=trello_client.auth_params) as response:
            if response.status == 200:
                lists = await response.json()
                
                print(f"📋 Board ID: {board_id}")
                print(f"📝 Found {len(lists)} lists:")
                print("-" * 40)
                
                for i, list_item in enumerate(lists, 1):
                    print(f"{i}. Name: '{list_item['name']}'")
                    print(f"   ID: {list_item['id']}")
                    print(f"   Position: {list_item['pos']}")
                    print()
                
                # Check what the agent is looking for
                print("🤖 Agent expects these list names:")
                expected_lists = ["To Do", "In Progress", "Code Review", "Done"]
                for expected in expected_lists:
                    found = any(lst['name'] == expected for lst in lists)
                    status = "✅ FOUND" if found else "❌ MISSING"
                    print(f"   - '{expected}': {status}")
                
                print("\n💡 Suggestions:")
                if not any(lst['name'] == "In Progress" for lst in lists):
                    print("   - Create a list named 'In Progress'")
                if not any(lst['name'] == "Done" for lst in lists):
                    print("   - Create a list named 'Done'")
                    
            else:
                print(f"❌ Failed to get board lists: {response.status}")

if __name__ == "__main__":
    asyncio.run(check_board_structure())

#!/usr/bin/env python3
"""
Test JIRA connection and configuration
"""

import asyncio
import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from agent.core.config_manager import ConfigManager
from agent.core.platform_manager import PlatformManager
from agent.utils.logger import setup_logging


async def test_connection():
    """Test JIRA connection and basic functionality."""
    
    # Setup logging
    setup_logging()
    
    try:
        # Load configuration
        config_manager = ConfigManager()
        config = config_manager.load_config()
        
        # Get platform info
        platform_manager = PlatformManager(config)
        platform_info = platform_manager.get_platform_info()
        
        print("🔧 Configuration loaded successfully")
        print(f"   Platform: {platform_info['name']}")
        
        if platform_info['type'] == 'jira':
            print(f"   JIRA Server: {config['jira']['server_url']}")
            print(f"   Username: {config['jira']['username']}")
            print(f"   Project Key: {config['jira']['project_key']}")
        elif platform_info['type'] == 'trello':
            print(f"   Board ID: {config['trello']['board_id']}")
            print(f"   API Key: {config['trello']['api_key'][:8]}...")
        print()
        
        # Test platform connection
        print(f"🔗 Testing {platform_info['name']} connection...")
        connection_success = await platform_manager.test_connection()
        
        if connection_success:
            print(f"✅ {platform_info['name']} connection successful!")
            
            # Test searching for tickets/cards
            print(f"\n🔍 Testing {platform_info['type']} search...")
            
            if platform_info['type'] == 'jira':
                query = f"project = {config['jira']['project_key']} ORDER BY created DESC"
            else:
                query = "test"  # Simple search for Trello
                
            items = await platform_manager.search_tickets(query)
            
            if items:
                print(f"✅ Found {len(items)} items")
                print("   Recent items:")
                for item in items[:3]:
                    if platform_info['type'] == 'jira':
                        print(f"   - {item['key']}: {item['fields']['summary']}")
                    else:
                        print(f"   - {item['id']}: {item['name']}")
            else:
                print("⚠️  No items found (this might be normal for a new project)")
            
        else:
            print(f"❌ {platform_info['name']} connection failed!")
            if platform_info['type'] == 'jira':
                print("   Please check your JIRA credentials and server URL")
            else:
                print("   Please check your Trello API key, token, and board ID")
            return False
        
        print("\n✅ All tests passed! Agent is ready to use.")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False


if __name__ == "__main__":
    success = asyncio.run(test_connection())
    sys.exit(0 if success else 1)

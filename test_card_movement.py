#!/usr/bin/env python3
"""
Test card movement through workflow stages
"""

import asyncio
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

from agent.core.config_manager import ConfigManager
from agent.core.platform_manager import PlatformManager

async def test_card_workflow():
    """Test moving card through workflow stages."""
    
    print("🔄 Testing card workflow movement...")
    
    # Load configuration
    config_manager = ConfigManager()
    config = config_manager.load_config()
    
    # Initialize platform manager
    platform_manager = PlatformManager(config)
    
    ticket_id = "jGH9aY7W"
    
    # Test workflow progression
    workflow_stages = [
        ("In Progress", "🚀 Moving to In Progress - Development started"),
        ("Code Review", "🔍 Moving to Code Review - Implementation complete, ready for review"),
        ("Done", "✅ Moving to Done - QA validation completed successfully")
    ]
    
    for stage, comment in workflow_stages:
        print(f"📋 Moving card to '{stage}'...")
        
        # Add comment about the transition
        await platform_manager.add_comment(ticket_id, comment)
        
        # Move the card
        success = await platform_manager.transition_ticket(ticket_id, stage)
        
        if success:
            print(f"✅ Successfully moved to '{stage}'")
        else:
            print(f"❌ Failed to move to '{stage}'")
        
        await asyncio.sleep(2)  # Small delay between moves
    
    print("🎯 Workflow test complete! Check your Trello card.")

if __name__ == "__main__":
    asyncio.run(test_card_workflow())

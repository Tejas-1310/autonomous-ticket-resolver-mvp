#!/usr/bin/env python3
"""
Reset ticket to 'Doing' to demonstrate proper enterprise workflow
"""

import asyncio
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

from agent.core.config_manager import ConfigManager
from agent.core.platform_manager import PlatformManager

async def reset_ticket():
    """Reset ticket to demonstrate proper workflow."""
    
    # Load configuration
    config_manager = ConfigManager()
    config = config_manager.load_config()
    
    # Initialize platform manager
    platform_manager = PlatformManager(config)
    
    ticket_id = "Gc4Guabh"
    
    # Move back to Doing to demonstrate proper flow
    await platform_manager.transition_ticket(ticket_id, "In Progress")
    
    reset_comment = """🔄 **RESETTING FOR ENTERPRISE WORKFLOW DEMONSTRATION**

Resetting ticket to 'Doing' to demonstrate the proper enterprise workflow:

**Correct Enterprise Flow**:
1. Complete development work
2. Create Merge Request (MR/PR)
3. Code review and approval process
4. Merge to main branch
5. Production deployment
6. **THEN** mark ticket as Done

This ensures proper quality gates and approval processes are followed."""
    
    await platform_manager.add_comment(ticket_id, reset_comment)
    print("✅ Ticket reset to 'Doing' - Ready for enterprise workflow demo")

if __name__ == "__main__":
    asyncio.run(reset_ticket())

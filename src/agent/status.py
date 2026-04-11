#!/usr/bin/env python3
"""
Check agent status and display current state
"""

import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from agent.utils.state_manager import StateManager
from agent.utils.logger import setup_logging


async def show_status():
    """Display current agent status."""
    
    setup_logging()
    
    try:
        state_manager = StateManager()
        state = await state_manager.load_state()
        
        print("🤖 JIRA Automation Agent Status")
        print("=" * 40)
        
        if not state:
            print("Status: ⭕ Not running")
            print("No active work session found")
            return
        
        # Display current state
        current_ticket = state.get('current_ticket')
        work_start_time = state.get('work_start_time')
        status = state.get('status', 'unknown')
        
        print(f"Status: {'🟢 Active' if current_ticket else '⭕ Idle'}")
        
        if current_ticket:
            print(f"Current Ticket: {current_ticket}")
            
            if work_start_time:
                from datetime import datetime
                start_time = datetime.fromisoformat(work_start_time)
                duration = datetime.now() - start_time
                hours = duration.total_seconds() / 3600
                print(f"Work Duration: {hours:.1f} hours")
                print(f"Started: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        print(f"Agent Status: {status}")
        
        if state.get('last_updated'):
            print(f"Last Updated: {state['last_updated']}")
        
        # Additional status information
        print("\n📊 Session Information:")
        print(f"   Monitoring: {'✅ Active' if current_ticket else '❌ Inactive'}")
        
        # Check if log file exists
        import os
        if os.path.exists('logs/agent.log'):
            stat = os.stat('logs/agent.log')
            size_mb = stat.st_size / (1024 * 1024)
            print(f"   Log File: {size_mb:.1f} MB")
        
        # Check if state file exists
        if os.path.exists('data/state.json'):
            print("   State File: ✅ Present")
        else:
            print("   State File: ❌ Missing")
        
    except Exception as e:
        print(f"❌ Failed to get status: {e}")
        return False
    
    return True


if __name__ == "__main__":
    success = asyncio.run(show_status())
    sys.exit(0 if success else 1)

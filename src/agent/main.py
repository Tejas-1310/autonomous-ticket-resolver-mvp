#!/usr/bin/env python3
"""
JIRA Ticket Automation Agent
Main entry point for the agent that monitors development activity and updates JIRA tickets.
"""

import argparse
import asyncio
import logging
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from agent.core.agent_manager import AgentManager
from agent.core.config_manager import ConfigManager
from agent.utils.logger import setup_logging


async def main():
    """Main entry point for the JIRA automation agent."""
    parser = argparse.ArgumentParser(description="JIRA Ticket Automation Agent")
    parser.add_argument("--config", default="config/agent_config.yaml", help="Configuration file path")
    parser.add_argument("--start-work", action="store_true", help="Start working on a ticket")
    parser.add_argument("--stop-work", action="store_true", help="Stop working on current ticket")
    parser.add_argument("--ticket", help="Ticket ID to work on")
    parser.add_argument("--daemon", action="store_true", help="Run as daemon")
    parser.add_argument("--demo-mode", action="store_true", help="Run in demo mode")
    parser.add_argument("--simulate-review", action="store_true", help="Simulate code review completion")
    parser.add_argument("--stop", action="store_true", help="Stop running agent")
    parser.add_argument("--status", action="store_true", help="Show agent status")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose logging")
    
    args = parser.parse_args()
    
    # Setup logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    setup_logging(log_level)
    logger = logging.getLogger(__name__)
    
    try:
        # Load configuration
        config_manager = ConfigManager(args.config)
        config = config_manager.load_config()
        
        # Initialize agent manager
        agent_manager = AgentManager(config)
        
        if args.status:
            status = await agent_manager.get_status()
            print(f"Agent Status: {status}")
            return
            
        if args.stop:
            await agent_manager.stop()
            print("Agent stopped successfully")
            return
            
        if args.start_work:
            if not args.ticket:
                print("Error: --ticket required when using --start-work")
                sys.exit(1)
            await agent_manager.start_work(args.ticket)
            print(f"Started working on ticket {args.ticket}")
            
        if args.stop_work:
            await agent_manager.stop_work()
            print("Stopped working on current ticket")
            
        if args.simulate_review:
            if not args.ticket:
                print("Error: --ticket required when using --simulate-review")
                sys.exit(1)
            await agent_manager.simulate_review(args.ticket)
            print(f"Simulated review completion for ticket {args.ticket}")
            
        if args.daemon or args.demo_mode:
            logger.info("Starting JIRA automation agent...")
            if args.demo_mode:
                config['demo_mode'] = True
                logger.info("Running in demo mode")
            
            await agent_manager.run()
            
    except KeyboardInterrupt:
        logger.info("Agent stopped by user")
    except Exception as e:
        logger.error(f"Agent failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())

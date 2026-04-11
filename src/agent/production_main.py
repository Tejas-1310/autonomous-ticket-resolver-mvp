#!/usr/bin/env python3
"""
Production-Ready JIRA/Trello Automation Agent
Enhanced version with intelligent analysis, review stages, and code generation
"""

import argparse
import asyncio
import logging
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from agent.core.enhanced_agent_manager import EnhancedAgentManager
from agent.core.config_manager import ConfigManager
from agent.utils.logger import setup_logging


async def main():
    """Main entry point for the enhanced JIRA automation agent."""
    parser = argparse.ArgumentParser(description="Enhanced JIRA/Trello Automation Agent")
    parser.add_argument("--config", default="config/agent_config.yaml", help="Configuration file path")
    parser.add_argument("--start-work", action="store_true", help="Start working on a ticket")
    parser.add_argument("--stop-work", action="store_true", help="Stop working on current ticket")
    parser.add_argument("--ticket", help="Ticket ID to work on")
    parser.add_argument("--daemon", action="store_true", help="Run as daemon")
    parser.add_argument("--analyze", action="store_true", help="Analyze ticket without starting work")
    parser.add_argument("--review", action="store_true", help="Conduct manual review")
    parser.add_argument("--status", action="store_true", help="Show agent status")
    parser.add_argument("--log-level", default="INFO", choices=["DEBUG", "INFO", "WARNING", "ERROR"], 
                       help="Logging level")
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging(level=args.log_level)
    logger = logging.getLogger(__name__)
    
    try:
        # Load configuration
        config_manager = ConfigManager(args.config)
        config = config_manager.load_config()
        
        # Initialize enhanced agent manager
        agent = EnhancedAgentManager(config)
        
        # Handle different commands
        if args.status:
            await show_status(agent)
        elif args.analyze and args.ticket:
            await analyze_ticket(agent, args.ticket)
        elif args.start_work and args.ticket:
            success = await agent.start_work(args.ticket)
            if success:
                print(f"✅ Started enhanced work on ticket {args.ticket}")
                logger.info(f"Successfully started work on {args.ticket}")
            else:
                print(f"❌ Failed to start work on ticket {args.ticket}")
                sys.exit(1)
        elif args.stop_work:
            success = await agent.stop_work()
            if success:
                print("✅ Stopped working on current ticket")
                logger.info("Successfully stopped work")
            else:
                print("❌ Failed to stop work")
                sys.exit(1)
        elif args.review:
            await conduct_manual_review(agent)
        elif args.daemon:
            logger.info("Starting enhanced JIRA automation agent in daemon mode...")
            await agent.run_daemon()
        else:
            # Interactive mode
            await interactive_mode(agent)
            
    except KeyboardInterrupt:
        logger.info("Agent interrupted by user")
        print("\n👋 Agent stopped by user")
    except Exception as e:
        logger.error(f"Agent error: {e}")
        print(f"❌ Error: {e}")
        sys.exit(1)


async def show_status(agent: EnhancedAgentManager):
    """Show agent status."""
    print("🤖 Enhanced JIRA Automation Agent Status")
    print("=" * 50)
    
    # Try to restore state
    restored = await agent.restore_state()
    
    if agent.current_ticket:
        print(f"Status: 🟢 Active")
        print(f"Current Ticket: {agent.current_ticket}")
        print(f"Current Stage: {agent.current_stage.value if agent.current_stage else 'Unknown'}")
        
        if agent.work_start_time:
            duration = datetime.now() - agent.work_start_time
            hours = duration.total_seconds() / 3600
            print(f"Work Duration: {hours:.1f} hours")
            print(f"Started: {agent.work_start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        if agent.last_review_time:
            print(f"Last Review: {agent.last_review_time.strftime('%Y-%m-%d %H:%M:%S')}")
    else:
        print("Status: 🔵 Idle")
        print("No active ticket")
    
    print(f"\n📊 Configuration:")
    print(f"   Platform: {agent.config.get('platform', {}).get('type', 'unknown').title()}")
    print(f"   Auto Review: {'✅' if agent.auto_review else '❌'}")
    print(f"   Review Interval: {agent.review_interval} minutes")
    print(f"   Require Approval: {'✅' if agent.require_approval else '❌'}")


async def analyze_ticket(agent: EnhancedAgentManager, ticket_id: str):
    """Analyze ticket without starting work."""
    print(f"🔍 Analyzing ticket {ticket_id}...")
    
    try:
        # Get ticket details
        ticket = await agent.platform_manager.get_ticket(ticket_id)
        if not ticket:
            print(f"❌ Ticket {ticket_id} not found")
            return
        
        # Analyze ticket
        analysis = await agent.ticket_analyzer.analyze_ticket(ticket)
        
        # Display analysis
        print(f"\n📋 Ticket Analysis Results:")
        print(f"   Type: {analysis.ticket_type.value.title()}")
        print(f"   Priority: {analysis.priority.value.title()}")
        print(f"   Complexity: {analysis.estimated_complexity}")
        print(f"   Components: {', '.join(analysis.components) if analysis.components else 'None'}")
        print(f"   Technologies: {', '.join(analysis.technologies) if analysis.technologies else 'None'}")
        print(f"   Requirements: {len(analysis.requirements)} identified")
        print(f"   Acceptance Criteria: {len(analysis.acceptance_criteria)} identified")
        
        # Scan codebase
        print(f"\n📁 Scanning codebase...")
        codebase_analysis = await agent.codebase_scanner.scan_codebase(
            analysis.components, analysis.technologies
        )
        
        print(f"   Relevant Files: {len(codebase_analysis.relevant_files)}")
        print(f"   Patterns: {', '.join(codebase_analysis.suggested_patterns) if codebase_analysis.suggested_patterns else 'None'}")
        print(f"   Reusable Components: {len(codebase_analysis.reusable_components)}")
        
        print(f"\n💡 Suggested Approach:")
        print(f"   {analysis.suggested_approach}")
        
    except Exception as e:
        print(f"❌ Analysis failed: {e}")


async def conduct_manual_review(agent: EnhancedAgentManager):
    """Conduct manual review."""
    if not agent.current_ticket:
        print("❌ No active ticket to review")
        return
    
    print(f"🔍 Conducting manual review for {agent.current_ticket}...")
    await agent._conduct_review()
    print("✅ Manual review completed")


async def interactive_mode(agent: EnhancedAgentManager):
    """Interactive mode for agent control."""
    print("🤖 Enhanced JIRA Automation Agent - Interactive Mode")
    print("=" * 60)
    print("Commands:")
    print("  start <ticket_id>  - Start work on ticket")
    print("  stop              - Stop current work")
    print("  status            - Show status")
    print("  analyze <ticket>  - Analyze ticket")
    print("  review            - Manual review")
    print("  help              - Show this help")
    print("  quit              - Exit")
    print()
    
    while True:
        try:
            command = input("agent> ").strip().split()
            if not command:
                continue
            
            cmd = command[0].lower()
            
            if cmd == "quit" or cmd == "exit":
                break
            elif cmd == "help":
                print("Available commands: start, stop, status, analyze, review, help, quit")
            elif cmd == "status":
                await show_status(agent)
            elif cmd == "start" and len(command) > 1:
                ticket_id = command[1]
                success = await agent.start_work(ticket_id)
                print(f"{'✅' if success else '❌'} {'Started' if success else 'Failed to start'} work on {ticket_id}")
            elif cmd == "stop":
                success = await agent.stop_work()
                print(f"{'✅' if success else '❌'} {'Stopped' if success else 'Failed to stop'} work")
            elif cmd == "analyze" and len(command) > 1:
                ticket_id = command[1]
                await analyze_ticket(agent, ticket_id)
            elif cmd == "review":
                await conduct_manual_review(agent)
            else:
                print("Unknown command. Type 'help' for available commands.")
                
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"❌ Error: {e}")
    
    print("👋 Goodbye!")


if __name__ == "__main__":
    asyncio.run(main())

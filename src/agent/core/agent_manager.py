"""
Agent Manager - Core orchestration for the JIRA automation agent
"""

import asyncio
import logging
from datetime import datetime
from typing import Dict, Optional

from agent.core.platform_manager import PlatformManager
from agent.core.activity_monitor import ActivityMonitor
from agent.core.progress_analyzer import ProgressAnalyzer
from agent.core.notification_manager import NotificationManager
from agent.utils.state_manager import StateManager


class AgentManager:
    """Main agent manager that orchestrates all components."""
    
    def __init__(self, config: Dict):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.running = False
        
        # Initialize components
        self.platform_manager = PlatformManager(config)
        self.activity_monitor = ActivityMonitor(config.get('monitoring', {}))
        self.progress_analyzer = ProgressAnalyzer(config.get('analysis', {}))
        self.notification_manager = NotificationManager(config.get('notifications', {}))
        self.state_manager = StateManager()
        
        # Current work state
        self.current_ticket = None
        self.work_start_time = None
        
    async def start_work(self, ticket_id: str) -> None:
        """Start working on a specific ticket."""
        try:
            self.logger.info(f"Starting work on ticket {ticket_id}")
            
            # Validate ticket exists and is accessible
            ticket = await self.platform_manager.get_ticket(ticket_id)
            if not ticket:
                raise ValueError(f"Ticket {ticket_id} not found or not accessible")
            
            # Update ticket status to "In Progress"
            await self.platform_manager.transition_ticket(ticket_id, "In Progress")
            
            # Add initial comment
            start_time = datetime.now()
            comment = f"Started working on {ticket_id} at {start_time.strftime('%Y-%m-%d %H:%M:%S')}"
            await self.platform_manager.add_comment(ticket_id, comment)
            
            # Update internal state
            self.current_ticket = ticket_id
            self.work_start_time = start_time
            
            # Save state
            await self.state_manager.save_state({
                'current_ticket': ticket_id,
                'work_start_time': start_time.isoformat(),
                'status': 'working'
            })
            
            # Start monitoring
            await self.activity_monitor.start_monitoring(ticket_id)
            
            self.logger.info(f"Successfully started work on {ticket_id}")
            
        except Exception as e:
            self.logger.error(f"Failed to start work on {ticket_id}: {e}")
            raise
    
    async def stop_work(self) -> None:
        """Stop working on current ticket."""
        if not self.current_ticket:
            self.logger.warning("No active ticket to stop work on")
            return
        
        try:
            # Calculate work duration
            if self.work_start_time:
                duration = datetime.now() - self.work_start_time
                hours = duration.total_seconds() / 3600
                
                # Log work time
                await self.platform_manager.log_work(self.current_ticket, hours)
                
                # Add completion comment
                comment = f"Stopped working on {self.current_ticket}. Total time: {hours:.1f} hours"
                await self.platform_manager.add_comment(self.current_ticket, comment)
            
            # Stop monitoring
            await self.activity_monitor.stop_monitoring()
            
            # Clear state
            self.current_ticket = None
            self.work_start_time = None
            
            await self.state_manager.save_state({
                'current_ticket': None,
                'work_start_time': None,
                'status': 'idle'
            })
            
            self.logger.info("Stopped work on current ticket")
            
        except Exception as e:
            self.logger.error(f"Failed to stop work: {e}")
            raise
    
    async def simulate_review(self, ticket_id: str) -> None:
        """Simulate code review completion for demo purposes."""
        try:
            # Transition to code review
            await self.platform_manager.transition_ticket(ticket_id, "Code Review")
            
            # Add review comment
            comment = "Implementation completed. Code pushed to feature branch. Ready for review."
            await self.platform_manager.add_comment(ticket_id, comment)
            
            # Simulate review completion after delay
            await asyncio.sleep(5)
            
            await self.platform_manager.transition_ticket(ticket_id, "Done")
            await self.platform_manager.add_comment(ticket_id, "Code review completed. Ticket resolved.")
            
            self.logger.info(f"Simulated review completion for {ticket_id}")
            
        except Exception as e:
            self.logger.error(f"Failed to simulate review for {ticket_id}: {e}")
            raise
    
    async def run(self) -> None:
        """Main agent loop."""
        self.running = True
        self.logger.info("JIRA automation agent started")
        
        # Restore previous state
        state = await self.state_manager.load_state()
        if state and state.get('current_ticket'):
            self.current_ticket = state['current_ticket']
            if state.get('work_start_time'):
                self.work_start_time = datetime.fromisoformat(state['work_start_time'])
            
            self.logger.info(f"Restored work session for ticket {self.current_ticket}")
        
        try:
            while self.running:
                await self._process_cycle()
                await asyncio.sleep(self.config.get('monitoring', {}).get('update_interval', 30) * 60)
                
        except Exception as e:
            self.logger.error(f"Agent loop failed: {e}")
            raise
        finally:
            self.logger.info("JIRA automation agent stopped")
    
    async def _process_cycle(self) -> None:
        """Process one cycle of monitoring and updates."""
        if not self.current_ticket:
            return
        
        try:
            # Get activity since last update
            activities = await self.activity_monitor.get_recent_activity()
            
            if activities:
                # Analyze progress
                progress = await self.progress_analyzer.analyze_progress(
                    self.current_ticket, activities
                )
                
                # Update ticket if significant progress
                if progress.get('significant_change'):
                    comment = progress.get('summary', 'Continued work on ticket')
                    await self.platform_manager.add_progress_update(self.current_ticket, comment)
                    
                    # Check for status transitions
                    if progress.get('suggested_status'):
                        await self.platform_manager.transition_ticket(
                            self.current_ticket, 
                            progress['suggested_status']
                        )
                
                # Send notifications if configured
                if self.config.get('notifications', {}).get('enabled'):
                    await self.notification_manager.send_progress_update(
                        self.current_ticket, progress
                    )
            
        except Exception as e:
            self.logger.error(f"Process cycle failed: {e}")
    
    async def stop(self) -> None:
        """Stop the agent."""
        self.running = False
        await self.activity_monitor.stop_monitoring()
    
    async def get_status(self) -> Dict:
        """Get current agent status."""
        return {
            'running': self.running,
            'current_ticket': self.current_ticket,
            'work_start_time': self.work_start_time.isoformat() if self.work_start_time else None,
            'monitoring_active': await self.activity_monitor.is_monitoring()
        }

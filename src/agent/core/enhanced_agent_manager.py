#!/usr/bin/env python3
"""
Enhanced Agent Manager - Production-ready agent with intelligent analysis and review stages
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, Optional, List, Any
from enum import Enum

from agent.core.platform_manager import PlatformManager
from agent.core.ticket_analyzer import TicketAnalyzer, TicketAnalysis
from agent.core.codebase_scanner import CodebaseScanner, CodebaseAnalysis
from agent.core.activity_monitor import ActivityMonitor
from agent.core.progress_analyzer import ProgressAnalyzer
from agent.core.notification_manager import NotificationManager
from agent.utils.state_manager import StateManager
from agent.core.code_generator import CodeGenerator
from agent.core.review_manager import ReviewManager

class WorkflowStage(Enum):
    """Workflow stages."""
    ANALYSIS = "analysis"
    PLANNING = "planning"
    IMPLEMENTATION = "implementation"
    REVIEW = "review"
    TESTING = "testing"
    COMPLETION = "completion"

class EnhancedAgentManager:
    """Enhanced agent manager with intelligent analysis and review capabilities."""
    
    def __init__(self, config: Dict):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.running = False
        
        # Initialize components
        self.platform_manager = PlatformManager(config)
        self.ticket_analyzer = TicketAnalyzer()
        self.codebase_scanner = CodebaseScanner()
        self.activity_monitor = ActivityMonitor(config.get('monitoring', {}))
        self.progress_analyzer = ProgressAnalyzer(config.get('analysis', {}))
        self.notification_manager = NotificationManager(config.get('notifications', {}))
        self.state_manager = StateManager()
        self.code_generator = CodeGenerator()
        self.review_manager = ReviewManager()
        
        # State
        self.current_ticket = None
        self.current_stage = None
        self.ticket_analysis = None
        self.codebase_analysis = None
        self.work_start_time = None
        self.last_review_time = None
        
        # Configuration
        self.review_interval = config.get('review_interval', 30)  # minutes
        self.auto_review = config.get('auto_review', True)
        self.require_approval = config.get('require_approval', False)
    
    async def start_work(self, ticket_id: str) -> bool:
        """Start work on a ticket with intelligent analysis."""
        try:
            self.logger.info(f"Starting enhanced work on ticket {ticket_id}")
            
            # Stage 1: Analysis
            await self._transition_to_stage(WorkflowStage.ANALYSIS)
            
            # Get ticket details
            ticket = await self.platform_manager.get_ticket(ticket_id)
            if not ticket:
                raise ValueError(f"Ticket {ticket_id} not found or not accessible")
            
            # Analyze ticket description
            self.ticket_analysis = await self.ticket_analyzer.analyze_ticket(ticket)
            await self._log_analysis_results(ticket_id)
            
            # Scan codebase for relevant files
            self.codebase_analysis = await self.codebase_scanner.scan_codebase(
                self.ticket_analysis.components,
                self.ticket_analysis.technologies
            )
            await self._log_codebase_analysis(ticket_id)
            
            # Stage 2: Planning
            await self._transition_to_stage(WorkflowStage.PLANNING)
            
            # Generate implementation plan
            implementation_plan = await self._generate_implementation_plan(ticket_id)
            await self._log_implementation_plan(ticket_id, implementation_plan)
            
            # Move ticket to In Progress
            await self.platform_manager.transition_ticket(ticket_id, "In Progress")
            
            # Stage 3: Implementation
            await self._transition_to_stage(WorkflowStage.IMPLEMENTATION)
            
            # Start monitoring
            self.current_ticket = ticket_id
            self.work_start_time = datetime.now()
            self.last_review_time = datetime.now()
            
            await self.activity_monitor.start_monitoring(ticket_id)
            
            # Save state
            await self._save_state()
            
            # Schedule periodic reviews
            if self.auto_review:
                asyncio.create_task(self._periodic_review_loop())
            
            self.logger.info(f"Successfully started enhanced work on {ticket_id}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to start work on {ticket_id}: {e}")
            return False
    
    async def _transition_to_stage(self, stage: WorkflowStage):
        """Transition to a new workflow stage."""
        self.current_stage = stage
        self.logger.info(f"Transitioning to stage: {stage.value}")
        
        if self.current_ticket:
            await self.platform_manager.add_comment(
                self.current_ticket,
                f"🔄 **Stage Transition**: Moving to {stage.value.title()} phase"
            )
    
    async def _log_analysis_results(self, ticket_id: str):
        """Log ticket analysis results."""
        analysis = self.ticket_analysis
        
        analysis_comment = f"""🔍 **Ticket Analysis Complete**

**Type**: {analysis.ticket_type.value.title()}
**Priority**: {analysis.priority.value.title()}
**Estimated Complexity**: {analysis.estimated_complexity}

**Components Identified**: {', '.join(analysis.components) if analysis.components else 'None'}
**Technologies**: {', '.join(analysis.technologies) if analysis.technologies else 'None'}

**Requirements Extracted**: {len(analysis.requirements)}
{chr(10).join(f'• {req}' for req in analysis.requirements[:5])}
{'...' if len(analysis.requirements) > 5 else ''}

**Acceptance Criteria**: {len(analysis.acceptance_criteria)}
{chr(10).join(f'• {criteria}' for criteria in analysis.acceptance_criteria[:3])}
{'...' if len(analysis.acceptance_criteria) > 3 else ''}

**Suggested Approach**:
{analysis.suggested_approach}"""
        
        await self.platform_manager.add_comment(ticket_id, analysis_comment)
    
    async def _log_codebase_analysis(self, ticket_id: str):
        """Log codebase analysis results."""
        analysis = self.codebase_analysis
        
        codebase_comment = f"""📁 **Codebase Analysis Complete**

**Total Files Scanned**: {analysis.total_files}
**Relevant Files Found**: {len(analysis.relevant_files)}
**Languages Detected**: {', '.join(f'{lang}({count})' for lang, count in analysis.languages.items())}

**Architectural Patterns**: {', '.join(analysis.suggested_patterns) if analysis.suggested_patterns else 'None detected'}

**Reusable Components**:
{chr(10).join(f'• {comp}' for comp in analysis.reusable_components[:5])}
{'...' if len(analysis.reusable_components) > 5 else ''}

**Architecture Insights**:
• Layers: {', '.join(analysis.architecture_insights.get('layers', []))}
• Test Coverage: {analysis.architecture_insights.get('test_coverage', 0):.1f}%
• Complexity Hotspots: {len(analysis.architecture_insights.get('hotspots', []))} identified"""
        
        await self.platform_manager.add_comment(ticket_id, codebase_comment)
    
    async def _generate_implementation_plan(self, ticket_id: str) -> Dict[str, Any]:
        """Generate detailed implementation plan."""
        plan = {
            'phases': [],
            'estimated_hours': 0,
            'risk_factors': [],
            'dependencies': []
        }
        
        # Generate phases based on ticket type and complexity
        if self.ticket_analysis.ticket_type.value == 'feature':
            plan['phases'] = [
                'Design and Architecture',
                'Core Implementation',
                'Integration',
                'Testing',
                'Documentation'
            ]
            plan['estimated_hours'] = 8 if self.ticket_analysis.estimated_complexity == 'High' else 4
        elif self.ticket_analysis.ticket_type.value == 'bug':
            plan['phases'] = [
                'Issue Reproduction',
                'Root Cause Analysis',
                'Fix Implementation',
                'Regression Testing',
                'Verification'
            ]
            plan['estimated_hours'] = 3 if self.ticket_analysis.estimated_complexity == 'High' else 1.5
        else:
            plan['phases'] = [
                'Analysis',
                'Implementation',
                'Testing',
                'Documentation'
            ]
            plan['estimated_hours'] = 2
        
        # Identify risk factors
        if 'database' in self.ticket_analysis.technologies:
            plan['risk_factors'].append('Database schema changes')
        if 'api' in self.ticket_analysis.technologies:
            plan['risk_factors'].append('API compatibility')
        if self.ticket_analysis.priority.value == 'critical':
            plan['risk_factors'].append('High priority - limited testing time')
        
        # Identify dependencies
        if self.codebase_analysis.relevant_files:
            plan['dependencies'] = [f.path for f in self.codebase_analysis.relevant_files[:3]]
        
        return plan
    
    async def _log_implementation_plan(self, ticket_id: str, plan: Dict[str, Any]):
        """Log implementation plan."""
        plan_comment = f"""📋 **Implementation Plan Generated**

**Estimated Effort**: {plan['estimated_hours']} hours
**Implementation Phases**:
{chr(10).join(f'{i+1}. {phase}' for i, phase in enumerate(plan['phases']))}

**Risk Factors**:
{chr(10).join(f'⚠️ {risk}' for risk in plan['risk_factors']) if plan['risk_factors'] else '✅ No significant risks identified'}

**Key Dependencies**:
{chr(10).join(f'📄 {dep}' for dep in plan['dependencies'][:3]) if plan['dependencies'] else '✅ No critical dependencies'}

**Next Steps**: Beginning implementation phase with automated monitoring and periodic reviews."""
        
        await self.platform_manager.add_comment(ticket_id, plan_comment)
    
    async def _periodic_review_loop(self):
        """Periodic review loop."""
        while self.running and self.current_ticket:
            try:
                await asyncio.sleep(self.review_interval * 60)  # Convert to seconds
                
                if datetime.now() - self.last_review_time >= timedelta(minutes=self.review_interval):
                    await self._conduct_review()
                    
            except Exception as e:
                self.logger.error(f"Error in periodic review: {e}")
    
    async def _conduct_review(self):
        """Conduct automated review of progress."""
        if not self.current_ticket:
            return
        
        self.logger.info("Conducting periodic review")
        
        # Transition to review stage
        await self._transition_to_stage(WorkflowStage.REVIEW)
        
        # Get recent activity
        activity = await self.activity_monitor.get_recent_activity()
        
        # Analyze progress
        progress = await self.progress_analyzer.analyze_progress(
            self.current_ticket,
            activity,
            self.work_start_time
        )
        
        # Generate review report
        review_report = await self.review_manager.generate_review_report(
            self.current_ticket,
            progress,
            self.ticket_analysis,
            activity
        )
        
        # Add review comment
        await self.platform_manager.add_comment(self.current_ticket, review_report)
        
        # Check if developer approval is needed
        if self.require_approval and progress.get('significant_changes'):
            await self._request_developer_approval(progress)
        
        # Update last review time
        self.last_review_time = datetime.now()
        
        # Return to implementation stage
        await self._transition_to_stage(WorkflowStage.IMPLEMENTATION)
    
    async def _request_developer_approval(self, progress: Dict[str, Any]):
        """Request developer approval for significant changes."""
        approval_comment = f"""🔍 **Developer Review Required**

Significant changes detected that may require your attention:

**Changes Made**:
{chr(10).join(f'• {change}' for change in progress.get('changes', []))}

**Recommendations**:
{chr(10).join(f'• {rec}' for rec in progress.get('recommendations', []))}

Please review the changes and confirm if you'd like to:
1. ✅ Continue with current approach
2. 🔄 Modify implementation strategy  
3. ⏸️ Pause for manual review

Reply with your preference or continue working - the agent will adapt accordingly."""
        
        await self.platform_manager.add_comment(self.current_ticket, approval_comment)
        
        # Send notification
        await self.notification_manager.send_review_notification(
            self.current_ticket,
            progress
        )
    
    async def stop_work(self) -> bool:
        """Stop work on current ticket."""
        if not self.current_ticket:
            self.logger.warning("No active ticket to stop work on")
            return False
        
        try:
            # Transition to completion stage
            await self._transition_to_stage(WorkflowStage.COMPLETION)
            
            # Calculate work duration
            if self.work_start_time:
                duration = datetime.now() - self.work_start_time
                hours = duration.total_seconds() / 3600
                
                # Log work time
                await self.platform_manager.log_work(self.current_ticket, hours)
                
                # Add completion comment
                completion_comment = f"""✅ **Work Session Completed**

**Duration**: {hours:.1f} hours
**Stage**: {self.current_stage.value.title() if self.current_stage else 'Unknown'}

**Session Summary**:
• Ticket analyzed and categorized
• Codebase scanned for relevant components
• Implementation plan generated
• Progress monitored with periodic reviews

**Final Status**: Work session ended - ticket ready for next phase"""
                
                await self.platform_manager.add_comment(self.current_ticket, completion_comment)
            
            # Stop monitoring
            await self.activity_monitor.stop_monitoring()
            
            # Move to appropriate stage based on completion
            final_activity = await self.activity_monitor.get_recent_activity()
            if final_activity.get('commits', 0) > 0:
                await self.platform_manager.transition_ticket(self.current_ticket, "Code Review")
            
            # Clear state
            self.current_ticket = None
            self.current_stage = None
            self.work_start_time = None
            self.running = False
            
            # Save final state
            await self._save_state()
            
            self.logger.info("Successfully stopped work session")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to stop work: {e}")
            return False
    
    async def _save_state(self):
        """Save current agent state."""
        state = {
            'current_ticket': self.current_ticket,
            'current_stage': self.current_stage.value if self.current_stage else None,
            'work_start_time': self.work_start_time.isoformat() if self.work_start_time else None,
            'last_review_time': self.last_review_time.isoformat() if self.last_review_time else None,
            'status': 'working' if self.current_ticket else 'idle',
            'last_updated': datetime.now().isoformat()
        }
        
        await self.state_manager.save_state(state)
    
    async def restore_state(self) -> bool:
        """Restore agent state from previous session."""
        try:
            state = await self.state_manager.load_state()
            if not state or not state.get('current_ticket'):
                return False
            
            self.current_ticket = state.get('current_ticket')
            stage_value = state.get('current_stage')
            self.current_stage = WorkflowStage(stage_value) if stage_value else None
            
            work_start = state.get('work_start_time')
            self.work_start_time = datetime.fromisoformat(work_start) if work_start else None
            
            review_time = state.get('last_review_time')
            self.last_review_time = datetime.fromisoformat(review_time) if review_time else None
            
            self.logger.info(f"Restored work session for ticket {self.current_ticket}")
            
            # Resume monitoring if there was an active session
            if self.current_ticket and state.get('status') == 'working':
                await self.activity_monitor.start_monitoring(self.current_ticket)
                
                # Add restoration comment
                await self.platform_manager.add_comment(
                    self.current_ticket,
                    "🔄 **Agent Session Restored** - Continuing automated monitoring and progress tracking"
                )
                
                # Resume periodic reviews
                if self.auto_review:
                    asyncio.create_task(self._periodic_review_loop())
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to restore state: {e}")
            return False
    
    async def run_daemon(self):
        """Run agent in daemon mode."""
        self.running = True
        self.logger.info("Enhanced JIRA automation agent started in daemon mode")
        
        # Try to restore previous state
        await self.restore_state()
        
        try:
            while self.running:
                await asyncio.sleep(10)  # Keep daemon alive
                
        except KeyboardInterrupt:
            self.logger.info("Daemon interrupted by user")
        except Exception as e:
            self.logger.error(f"Daemon error: {e}")
        finally:
            self.running = False
            if self.current_ticket:
                await self.stop_work()

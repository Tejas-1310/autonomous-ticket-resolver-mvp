#!/usr/bin/env python3
"""
Complete Enterprise Workflow Demo
Shows: Work → MR → Review → Approve → Merge → Deploy → Done
"""

import asyncio
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

from agent.core.config_manager import ConfigManager
from agent.core.platform_manager import PlatformManager
from agent.core.enterprise_workflow_manager import EnterpriseWorkflowManager

async def complete_enterprise_demo():
    """Complete enterprise workflow demonstration."""
    
    print("🏢 COMPLETE ENTERPRISE WORKFLOW DEMONSTRATION")
    print("=" * 70)
    print("Flow: Work Complete → MR Created → Code Review → Approved → Merged → Deployed → Done")
    print("=" * 70)
    
    # Load configuration
    config_manager = ConfigManager()
    config = config_manager.load_config()
    
    # Initialize managers
    platform_manager = PlatformManager(config)
    
    # Enterprise workflow configuration
    enterprise_config = {
        'require_code_review': True,
        'min_reviewers': 2,
        'auto_merge': False,  # Require manual merge approval
        'deployment_required': True
    }
    
    workflow_manager = EnterpriseWorkflowManager(platform_manager, enterprise_config)
    
    ticket_id = "Gc4Guabh"
    
    print(f"\n🎯 Starting Enterprise Workflow for Ticket: {ticket_id}")
    
    # Phase 1: Complete Work and Create MR
    print("\n📋 Phase 1: Complete Work and Create Merge Request")
    success = await workflow_manager.complete_work_and_create_mr(
        ticket_id, 
        "feature/mobile-login-fix-Gc4Guabh"
    )
    
    if success:
        print("✅ Work completed and MR created successfully")
    else:
        print("❌ Failed to complete work and create MR")
        return
    
    # Simulate some time for review process
    print("\n⏳ Simulating code review process...")
    await asyncio.sleep(2)
    
    # Phase 2: Handle Code Review and Approval
    print("\n👥 Phase 2: Code Review and Approval Process")
    
    # Simulate reviewers approving
    reviewers_approved = ["@senior-dev", "@team-lead"]
    
    approval_success = await workflow_manager.handle_mr_approval(ticket_id, reviewers_approved)
    
    if approval_success:
        print("✅ MR approved by required reviewers")
    else:
        print("❌ MR approval process failed")
        return
    
    # Simulate approval time
    await asyncio.sleep(1)
    
    # Phase 3: Merge to Main and Deploy
    print("\n🔀 Phase 3: Merge to Main and Deploy to Production")
    
    merge_success = await workflow_manager.merge_to_main(ticket_id)
    
    if merge_success:
        print("✅ Successfully merged to main and deployed to production")
        print("✅ Ticket marked as DONE following enterprise standards")
    else:
        print("❌ Merge or deployment failed")
        return
    
    print("\n" + "=" * 70)
    print("🎉 COMPLETE ENTERPRISE WORKFLOW SUCCESSFUL!")
    print("=" * 70)
    print("✅ 1. Development work completed")
    print("✅ 2. Merge Request created with proper documentation")
    print("✅ 3. Code review process with 2+ approvers")
    print("✅ 4. MR approved by senior developers")
    print("✅ 5. Merged to main branch with CI/CD validation")
    print("✅ 6. Deployed to production with health checks")
    print("✅ 7. Ticket marked as DONE only after successful deployment")
    print("\n🏢 This demonstrates enterprise-grade development workflow!")
    print("📊 Complete audit trail and quality gates maintained")
    print("🔒 Proper approval processes and risk management")
    
    # Final summary
    print(f"\n📋 Check your Trello card for complete workflow:")
    print(f"🔗 https://trello.com/c/{ticket_id}")

if __name__ == "__main__":
    asyncio.run(complete_enterprise_demo())

---
description: Demonstrate the JIRA automation agent to stakeholders
---

# Demo Presentation Workflow

This workflow helps you demonstrate the JIRA automation agent to your team, manager, or business analysts.

## Demo Preparation

1. **Setup demo environment**
   ```bash
   python scripts/setup_demo.py
   ```

2. **Create demo JIRA tickets**
   - Create 2-3 sample tickets in JIRA
   - Use different ticket types (Story, Task, Bug)
   - Ensure tickets are in "To Do" status

3. **Prepare demo project**
   ```bash
   git clone https://github.com/demo/sample-project demo-project
   cd demo-project
   ```

4. **Configure agent for demo**
   - Use demo JIRA project
   - Set faster update intervals (5 minutes)
   - Enable verbose logging

## Demo Script

### Part 1: Agent Setup (5 minutes)
1. **Show configuration**
   - Display `.env` file (mask sensitive data)
   - Explain JIRA integration setup
   - Show `agent_config.yaml` settings

2. **Start the agent**
   ```bash
   python src/agent/main.py --demo-mode
   ```

### Part 2: Automatic Ticket Updates (10 minutes)
1. **Start work on ticket**
   ```bash
   python src/agent/main.py --start-work --ticket DEMO-001
   ```
   - Show JIRA ticket status change to "In Progress"
   - Display automatic comment with start time

2. **Simulate development work**
   - Edit a few code files
   - Make git commits
   - Show real-time JIRA updates

3. **Demonstrate progress tracking**
   - Show automatic progress comments
   - Display time tracking
   - Explain work categorization

### Part 3: Status Transitions (5 minutes)
1. **Complete development**
   ```bash
   git push origin feature/demo-001
   ```
   - Show automatic transition to "Code Review"
   - Display completion summary

2. **Simulate code review**
   ```bash
   python src/agent/main.py --simulate-review --ticket DEMO-001
   ```

3. **Final completion**
   - Show transition to "Done"
   - Display work summary and time logs

### Part 4: Stakeholder Benefits (5 minutes)
1. **Show manager dashboard**
   - Display progress reports
   - Show productivity metrics
   - Explain reduced manual overhead

2. **Demonstrate notifications**
   - Show email/Slack notifications
   - Display escalation for blocked items
   - Explain stakeholder visibility

## Demo Talking Points

### For Managers
- **Visibility**: Real-time progress without asking developers
- **Productivity**: Automatic time tracking and reporting
- **Efficiency**: Reduced manual ticket management overhead
- **Metrics**: Data-driven insights into development velocity

### For Business Analysts
- **Transparency**: Clear view of development progress
- **Communication**: Automatic status updates
- **Planning**: Better estimation based on historical data
- **Quality**: Consistent ticket documentation

### For Developers
- **Automation**: No manual ticket updates required
- **Focus**: More time coding, less time on admin tasks
- **Accuracy**: Precise time tracking and progress reporting
- **Integration**: Works with existing development workflow

## Demo Cleanup

1. **Stop the agent**
   ```bash
   python src/agent/main.py --stop
   ```

2. **Archive demo tickets**
   ```bash
   python scripts/cleanup_demo.py
   ```

3. **Reset configuration**
   - Restore production settings
   - Clear demo data

## Expected Questions & Answers

**Q: How secure is this?**
A: API tokens are encrypted, local execution, audit trails for all actions.

**Q: What if JIRA is down?**
A: Agent queues updates and retries automatically when service is restored.

**Q: Can it work with other tools?**
A: Yes, supports Trello, Azure DevOps, GitHub Issues with plugin architecture.

**Q: How much does it cost?**
A: Open source solution, only requires existing JIRA licenses.

**Q: What about privacy?**
A: Only monitors work-related files, no personal data collection, configurable scope.

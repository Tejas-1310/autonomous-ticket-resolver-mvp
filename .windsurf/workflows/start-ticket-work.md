---
description: Start working on a JIRA ticket and begin automatic tracking
---

# Start Ticket Work Workflow

This workflow initiates automatic tracking for a JIRA ticket when you begin working on it.

## Prerequisites
- JIRA credentials configured in `.env` file
- Ticket ID available
- Agent running and monitoring

## Steps

1. **Identify the ticket you're working on**
   - Get the JIRA ticket ID (e.g., PROJ-123)
   - Ensure you have access to the ticket

2. **Start the agent monitoring**
   ```bash
   python src/agent/main.py --start-work --ticket PROJ-123
   ```

3. **Verify ticket status update**
   - Check JIRA ticket for automatic comment
   - Confirm status transition to "In Progress"
   - Verify time tracking has started

4. **Begin your development work**
   - The agent will now monitor file changes
   - Git commits will trigger progress updates
   - Regular status updates will be posted automatically

## Expected Outcomes
- JIRA ticket status changes to "In Progress"
- Initial comment posted: "Started working on [ticket] at [timestamp]"
- File monitoring activated for the project
- Time tracking initiated

## Troubleshooting
- If ticket doesn't update, check API credentials
- Verify network connectivity to JIRA server
- Check agent logs for error messages
- Ensure ticket is in a valid state for transition

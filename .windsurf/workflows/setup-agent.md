---
description: Setup and configure the JIRA automation agent
---

# Agent Setup Workflow

This workflow guides you through setting up the JIRA automation agent for the first time.

## Prerequisites
- Python 3.8+ installed
- JIRA account with API access
- Git repository for your project

## Steps

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Create environment configuration**
   ```bash
   cp .env.example .env
   ```

3. **Configure JIRA credentials**
   - Edit `.env` file with your JIRA details:
   ```
   JIRA_SERVER_URL=https://your-company.atlassian.net
   JIRA_USERNAME=your-email@company.com
   JIRA_API_TOKEN=your-api-token
   JIRA_PROJECT_KEY=PROJ
   ```

4. **Generate JIRA API token**
   - Go to https://id.atlassian.com/manage-profile/security/api-tokens
   - Create new token
   - Copy token to `.env` file

5. **Test JIRA connection**
   ```bash
   python src/agent/test_connection.py
   ```

6. **Configure project monitoring**
   - Edit `config/agent_config.yaml`
   - Set file patterns to monitor
   - Configure update intervals
   - Set stakeholder notifications

7. **Start the agent**
   ```bash
   python src/agent/main.py --daemon
   ```

8. **Verify agent is running**
   ```bash
   python src/agent/status.py
   ```

## Configuration Files Created
- `.env` - Environment variables and secrets
- `config/agent_config.yaml` - Agent behavior settings
- `logs/agent.log` - Runtime logs
- `data/state.json` - Agent state persistence

## Next Steps
- Use `/start-ticket-work` workflow to begin tracking a ticket
- Monitor `logs/agent.log` for activity
- Check JIRA for automatic updates

## Troubleshooting
- **Connection failed**: Verify JIRA URL and credentials
- **Permission denied**: Ensure API token has proper permissions
- **Agent won't start**: Check Python version and dependencies
- **No file monitoring**: Verify file patterns in config

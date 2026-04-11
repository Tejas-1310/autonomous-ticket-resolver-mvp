---
description: Setup Trello integration for local development and demos
---

# Trello Setup Workflow

This workflow guides you through setting up Trello integration, which is perfect for local development and demos because it's free, has generous API limits, and is easy to configure.

## Why Trello for Local Development?

✅ **Free API access** with generous rate limits  
✅ **Simple authentication** (just API key + token)  
✅ **No enterprise restrictions**  
✅ **Easy to create test boards/cards**  
✅ **Perfect for demos and prototyping**  

## Prerequisites

- Trello account (free)
- A Trello board for testing

## Steps

### 1. Get Trello API Credentials

1. **Get your API Key**
   - Go to https://trello.com/app-key
   - Copy your API Key

2. **Generate a Token**
   - On the same page, click "Token" link
   - Authorize the application
   - Copy the generated token

### 2. Create a Test Board

1. **Create a new Trello board**
   - Name it "Agent Test Board" or similar
   - Make it private for testing

2. **Set up lists (columns)**
   Create these lists in your board:
   - **To Do** - For new tickets
   - **In Progress** - For active work
   - **Code Review** - For review stage
   - **Testing** - For QA testing
   - **Done** - For completed work

3. **Get Board ID**
   - Open your board in browser
   - Look at the URL: `https://trello.com/b/BOARD_ID/board-name`
   - Copy the BOARD_ID part

### 3. Configure Environment

1. **Copy environment file**
   ```bash
   cp .env.example .env
   ```

2. **Edit .env file**
   ```env
   # Platform Selection
   PLATFORM_TYPE=trello
   
   # Trello Configuration
   TRELLO_API_KEY=your-api-key-here
   TRELLO_TOKEN=your-token-here
   TRELLO_BOARD_ID=your-board-id-here
   ```

### 4. Test Connection

1. **Test Trello connection**
   ```bash
   python src/agent/test_connection.py
   ```

2. **Expected output**
   ```
   🔧 Configuration loaded successfully
      Platform: Trello
      Board ID: 5f8a1b2c3d4e5f6789abcdef
   
   🔗 Testing Trello connection...
   ✅ Trello connection successful!
   Connected as: Your Name
   
   🔍 Testing card search...
   ✅ Found X cards in board
   
   ✅ All tests passed! Agent is ready to use.
   ```

### 5. Create Test Cards

1. **Create a few test cards**
   - Add cards to "To Do" list
   - Use format: "TEST-001: Sample task"
   - Add some description

2. **Note the card IDs**
   - Click on a card
   - Look at URL: `https://trello.com/c/CARD_ID/card-name`
   - Copy CARD_ID for testing

### 6. Test Agent Functionality

1. **Start work on a test card**
   ```bash
   python src/agent/main.py --start-work --ticket CARD_ID
   ```

2. **Verify in Trello**
   - Card should move to "In Progress"
   - Comment should be added with start time

3. **Make some file changes**
   - Edit files in your project
   - Make git commits

4. **Check for automatic updates**
   - Comments should appear in Trello
   - Progress checklist items added

## Trello vs JIRA Feature Mapping

| Feature | Trello Implementation | JIRA Implementation |
|---------|----------------------|-------------------|
| Status Transitions | Move between lists | Workflow transitions |
| Comments | Card comments | Issue comments |
| Time Tracking | Comments + labels | Built-in time logging |
| Progress Updates | Comments + checklists | Comments |
| Search | Trello search API | JQL queries |

## Demo Script for Trello

### Part 1: Show Trello Board (2 minutes)
1. **Open Trello board**
   - Show the workflow lists
   - Point out test cards

2. **Explain the mapping**
   - Lists = JIRA statuses
   - Cards = JIRA tickets
   - Comments = progress updates

### Part 2: Start Work (3 minutes)
1. **Start agent**
   ```bash
   python src/agent/main.py --start-work --ticket CARD_ID
   ```

2. **Show immediate changes**
   - Card moves to "In Progress"
   - Start time comment added

### Part 3: Development Activity (5 minutes)
1. **Edit code files**
   - Make meaningful changes
   - Show file monitoring in action

2. **Make commits**
   ```bash
   git add .
   git commit -m "Implement feature X"
   ```

3. **Show automatic updates**
   - Progress comments appear
   - Checklist items added
   - Time tracking comments

### Part 4: Completion (2 minutes)
1. **Simulate completion**
   ```bash
   python src/agent/main.py --simulate-review --ticket CARD_ID
   ```

2. **Show final state**
   - Card in "Done" list
   - Complete work summary
   - Time logged

## Troubleshooting

**Connection Failed**
- Verify API key and token
- Check board ID is correct
- Ensure board is accessible

**No Updates Appearing**
- Check file monitoring patterns
- Verify git repository setup
- Look at logs: `tail -f logs/agent.log`

**Card Not Found**
- Verify card ID format
- Check board permissions
- Ensure card exists in specified board

## Next Steps

- Use `/demo-presentation` workflow for full demo
- Switch to JIRA for enterprise deployment
- Configure notifications for stakeholders
- Set up CI/CD integration

## Benefits for Stakeholders

**For Managers:**
- Real-time visibility into development progress
- No need to interrupt developers for status updates
- Automatic time tracking and productivity metrics

**For Business Analysts:**
- Clear view of feature implementation progress
- Automatic documentation of development activities
- Better estimation data for future planning

**For Developers:**
- Zero manual ticket management overhead
- Focus on coding instead of administrative tasks
- Automatic work documentation

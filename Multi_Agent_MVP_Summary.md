# Autonomous Multi-Agent Ticket Resolution System
## MVP Project Summary & Architecture Document

---

## 📄 Page 1: Executive Summary & Vision

### The Problem
In standard software development lifecycles, developers spend a significant amount of time on operational overhead: reading tickets, creating branches, writing boilerplate code, running test suites, raising Merge Requests (MRs), requesting reviews, merging, and constantly updating the project management (PM) board. 

### The Solution
We have built an **Autonomous Multi-Agent System MVP** that orchestrates this entire workflow. By leveraging specialized, event-driven AI agents, the system automatically detects when work should begin, implements the code, runs tests, requests reviews, and merges the code—all while maintaining an exhaustive, real-time audit trail on the PM board.

### MVP Scope & Achievements
This MVP successfully demonstrates the **orchestration, communication, and safety** of the multi-agent architecture. 
- **Decoupled Architecture:** Agents communicate entirely via an asynchronous Event Bus.
- **Rich PM Board Sync:** Automatic updates to Trello cards with detailed code changes, commits, and test reports.
- **Human-in-the-Loop (HITL):** A robust terminal-based Approval Gate ensures developers retain full control before critical actions are taken.
- **Contextual Simulation:** The MVP dynamically generates realistic code changes, commits, and test results based on the semantic context of the ticket (e.g., Auth, Performance, UI/UX).

---

## 🏗️ Page 2: System Architecture & Core Components

The system is built on a highly scalable, asynchronous, event-driven architecture using Python's `asyncio`.

### 1. The Event Bus (`event_bus.py`)
The central nervous system. Agents do not call each other directly; instead, they publish and subscribe to events (e.g., `TICKET_MOVED_TO_DOING`, `IMPLEMENTATION_DONE`, `TESTS_COMPLETED`). This decoupling allows us to easily add new agents (like a QA Agent or Jira Agent) in the future without modifying existing code.

### 2. TrelloAgent (`trello_agent.py`)
The **Platform/Productivity Agent**. 
- **Observer:** Continuously polls the PM board to detect when tickets are moved to the "Doing" column.
- **Reporter:** Listens to all coding events on the Event Bus and translates them into rich, descriptive Markdown comments on the Trello card.
- **Manager:** Automatically transitions the ticket to "Done 🎉" when the MR is merged.

### 3. CodingAgent (`coding_agent.py`)
The **Engineering Agent**.
- Reacts to `TICKET_STARTED` events.
- Creates feature branches based on ticket IDs and titles.
- Generates code changes, writes unit tests, and commits code.
- Runs the test suite and calculates code coverage.
- Opens Merge Requests and manages the review/merge lifecycle.

---

## 🛡️ Page 3: Human-in-the-Loop (Approval Gate)

To ensure AI safety and developer oversight, we implemented a strict **Approval Gate** (`approval_gate.py`). The system is fully autonomous but pauses at critical junctures to request explicit human permission.

### The 5 Developer Checkpoints
1. **`START_WORK`**: Before creating a branch.
2. **`BEFORE_IMPLEMENTATION`**: Before writing code.
3. **`BEFORE_MR`**: After tests pass, before requesting peer review.
4. **`BEFORE_MERGE`**: After MR approval, before merging to `main`.
5. **`BEFORE_DONE`**: Before closing the ticket.

### Developer Experience (CLI)
When a checkpoint is reached, the terminal displays a clean UI banner summarizing the exact context:
```text
═════════════════════════════════════════════════════════════════
  ⏸️  DEVELOPER CHECKPOINT  [BEFORE_MR]
─────────────────────────────────────────────────────────────────
  📋  Implementation complete. ✅ 32/32 passed.

  ▶️   About to: Raise Merge Request for peer review

      branch               : feature/yz9kqvkk-qa-integration-test
      commits              : 3
      files changed        : 4
      tests                : ✅ 32/32 passed
      coverage             : 88%
─────────────────────────────────────────────────────────────────
  APPROVE            → proceed
  REJECT: <reason>   → stop workflow
═════════════════════════════════════════════════════════════════
```
Every decision (`APPROVE` or `REJECT`) is immediately logged as a permanent audit trail comment on the Trello ticket.

---

## 🔄 Page 4: The Autonomous Workflow Lifecycle

Here is the exact lifecycle achieved in the MVP when a ticket (e.g., *"User profile image upload fails on Safari"*) is processed:

1. **Trigger:** User runs the CLI, providing the Trello URL. The ticket is moved to "Doing".
2. **Branching:** CodingAgent creates `feature/kcr5bumc-user-profile-image-upload`.
3. **Implementation:** 
   - Analyzes codebase.
   - Modifies `src/utils/browserCompat.ts` and `src/components/FileUpload.tsx`.
   - Adds Safari-specific Blob handling commits.
4. **Testing:**
   - Runs `browserCompat.test.ts`.
   - Reports 100% pass rate, duration, and test coverage to the EventBus.
5. **Review:** 
   - Opens an MR (`pull/99-kcr5bumc`).
   - TrelloAgent posts a summary of the MR, file diffs, and reviewers.
   - Reviewers (simulated) approve the MR with notes ("LGTM").
6. **Merge & Close:**
   - CodingAgent merges the branch to `main`.
   - TrelloAgent posts a final success comment and moves the Trello card to "Done 🎉".

---

## 💬 Page 5: Rich Platform Integration

The MVP does not just leave generic "Code written" comments. The `TrelloAgent` dynamically parses event payloads to provide deep visibility directly inside the PM tool.

### Example Trello Comments Posted by the Agent:

**Implementation Complete**
> ✅ **Implementation Complete**
> **What changed:**
> Replaced deprecated FileReader.readAsDataURL with URL.createObjectURL to fix Safari/WebKit blob handling.
> 
> **Files changed (4):**
>   `src/utils/browserCompat.ts` (+42 -8) [modified]
>   `__tests__/browserCompat.test.ts` (+54 -0) [added]
> 
> **Commits (3):**
>   - fix(kCr5bumC): replace FileReader with URL.createObjectURL for WebKit

**Test Results**
> 🧪 **Unit Test Results: ✅ All tests passing**
> **Total:** 24 tests | **Passed:** 24 | **Failed:** 0
> **Duration:** 4.2s | **Coverage:** 91%
> 
> **Test Suites:**
>   ✅ browserCompat: 10/10 passed
>   ✅ ExistingRegressionSuite: 14/14 passed

This ensures Project Managers, QA, and other Developers have total context without ever needing to open the terminal or Git repository.

---

## 🚀 Page 6: Future Roadmap & Next Steps

This MVP successfully proves the orchestration layer. The next phase involves plugging real logic into these agent boundaries.

### Phase 2: Real LLM Integration
- Replace the simulated `_generate_code_context()` with actual calls to LLMs (e.g., Claude 3.5 Sonnet / GPT-4o) using frameworks like LangChain or AutoGen.
- Allow the CodingAgent to literally read the local file system, modify ASTs, and write real code via standard code-edit tools.

### Phase 3: Real CI/CD & Testing
- Replace the `_run_unit_tests()` simulation with actual subprocess calls to `npm test`, `pytest`, or `cargo test`.
- Parse actual JUnit XML or coverage reports to post to Trello.

### Phase 4: Platform Expansion
- Abstract `TrelloClient` into a generic `PMClient` interface.
- Add full support for **Jira**, **Linear**, and **Asana**.
- Add real GitHub/GitLab API integration for actual PR creation and webhook listening.

### Phase 5: Autonomous QA Agent
- Introduce a third agent: `QAAgent`. 
- Before the MR is raised, the `QAAgent` reads the MR diff, runs end-to-end Playwright tests, and can send the ticket back to the `CodingAgent` if the tests fail, creating an iterative self-healing loop.

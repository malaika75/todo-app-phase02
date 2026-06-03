---
id: 2
title: todo-ai-chatbot-plan
stage: plan
date: 2026-01-15
surface: agent
model: qwen3-coder-plus
feature: 003-todo-ai-chatbot
branch: 003-todo-ai-chatbot
user: Hassan
command: /sp.plan
labels: ["planning", "ai", "chatbot", "architecture"]
links:
  spec: ../specs/003-todo-ai-chatbot/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/003-todo-ai-chatbot/plan.md
  - specs/003-todo-ai-chatbot/research.md
  - specs/003-todo-ai-chatbot/data-model.md
  - specs/003-todo-ai-chatbot/contracts/chat-api-contract.md
  - specs/003-todo-ai-chatbot/quickstart.md
tests:

---

## Prompt

```text
# Implementation Plan: Todo AI Chatbot (Phase III)

**Phase**: III
**Feature**: AI-Powered Todo Chatbot
**Depends On**: Phase I & Phase II (unchanged)
**Execution Tool**: Claude Code
**Methodology**: Agentic Dev Stack + Spec-Driven Development

---

## High-Level Objective

Build an AI-powered conversational chatbot that allows authenticated users to manage their todo tasks using natural language.
The chatbot must use agents, subagents, and reusable skills, operate exclusively through MCP tools for task operations, persist all conversation state in Neon PostgreSQL, and integrate into the existing frontend without modifying Phase II functionality.

---

## Architectural Overview

### Core Layers

1. **Chat API Layer (FastAPI)**
2. **Agent System (Primary Agent + Subagents)**
3. **Skills Layer (Reusable Intelligence)**
4. **MCP Server (Task Operations Gateway)**
5. **Database Layer (Neon PostgreSQL)**
6. **Frontend Chat UI (Next.js)**

---

## Step-by-Step Execution Plan

---

## Step 1: Phase III Structure Preparation

### Actions
- Create a new directory: `spec/phase-3/`
- Ensure clean separation of:
  - agents
  - subagents
  - skills
  - MCP tools
  - chat API routes
- Do NOT modify any Phase I or Phase II files

### Outcome
- Phase III is fully isolated and append-only
- Existing todo app remains intact

---

## Step 2: Database Extensions (Neon PostgreSQL)

### Actions
- Add new tables without altering existing ones:
  - `conversations`
  - `messages`
- Relationships:
  - User → Conversations
  - Conversation → Messages
- Messages must store:
  - role (user / assistant)
  - content
  - timestamp
  - MCP tool usage metadata (if any)

### Outcome
- Persistent chat history per user
- Conversation continuity across reloads and server restarts

---

## Step 3: MCP Server – Task Operations

### Actions
- Implement MCP tools:
  - `add_task`
  - `list_tasks`
  - `update_task`
  - `complete_task`
  - `delete_task`
- Enforce:
  - user ownership checks
  - stateless execution
- Prevent direct database access from agents

### Outcome
- All task mutations go through MCP tools
- Safe, auditable task operations

---

## Step 4: Agent System Design

### Primary Agent: `TodoChatAgent`

#### Responsibilities
- Receive user message
- Load conversation context from DB
- Decide which subagent to invoke
- Produce final assistant response

---

### Subagents

#### 4.1 IntentAnalysisAgent
- Detect user intent from natural language
- Extract task-related entities
- Handle ambiguous requests

#### 4.2 TaskExecutionAgent
- Map intent to correct MCP tool
- Validate parameters
- Execute MCP tool calls

#### 4.3 ResponseFormattingAgent
- Convert tool output into user-friendly responses
- Confirm actions clearly
- Handle errors gracefully

### Outcome
- Clear responsibility separation
- Scalable agent architecture

---

## Step 5: Skills Layer (Reusable Intelligence)

### Actions
Implement stateless, reusable skills:
- `parse_user_intent`
- `extract_task_metadata`
- `validate_task_operation`
- `execute_mcp_tool`
- `format_user_response`

### Rules
- Skills must be:
  - Stateless
  - Reusable across agents
  - Independently testable

### Outcome
- Clean intelligence layer
- Bonus-ready implementation (subagents + skills)

---

## Step 6: Chat API Endpoint

### Endpoint
`POST /api/{user_id}/chat`

### Actions
- Authenticate user (reuse Phase II auth)
- Fetch conversation history
- Store incoming user message
- Run `TodoChatAgent`
- Persist assistant response
- Return response + tool metadata

### Outcome
- Stateless backend
- Reliable chat execution

---

## Step 7: Frontend Chat UI Integration

### Actions
- Add a new Chat entry point in existing frontend:
  - Button / icon / navbar item
- Open a dedicated chat page (e.g. `/chat`)
- Chat UI must:
  - Display full message history
  - Show loading and error states
  - Send messages to chat API
  - Render assistant replies

### Rules
- Do NOT modify existing todo UI
- No direct task CRUD from frontend

### Outcome
- ChatGPT-style experience
- Clean Phase II + Phase III integration

---

## Step 8: Error Handling & Edge Cases

### Handle
- Ambiguous intents
- Invalid task IDs
- Empty task lists
- MCP tool failures
- Invalid or expired auth

### Outcome
- Robust, user-friendly chatbot behavior

---

## Step 9: Testing Strategy

### Actions
- Test MCP tools independently
- Test skills and subagents in isolation
- Test full chat flow end-to-end

### Outcome
- Predictable, stable AI behavior

---

## Step 10: Phase III Validation

### Acceptance Checklist
- Users manage todos fully via chat
- MCP tools are the only mutation path
- Subagents and skills are used correctly
- Backend remains stateless
- Chat history persists correctly

---

## Final Deliverables

- AI-powered Todo Chatbot
- Subagent + skills-based architecture
- MCP-governed task operations
- Integrated frontend chat UI
- Phase III ready for demo and evaluation

---

## Execution Rules (Strict)

Claude Code MUST:
- Follow this plan step-by-step
- NOT modify Phase I or Phase II
- Reference Phase III specification continuously
- Tr
```

## Response snapshot

Created a comprehensive implementation plan for the Todo AI Chatbot (Phase III) with:

- Detailed technical context including current system architecture and unknowns
- Constitution compliance check ensuring all requirements are met
- Research document addressing MCP server configuration, agent patterns, and database schema
- Data model design for Conversation, Message, and AgentExecutionLog entities
- API contracts for chat interactions
- Quickstart guide for implementation

The plan follows the agentic architecture approach with subagents and skills, maintains all Phase I & II functionality, and ensures MCP-only task operations as specified.

## Outcome

- ✅ Impact: Complete implementation plan for Todo AI Chatbot with agentic architecture
- 🧪 Tests: N/A (planning phase)
- 📁 Files: Created plan.md, research.md, data-model.md, contracts/chat-api-contract.md, and quickstart.md
- 🔁 Next prompts: Ready for /sp.tasks to break down implementation into tasks
- 🧠 Reflection: Plan addresses all constitutional requirements and preserves existing functionality

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): N/A
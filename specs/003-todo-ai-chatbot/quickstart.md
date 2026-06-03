# Quickstart Guide: Todo AI Chatbot (Phase III)

## Development Environment Setup

### Prerequisites
- Node.js 18+ for frontend development
- Python 3.9+ for backend development
- PostgreSQL-compatible database (Neon recommended)
- Claude Code CLI installed

### Initial Setup
1. Clone the repository and navigate to the project directory
2. Install backend dependencies:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```
3. Install frontend dependencies:
   ```bash
   cd app
   npm install
   ```

## Phase III Specific Setup

### 1. Database Migration
Run the following commands to extend the database with Phase III tables:

```bash
# Navigate to backend directory
cd backend

# Create migration for new tables
alembic revision --autogenerate -m "Add Phase III tables: conversations, messages, agent_execution_logs"

# Apply the migration
alembic upgrade head
```

### 2. MCP Server Setup
Create the MCP server for task operations:

```bash
# In the backend directory
mkdir -p mcp_server/tools
```

Create the following MCP tools in the `mcp_server/tools/` directory:
- `add_task.py`
- `list_tasks.py`
- `update_task.py`
- `complete_task.py`
- `delete_task.py`

### 3. Agent System Implementation
Create the agent system in a new `agents/` directory:
- `primary_agent.py` (TodoChatAgent)
- `subagents/`
  - `intent_analysis_agent.py`
  - `task_execution_agent.py`
  - `response_formatting_agent.py`

### 4. Skills Layer
Create the skills in a `skills/` directory:
- `intent_parsing.py` (parse_user_intent)
- `metadata_extraction.py` (extract_task_metadata)
- `validation.py` (validate_task_operation)
- `tool_execution.py` (execute_mcp_tool)
- `response_formatting.py` (format_user_response)

## Running the Application

### Backend
```bash
cd backend
uvicorn main:app --reload
```

### MCP Server
```bash
cd backend/mcp_server
python server.py
```

### Frontend
```bash
cd app
npm run dev
```

## Key Integration Points

### 1. Authentication
The chat API will reuse the existing Better Auth JWT authentication from Phase II. Ensure the authentication middleware is properly applied to all chat endpoints.

### 2. Task Operations
All task operations must go through MCP tools to maintain the architecture's security and auditability requirements.

### 3. Conversation Persistence
Conversations and messages must be persisted to the database to maintain statelessness of the backend services.

## Testing Strategy

### Unit Tests
- Test individual agents and skills in isolation
- Test MCP tools with mock data
- Test data models and their relationships

### Integration Tests
- Test the full chat flow from user input to AI response
- Test conversation persistence and retrieval
- Test MCP tool execution within the agent system

### End-to-End Tests
- Test the complete user journey from chat interface to task management
- Verify that all acceptance criteria from the specification are met

## Common Commands

### Database Operations
```bash
# Create a new migration
alembic revision --autogenerate -m "Description of changes"

# Apply migrations
alembic upgrade head

# Downgrade migrations
alembic downgrade -1
```

### Running Tests
```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd app
npm run test
```

## Troubleshooting

### Authentication Issues
- Ensure JWT tokens are properly passed in the Authorization header
- Verify that the user_id in the token matches the requested resources

### MCP Tool Issues
- Check that MCP server is running and accessible
- Verify that all required tools are properly implemented
- Ensure proper error handling for tool failures

### Database Connection Issues
- Confirm database connection string is correct
- Verify that migrations have been applied
- Check that the database server is running
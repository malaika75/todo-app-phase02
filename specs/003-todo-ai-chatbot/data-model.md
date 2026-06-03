# Data Model: Todo AI Chatbot (Phase III)

## Entity: Conversation

**Description**: Represents a user's ongoing interaction session with the chatbot, containing message history

**Fields**:
- `id` (UUID, Primary Key)
  - Type: UUID
  - Constraints: Not Null, Unique, Auto-generated
  - Description: Unique identifier for the conversation
- `user_id` (UUID)
  - Type: UUID
  - Constraints: Not Null, Foreign Key to users table
  - Description: Links conversation to authenticated user
- `title` (String)
  - Type: String (255 characters)
  - Constraints: Not Null
  - Description: Generated from first message or user input
- `created_at` (DateTime)
  - Type: DateTime
  - Constraints: Not Null, Auto-generated
  - Description: Timestamp when conversation was created
- `updated_at` (DateTime)
  - Type: DateTime
  - Constraints: Not Null, Auto-generated/Updated
  - Description: Timestamp when conversation was last updated

**Relationships**:
- One-to-Many: User → Conversations
- One-to-Many: Conversation → Messages

---

## Entity: Message

**Description**: Individual exchanges between user and chatbot, including intent classification and metadata

**Fields**:
- `id` (UUID, Primary Key)
  - Type: UUID
  - Constraints: Not Null, Unique, Auto-generated
  - Description: Unique identifier for the message
- `conversation_id` (UUID)
  - Type: UUID
  - Constraints: Not Null, Foreign Key to conversations table
  - Description: Links message to its conversation
- `role` (String)
  - Type: Enum ('user', 'assistant')
  - Constraints: Not Null
  - Description: Indicates if message is from user or assistant
- `content` (Text)
  - Type: Text
  - Constraints: Not Null
  - Description: The actual message content
- `tool_calls` (JSON)
  - Type: JSON (Nullable)
  - Constraints: Nullable
  - Description: Stores MCP tool calls made during this message
- `tool_results` (JSON)
  - Type: JSON (Nullable)
  - Constraints: Nullable
  - Description: Stores results from MCP tools
- `created_at` (DateTime)
  - Type: DateTime
  - Constraints: Not Null, Auto-generated
  - Description: Timestamp when message was created

**Relationships**:
- Many-to-One: Message → Conversation
- One-to-Many: Message → AgentExecutionLogs

---

## Entity: AgentExecutionLog

**Description**: Records of subagent activities and tool usage for auditability and debugging

**Fields**:
- `id` (UUID, Primary Key)
  - Type: UUID
  - Constraints: Not Null, Unique, Auto-generated
  - Description: Unique identifier for the log entry
- `conversation_id` (UUID)
  - Type: UUID
  - Constraints: Not Null, Foreign Key to conversations table
  - Description: Links log to its conversation
- `message_id` (UUID)
  - Type: UUID
  - Constraints: Not Null, Foreign Key to messages table
  - Description: Links log to the associated message
- `agent_type` (String)
  - Type: String (100 characters)
  - Constraints: Not Null
  - Description: Type of agent that executed (IntentAnalysisAgent, etc.)
- `input_data` (JSON)
  - Type: JSON
  - Constraints: Not Null
  - Description: Input data provided to the agent
- `output_data` (JSON)
  - Type: JSON
  - Constraints: Not Null
  - Description: Output data produced by the agent
- `execution_time` (DateTime)
  - Type: DateTime
  - Constraints: Not Null, Auto-generated
  - Description: Timestamp when the agent executed
- `status` (String)
  - Type: Enum ('success', 'failure')
  - Constraints: Not Null
  - Description: Status of the agent execution

**Relationships**:
- Many-to-One: AgentExecutionLog → Conversation
- Many-to-One: AgentExecutionLog → Message

---

## Entity: Task (Extended from Phase II)

**Description**: Todo items that users manage through the chat interface, with properties like title, status, and timestamps

**Additional Considerations for Phase III**:
- Task operations will be accessed through MCP tools
- Task ownership will be verified through user_id
- Task data will be formatted for chat responses

**Relationships**:
- Many-to-One: Task → User (existing relationship from Phase II)
- Tasks will be accessed through MCP tools by the TaskExecutionAgent
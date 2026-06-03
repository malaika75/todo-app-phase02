# API Contract: Chat API for Todo AI Chatbot

## Base URL
`/api/{user_id}/`

## Authentication
All endpoints require JWT authentication via Authorization header:
```
Authorization: Bearer {jwt_token}
```

## Endpoints

### POST /chat

**Description**: Main endpoint for chat interactions with the AI chatbot

**Headers**:
- `Authorization: Bearer {jwt_token}`
- `Content-Type: application/json`

**Request Body**:
```json
{
  "message": "User's message to the chatbot",
  "conversation_id": "Optional: UUID of existing conversation (null for new)"
}
```

**Response**:
```json
{
  "conversation_id": "UUID of the conversation",
  "response": "AI's response message",
  "tool_used": "Name of MCP tool used (if any)",
  "tool_result": "Result from MCP tool (if any)",
  "timestamp": "ISO 8601 timestamp"
}
```

**HTTP Status Codes**:
- `200 OK`: Successfully processed message
- `400 Bad Request`: Invalid request format
- `401 Unauthorized`: Invalid or missing authentication
- `403 Forbidden`: User attempting to access another user's conversation
- `500 Internal Server Error`: Server error processing request

---

### GET /conversations

**Description**: Retrieve a list of user's conversations

**Headers**:
- `Authorization: Bearer {jwt_token}`

**Query Parameters**:
- `limit` (optional, integer): Number of conversations to return (default: 10)
- `offset` (optional, integer): Offset for pagination (default: 0)

**Response**:
```json
{
  "conversations": [
    {
      "id": "UUID of conversation",
      "title": "Conversation title",
      "created_at": "ISO 8601 timestamp",
      "updated_at": "ISO 8601 timestamp"
    }
  ],
  "total_count": "Total number of conversations",
  "limit": "Number of conversations returned",
  "offset": "Offset used"
}
```

**HTTP Status Codes**:
- `200 OK`: Successfully retrieved conversations
- `401 Unauthorized`: Invalid or missing authentication
- `500 Internal Server Error`: Server error retrieving conversations

---

### GET /conversation/{conversation_id}/messages

**Description**: Retrieve messages from a specific conversation

**Headers**:
- `Authorization: Bearer {jwt_token}`

**Path Parameters**:
- `conversation_id`: UUID of the conversation

**Query Parameters**:
- `limit` (optional, integer): Number of messages to return (default: 50)
- `offset` (optional, integer): Offset for pagination (default: 0)

**Response**:
```json
{
  "messages": [
    {
      "id": "UUID of message",
      "role": "user or assistant",
      "content": "Message content",
      "timestamp": "ISO 8601 timestamp",
      "tool_calls": "Array of tool calls made (if any)",
      "tool_results": "Results from tool calls (if any)"
    }
  ],
  "total_count": "Total number of messages",
  "limit": "Number of messages returned",
  "offset": "Offset used"
}
```

**HTTP Status Codes**:
- `200 OK`: Successfully retrieved messages
- `401 Unauthorized`: Invalid or missing authentication
- `403 Forbidden`: User attempting to access another user's conversation
- `404 Not Found`: Conversation does not exist
- `500 Internal Server Error`: Server error retrieving messages
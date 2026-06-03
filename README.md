# Todo Full-Stack Web Application

A full-stack todo web application with user authentication, task management, and responsive UI. The application uses Next.js App Router for the frontend, FastAPI for the backend, PostgreSQL for the database, and JWT-based authentication.

## Features

- User authentication (register, login, logout)
- Create, read, update, and delete tasks
- Filter and search tasks
- Responsive web interface
- JWT-based authentication
- Secure API endpoints
- Modern UI with smooth transitions
- Real-time task management
- AI-powered chatbot for task management
- Natural language processing for task creation and management
- Conversational interface for task operations
- Persistent conversation history per user

## Tech Stack

- **Frontend**: Next.js 16+ App Router, React 19, Tailwind CSS
- **Backend**: Python 3.11, FastAPI, SQLModel
- **Database**: PostgreSQL (Neon)
- **Authentication**: JWT tokens with custom implementation
- **Testing**: pytest (backend), Jest/React Testing Library (frontend)

## Prerequisites

- Node.js 18+
- Python 3.11+
- PostgreSQL (or Neon Postgres account)
- Git

## Setup Instructions

### 1. Clone the Repository

```bash
git clone [repository-url]
cd [repository-name]
```

### 2. Backend Setup

```bash
cd backend
pip install -r requirements.txt
.\venv\Scripts\activate
py -3.11 -m venv venv
```

### 3. Frontend Setup

```bash
npm install
```

### 4. Environment Configuration

Create `.env.local` file in the root directory with the following content:
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### 5. Database Setup

```bash
cd backend
python -m src.main init_db
```

### 6. Run the Application

**Backend:**
```bash
cd backend
python -m src.main
uvicorn src.main:app --reload

```

**Frontend:**
```bash
npm run dev
```

## API Endpoints

### Authentication
- `POST /api/auth/register` - Create new user
- `POST /api/auth/login` - User login
- `POST /api/auth/logout` - User logout

### Tasks
- `GET /api/{user_id}/tasks` - Get user's tasks (supports status and search query parameters)
- `POST /api/{user_id}/tasks` - Create new task
- `GET /api/{user_id}/tasks/{id}` - Get specific task
- `PUT /api/{user_id}/tasks/{id}` - Update task
- `DELETE /api/{user_id}/tasks/{id}` - Delete task

### Chat
- `POST /api/chat/` - Send message to AI chatbot and receive response
- `GET /api/chat/conversations` - Get user's conversation history
- `GET /api/chat/conversation/{conversation_id}/messages` - Get messages from a specific conversation

## Frontend Pages

- `/` - Landing page
- `/login` - Login page with modern design
- `/signup` - Registration page with modern design
- `/dashboard` - Dashboard with task management and integrated AI chatbot

## AI Chat Interface

- Floating chat button available on all authenticated pages
- ChatGPT-style interface accessible from the dashboard
- Natural language processing for task management
- Real-time conversation with AI assistant
- Support for task creation, listing, updating, and completion via chat
- Persistent conversation history

## Architecture

The application follows a clean architecture with separation of concerns:

- **Models**: Data definitions using SQLModel
- **Services**: Business logic
- **API**: Route definitions and request handling
- **App Router**: Modern Next.js page structure
- **Services**: API service for backend integration
- **AI Agents**: Subagent architecture for natural language processing
- **MCP Tools**: Safe operations gateway for task management
- **Conversation Models**: Persistent chat history storage

## Security

- All API endpoints require JWT authentication
- User data is isolated per authenticated user
- Passwords are hashed using bcrypt
- Input validation is implemented at multiple levels

## Testing

```bash
# Backend tests
cd backend
pytest

# Test AI chatbot functionality
# 1. Register and login to get authentication token
# 2. Use POST /api/chat/ endpoint to interact with the AI assistant
# 3. Verify task creation, listing, updating, and completion via chat
```
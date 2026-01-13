# Quickstart Guide: Todo Full-Stack Web Application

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
```

### 3. Frontend Setup
```bash
cd frontend
npm install
```

### 4. Environment Configuration
Create `.env` files in both backend and frontend directories:

**Backend (.env):**
```
DATABASE_URL=postgresql://username:password@localhost:5432/todoapp
SECRET_KEY=your-secret-key-here
```

**Frontend (.env):**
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
```

**Frontend:**
```bash
cd frontend
npm run dev
```

## API Endpoints

### Authentication
- `POST /api/auth/register` - Create new user
- `POST /api/auth/login` - User login
- `POST /api/auth/logout` - User logout

### Tasks
- `GET /api/{user_id}/tasks` - Get user's tasks
- `POST /api/{user_id}/tasks` - Create new task
- `GET /api/{user_id}/tasks/{id}` - Get specific task
- `PUT /api/{user_id}/tasks/{id}` - Update task
- `DELETE /api/{user_id}/tasks/{id}` - Delete task

## Testing
```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```
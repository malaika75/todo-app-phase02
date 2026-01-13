# Todo Full-Stack Web Application Development Guidelines

Auto-generated from all feature plans. Last updated: 2026-01-01

## Active Technologies

- Next.js 16+ with TypeScript
- FastAPI with Python 3.11+
- SQLModel ORM
- Neon PostgreSQL
- Better Auth with JWT
- Tailwind CSS
- RESTful API design

## Project Structure

```text
backend/
├── src/
│   ├── models/
│   │   ├── user.py
│   │   └── task.py
│   ├── services/
│   │   ├── auth.py
│   │   └── task_service.py
│   ├── api/
│   │   ├── auth.py
│   │   └── tasks.py
│   └── main.py
├── tests/
│   ├── unit/
│   └── integration/
└── requirements.txt

frontend/
├── src/
│   ├── components/
│   │   ├── Auth/
│   │   ├── Tasks/
│   │   └── Layout/
│   ├── pages/
│   │   ├── login/
│   │   ├── register/
│   │   └── dashboard/
│   ├── services/
│   │   └── api.js
│   └── styles/
│       └── globals.css
├── tests/
├── package.json
└── tailwind.config.js
```

## Commands

### Backend
```bash
# Install dependencies
pip install -r requirements.txt

# Run backend server
python -m src.main

# Run tests
pytest
```

### Frontend
```bash
# Install dependencies
npm install

# Run development server
npm run dev

# Run tests
npm test
```

### Database
```bash
# Initialize database
python -m src.main init_db
```

## Code Style

### Python (Backend)
- Follow PEP 8 style guide
- Use type hints for all function parameters and return values
- Use SQLModel for database models
- Use pytest for testing with 80%+ coverage

### TypeScript/JavaScript (Frontend)
- Use TypeScript with strict mode
- Follow Next.js best practices
- Use Tailwind CSS utility classes
- Write component tests with React Testing Library

## Recent Changes

- Feature 001-todo-fullstack-app: Added full-stack todo application with authentication, task management, and responsive UI
  - Implemented JWT-based authentication with Better Auth
  - Created REST API with CRUD operations for tasks
  - Built responsive UI with Next.js and Tailwind CSS

<!-- MANUAL ADDITIONS START -->
<!-- MANUAL ADDITIONS END -->
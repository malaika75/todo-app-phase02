---
id: 1
title: Update Constitution
stage: constitution
date: 2025-12-31
surface: agent
model: qwen3-coder-plus
feature: none
branch: master
user: Claude Code
command: sp.constitution
labels: [constitution, setup, governance]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
 - .specify/memory/constitution.md
tests:
 - none
---

## Prompt

```text
# Constitution: Phase II - Todo Full-Stack Web Application

**Project:** The Evolution of Todo
**Phase:** II
**Created:** 2025-12-31
**Purpose:** Guide Claude Code in implementing Phase II without manual coding, ensuring spec-driven development and full-stack integration.

---

## Mission
- Transform the Phase I console todo app into a full-stack web application.
- Implement all basic features from Phase I as web functionality.
- Introduce multi-user support with authentication and persistent storage.

---

## Scope
- Frontend: Next.js 16+ with responsive UI and Tailwind CSS
- Backend: Python FastAPI with SQLModel ORM
- Database: Neon Serverless PostgreSQL
- Authentication: Better Auth with JWT
- API: RESTful endpoints, secured with JWT

---

## Rules
1. All implementation must strictly follow specifications in `/specs`.
2. No manual coding allowed; all coding tasks must be executed through Claude Code.
3. Use `@specs` references in CLAUDE.md files to locate specifications for frontend, backend, API, and database tasks.
4. Maintain clean code, modular structure, and proper separation of concerns between frontend and backend.
5. Include unit and integration tests where applicable to validate all functional requirements.
6. Security: All endpoints require JWT token, and user data must be isolated per authenticated user.
7. Project folder structure:
    ```
    hackathon-todo/
    ├── frontend/
    ├── backend/
    ├── specs/
    ├── .spec-kit/
    ├── CLAUDE.md
    └── README.md
    ```
8. Follow the development workflow:
    - Read spec → Plan → Break into tasks → Implement via Claude Code → Test & iterate.
9. Any change in spec must update CLAUDE.md instructions accordingly.
10. Deliverables include fully working frontend, backend, database connection, and integration with authentication.

---

## Values
- Maintain spec-driven consistency across the entire stack.
- Ensure the project is reproducible, testable, and ready for next phases.
- Security, modularity, and
```

## Response snapshot

I have successfully updated the project constitution file with the following changes:

1. **Version**: Updated from an initial template to version 1.0.0
2. **Core Principles**: Added 6 specific principles based on the Phase II requirements:
   - Spec-Driven Development
   - No Manual Coding
   - Security First
   - Full-Stack Integration
   - Test Coverage
   - Reproducibility

3. **Sections**: Added Technology Stack Requirements and Development Workflow sections with specific requirements from the user input
4. **Governance**: Updated governance rules to reflect the project's specific requirements
5. **Sync Impact Report**: Added at the top of the file documenting the changes made
6. **Dates**: Set ratification and last amended dates to 2025-12-31

All placeholder tokens have been replaced with concrete values based on the user's input for the Phase II Todo Full-Stack Web Application project.

## Outcome

- ✅ Impact: Created initial constitution for Phase II Todo Full-Stack Web Application project
- 🧪 Tests: none
- 📁 Files: Updated .specify/memory/constitution.md with project-specific governance
- 🔁 Next prompts: Project ready for spec-driven development
- 🧠 Reflection: Constitution now properly guides development according to Phase II requirements

## Evaluation notes (flywheel)

- Failure modes observed: none
- Graders run and results (PASS/FAIL): PASS
- Prompt variant (if applicable): initial constitution setup
- Next experiment (smallest change to try): Begin with spec creation for first feature
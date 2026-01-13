<!--
SYNC IMPACT REPORT:
Version change: N/A (initial version) → 1.0.0
Modified principles: N/A
Added sections: Core Principles based on Phase II requirements
Removed sections: N/A
Templates requiring updates: N/A
Follow-up TODOs: None
-->
# The Evolution of Todo - Phase II Todo Full-Stack Web Application Constitution

## Core Principles

### Spec-Driven Development
All implementation must strictly follow specifications in `/specs`. No code should be written without a corresponding specification that has been reviewed and approved.

### No Manual Coding
All coding tasks must be executed through Claude Code. No manual coding is allowed; all development must be done using the specified tools and processes.

### Security First
All endpoints require JWT token, and user data must be isolated per authenticated user. Security must be considered at every level of the application architecture.

### Full-Stack Integration
Maintain clean code, modular structure, and proper separation of concerns between frontend and backend. The architecture must support both frontend and backend components effectively.

### Test Coverage
Include unit and integration tests where applicable to validate all functional requirements. Testing is mandatory for all features and must be implemented following TDD principles.

### Reproducibility
Ensure the project is reproducible, testable, and ready for next phases. All processes and configurations must be documented and repeatable.

## Technology Stack Requirements

Frontend: Next.js 16+ with responsive UI and Tailwind CSS
Backend: Python FastAPI with SQLModel ORM
Database: Neon Serverless PostgreSQL
Authentication: Better Auth with JWT
API: RESTful endpoints, secured with JWT

## Development Workflow

Follow the development workflow: Read spec → Plan → Break into tasks → Implement via Claude Code → Test & iterate.
Use `@specs` references in CLAUDE.md files to locate specifications for frontend, backend, API, and database tasks.
Any change in spec must update CLAUDE.md instructions accordingly.

## Governance

All implementation must strictly follow specifications in `/specs`. No manual coding allowed; all coding tasks must be executed through Claude Code.
Maintain clean code, modular structure, and proper separation of concerns between frontend and backend.
Include unit and integration tests where applicable to validate all functional requirements.
Security: All endpoints require JWT token, and user data must be isolated per authenticated user.
Project folder structure must follow the specified format.
Follow the development workflow: Read spec → Plan → Break into tasks → Implement via Claude Code → Test & iterate.
Any change in spec must update CLAUDE.md instructions accordingly.
Deliverables include fully working frontend, backend, database connection, and integration with authentication.

**Version**: 1.0.0 | **Ratified**: 2025-12-31 | **Last Amended**: 2025-12-31

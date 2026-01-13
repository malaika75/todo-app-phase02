# Data Model: Todo Full-Stack Web Application

## Entities

### User
- **id**: UUID (Primary Key)
- **email**: String (Unique, Required, 1-255 chars)
- **password_hash**: String (Required)
- **created_at**: DateTime (Default: now)
- **updated_at**: DateTime (Default: now, Auto-update)
- **is_active**: Boolean (Default: true)

**Relationships**:
- One-to-Many: User → Task

**Validation**:
- Email must be valid email format
- Password hash must exist for active users

### Task
- **id**: UUID (Primary Key)
- **title**: String (Required, 1-200 chars)
- **description**: String (Optional, max 1000 chars)
- **is_completed**: Boolean (Default: false)
- **created_at**: DateTime (Default: now)
- **updated_at**: DateTime (Default: now, Auto-update)
- **user_id**: UUID (Foreign Key to User)

**Relationships**:
- Many-to-One: Task → User

**Validation**:
- Title must be between 1-200 characters
- Description must be up to 1000 characters if provided
- User_id must reference an existing active user

### Authentication Token
- **token**: String (Primary Key, JWT)
- **user_id**: UUID (Foreign Key to User)
- **expires_at**: DateTime (Required)
- **created_at**: DateTime (Default: now)

**Relationships**:
- Many-to-One: Auth Token → User

**Validation**:
- Token must be a valid JWT
- Expiration date must be in the future
- User_id must reference an existing active user
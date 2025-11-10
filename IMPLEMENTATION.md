# Backend Implementation Guide

This document explains how the SmartRent FastAPI backend was implemented step by step.

## Table of Contents
1. [Project Structure Setup](#1-project-structure-setup)
2. [Core Configuration](#2-core-configuration)
3. [Database Models](#3-database-models)
4. [Authentication System](#4-authentication-system)
5. [Property Management](#5-property-management)
6. [Chat Metadata System](#6-chat-metadata-system)
7. [Database Migrations](#7-database-migrations)
8. [Docker Setup](#8-docker-setup)
9. [Documentation](#9-documentation)

---

## 1. Project Structure Setup

### Step 1.1: Create Directory Structure
Created the Clean Architecture structure following the specification:

```
backend/
├── app/
│   ├── api/
│   │   ├── auth/
│   │   ├── properties/
│   │   ├── chats/
│   │   └── dependencies.py
│   ├── core/
│   │   ├── config.py
│   │   ├── security.py
│   │   └── database.py
│   ├── models/
│   ├── services/
│   └── main.py
├── alembic/
│   └── versions/
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

### Step 1.2: Initialize Python Package Structure
Created `__init__.py` files in all packages to make them importable Python modules.

---

## 2. Core Configuration

### Step 2.1: Settings Configuration (`app/core/config.py`)
- Used `pydantic-settings` for environment variable management
- Defined settings for:
  - Database connection (PostgreSQL URL)
  - JWT configuration (secret key, algorithm, expiration)
  - Storage configuration (local/S3 support)
  - API prefix and project name
- Settings load from `.env` file automatically

### Step 2.2: Database Connection (`app/core/database.py`)
- Created SQLAlchemy engine with connection pooling
- Set up `SessionLocal` for database sessions
- Implemented `get_db()` dependency for FastAPI dependency injection
- Used declarative base for models

### Step 2.3: Security Module (`app/core/security.py`)
- Implemented password hashing using `passlib` with bcrypt
- Created JWT token generation with expiration
- Implemented JWT token decoding and validation
- Functions:
  - `verify_password()`: Verify plain password against hash
  - `get_password_hash()`: Hash passwords securely
  - `create_access_token()`: Generate JWT tokens
  - `decode_access_token()`: Decode and validate tokens

---

## 3. Database Models

### Step 3.1: User Model (`app/models/user.py`)
- Fields: `id`, `name`, `email`, `password_hash`, `role`, `created_at`
- Email uniqueness and indexing
- Role field for "tenant" or "owner"
- Relationships:
  - `properties`: One-to-many with Property
  - `owned_chats`: Chats where user is owner
  - `tenant_chats`: Chats where user is tenant

### Step 3.2: Property Model (`app/models/property.py`)
- Fields: `id`, `title`, `description`, `type`, `price`, `city`, `locality`, `address`, `amenities`, `images`, `owner_id`, `created_at`
- Used PostgreSQL ARRAY type for `amenities` and `images`
- Foreign key to User (owner)
- Relationships:
  - `owner`: Many-to-one with User
  - `chats`: One-to-many with Chat

### Step 3.3: Chat Model (`app/models/chat.py`)
- Fields: `id`, `chat_room_id`, `property_id`, `owner_id`, `tenant_id`, `created_at`
- Unique `chat_room_id` for Firestore integration
- Foreign keys to Property, User (owner), User (tenant)
- Relationships to Property and Users

### Step 3.4: Model Exports (`app/models/__init__.py`)
- Imported all models to ensure Alembic can discover them
- This is crucial for migration autogeneration

---

## 4. Authentication System

### Step 4.1: Authentication Schemas (`app/api/auth/schemas.py`)
- `UserSignup`: Request schema for registration
- `UserLogin`: Request schema for login
- `Token`: Response schema with JWT token
- `UserResponse`: User data response (excludes password)

### Step 4.2: Authentication Routes (`app/api/auth/routes.py`)
- **POST `/api/auth/signup`**:
  - Validates email uniqueness
  - Validates role (tenant/owner)
  - Hashes password before storing
  - Creates user in database
  - Returns user data (without password)
  
- **POST `/api/auth/login`**:
  - Validates email and password
  - Verifies password hash
  - Generates JWT token with user ID
  - Returns token with expiration

### Step 4.3: Authentication Dependencies (`app/api/dependencies.py`)
- **OAuth2PasswordBearer**: FastAPI security scheme for JWT
- **`get_current_user()`**:
  - Extracts token from Authorization header
  - Decodes and validates JWT
  - Retrieves user from database
  - Raises 401 if invalid
  
- **`get_current_owner()`**:
  - Depends on `get_current_user()`
  - Validates user role is "owner"
  - Raises 403 if not owner

---

## 5. Property Management

### Step 5.1: Property Schemas (`app/api/properties/schemas.py`)
- `PropertyCreate`: Required fields for creation
- `PropertyUpdate`: Optional fields for updates
- `PropertyResponse`: Full property data with relationships
- `PropertyListResponse`: Paginated list with metadata

### Step 5.2: Property Routes (`app/api/properties/routes.py`)

**GET `/api/properties`** (Public):
- Accepts query parameters: `city`, `type`, `min_price`, `max_price`, `page`, `page_size`
- Implements filtering with SQLAlchemy queries
- Implements pagination with offset/limit
- Returns paginated response with total count

**GET `/api/properties/{id}`** (Public):
- Retrieves single property by ID
- Returns 404 if not found

**POST `/api/properties`** (Owner only):
- Requires authentication via `get_current_owner()`
- Validates property type (Rent/Sale)
- Sets `owner_id` from current user
- Creates property in database

**PUT `/api/properties/{id}`** (Owner only):
- Requires authentication and owner role
- Validates property ownership
- Updates only provided fields (partial update)
- Returns 403 if user doesn't own property

**DELETE `/api/properties/{id}`** (Owner only):
- Requires authentication and owner role
- Validates property ownership
- Deletes property (cascade deletes chats)
- Returns 204 No Content

---

## 6. Chat Metadata System

### Step 6.1: Chat Schemas (`app/api/chats/schemas.py`)
- `ChatInitiate`: Request with property_id
- `ChatResponse`: Full chat metadata

### Step 6.2: Chat Routes (`app/api/chats/routes.py`)

**GET `/api/chats`** (Authenticated):
- Requires authentication
- Returns all chats where user is owner or tenant
- Uses OR condition in SQLAlchemy query

**POST `/api/chats/initiate`** (Authenticated):
- Requires authentication
- Validates property exists
- Checks for existing chat between same property/tenant/owner
- Creates new chat with UUID `chat_room_id` if doesn't exist
- Returns existing chat if already present
- Links to Firestore via `chat_room_id`

---

## 7. Database Migrations

### Step 7.1: Alembic Configuration
- **`alembic.ini`**: Main Alembic configuration file
- **`alembic/env.py`**: Migration environment setup
  - Imports all models to ensure discovery
  - Configures database URL from settings
  - Sets up metadata for autogeneration
- **`alembic/script.py.mako`**: Migration template

### Step 7.2: Initial Migration
1. Created migration: `alembic revision --autogenerate -m "Initial migration"`
2. Alembic detected all tables: users, properties, chats
3. Applied migration: `alembic upgrade head`
4. Created all tables with indexes and foreign keys

### Step 7.3: Migration Integration
- Docker Compose runs migrations automatically on startup
- Command: `alembic upgrade head && uvicorn app.main:app ...`

---

## 8. Docker Setup

### Step 8.1: Dockerfile
- Base image: Python 3.11-slim
- Installed PostgreSQL client for health checks
- Copied requirements and installed dependencies
- Copied application code
- Created uploads directory
- Exposed port 8000
- CMD runs migrations then starts uvicorn

### Step 8.2: Docker Compose (`docker-compose.yml`)
- **PostgreSQL service**:
  - Image: postgres:15-alpine
  - Health check configured
  - Persistent volume for data
  - Port 5432 exposed
  
- **Backend service**:
  - Builds from Dockerfile
  - Waits for database health check
  - Runs migrations on startup
  - Hot reload enabled for development
  - Environment variables configured
  - Volume mounts for code and uploads

### Step 8.3: Docker Ignore (`.dockerignore`)
- Excludes unnecessary files from build context
- Reduces image size and build time

---

## 9. Documentation

### Step 9.1: README.md
- Project overview and features
- Quick start guide (Docker and manual)
- API endpoint documentation
- Environment variables reference
- Migration commands
- Development guidelines

### Step 9.2: Environment Example (`env.example`)
- All configuration variables documented
- Default values provided
- Comments for optional settings (S3)

### Step 9.3: Postman Collection
- Complete API collection with all endpoints
- Pre-configured variables (base_url, access_token)
- Auto-saves JWT token after login
- Example requests for all endpoints

### Step 9.4: FastAPI Auto-Documentation
- Swagger UI at `/docs`
- ReDoc at `/redoc`
- Auto-generated from code and schemas

---

## Implementation Details

### Security Considerations
1. **Password Security**: Bcrypt hashing with salt
2. **JWT Security**: HS256 algorithm with secret key
3. **Token Expiration**: Configurable expiration time
4. **Role-Based Access**: Enforced at route level
5. **Ownership Validation**: Users can only modify own resources

### Error Handling
- HTTP exceptions with proper status codes
- Descriptive error messages
- Validation errors from Pydantic
- Database constraint violations handled

### Database Design
- Foreign keys with proper relationships
- Cascade deletes where appropriate
- Indexes on frequently queried fields
- ARRAY types for PostgreSQL-specific features

### Code Organization
- Separation of concerns (routes, schemas, models)
- Dependency injection for database and auth
- Reusable dependencies for common patterns
- Type hints throughout for better IDE support

---

## Testing the Implementation

1. **Start Services**: `docker-compose up -d`
2. **Check Health**: `curl http://localhost:8001/health`
3. **View Docs**: Open http://localhost:8001/docs
4. **Test Auth**: Signup → Login → Get Token
5. **Test Properties**: Create → List → Update → Delete
6. **Test Chats**: Initiate → List chats

---

## Key Design Decisions

1. **Clean Architecture**: Separated concerns for maintainability
2. **JWT Authentication**: Stateless, scalable auth
3. **Role-Based Access**: Simple but effective authorization
4. **Pagination**: Prevents large result sets
5. **Filtering**: Flexible property search
6. **Chat Metadata Only**: Backend tracks metadata, Firestore handles messages
7. **Docker First**: Easy deployment and development setup

---

## Future Enhancements

Potential improvements:
- Image upload endpoint with S3 support
- Advanced search with full-text search
- Property favorites/bookmarks
- Email notifications
- Rate limiting
- Caching layer
- Unit and integration tests
- CI/CD pipeline

---

This implementation follows FastAPI best practices, Clean Architecture principles, and production-ready patterns.


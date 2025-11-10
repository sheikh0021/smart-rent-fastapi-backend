# SmartRent API

A production-ready FastAPI backend for a property rental and sale platform with JWT authentication, PostgreSQL database, and Docker support.

## Features

- 🔐 JWT-based authentication with role-based access control (tenant/owner)
- 🏠 Property management (CRUD operations)
- 💬 Chat metadata management (for Firestore integration)
- 🐘 PostgreSQL database with SQLAlchemy ORM
- 🔄 Alembic migrations
- 🐳 Docker and Docker Compose support
- 📝 Comprehensive API documentation (Swagger/OpenAPI)

## Tech Stack

- **Framework**: FastAPI
- **Database**: PostgreSQL
- **ORM**: SQLAlchemy
- **Migrations**: Alembic
- **Authentication**: JWT (python-jose)
- **Password Hashing**: bcrypt (passlib)

## Project Structure

```
backend/
├── app/
│   ├── api/
│   │   ├── auth/          # Authentication routes and schemas
│   │   ├── properties/    # Property routes and schemas
│   │   ├── chats/         # Chat routes and schemas
│   │   └── dependencies.py
│   ├── core/
│   │   ├── config.py      # Application configuration
│   │   ├── security.py    # JWT and password hashing
│   │   └── database.py     # Database connection
│   ├── models/            # SQLAlchemy models
│   └── main.py            # FastAPI application
├── alembic/               # Database migrations
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Quick Start

### Using Docker (Recommended)

1. **Clone the repository and navigate to the project directory**

2. **Create a `.env` file** (copy from `env.example`):
   ```bash
   cp env.example .env
   ```

3. **Start the services**:
   ```bash
   docker-compose up -d
   ```

4. **Access the API**:
   - API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs
   - Alternative Docs: http://localhost:8000/redoc

The database migrations will run automatically on startup.

### Manual Setup

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up PostgreSQL database**:
   ```bash
   createdb smartrent
   ```

3. **Configure environment variables**:
   ```bash
   cp env.example .env
   # Edit .env with your database credentials
   ```

4. **Run migrations**:
   ```bash
   alembic upgrade head
   ```

5. **Start the server**:
   ```bash
   uvicorn app.main:app --reload
   ```

## Environment Variables

See `env.example` for all available configuration options:

- `DATABASE_URL`: PostgreSQL connection string
- `SECRET_KEY`: JWT secret key (use a strong random key in production)
- `ACCESS_TOKEN_EXPIRE_MINUTES`: JWT token expiration time
- `STORAGE_TYPE`: Storage type (`local` or `s3`)
- `UPLOAD_DIR`: Local upload directory (if using local storage)

## API Endpoints

### Authentication

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/auth/signup` | Register a new user | No |
| POST | `/api/auth/login` | Login and get JWT token | No |

### Properties

| Method | Endpoint | Description | Auth Required | Role Required |
|--------|----------|-------------|---------------|---------------|
| GET | `/api/properties` | Get all properties (with filters) | No | - |
| GET | `/api/properties/{id}` | Get single property | No | - |
| POST | `/api/properties` | Create property | Yes | Owner |
| PUT | `/api/properties/{id}` | Update property | Yes | Owner |
| DELETE | `/api/properties/{id}` | Delete property | Yes | Owner |

**Query Parameters for GET `/api/properties`**:
- `city`: Filter by city (partial match)
- `type`: Filter by type (`Rent` or `Sale`)
- `min_price`: Minimum price
- `max_price`: Maximum price
- `page`: Page number (default: 1)
- `page_size`: Items per page (default: 10, max: 100)

### Chats

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/chats` | Get all chat sessions for user | Yes |
| POST | `/api/chats/initiate` | Initiate a new chat | Yes |

## Authentication

All protected endpoints require a JWT token in the Authorization header:

```
Authorization: Bearer <your-jwt-token>
```

To get a token:
1. Register a user via `/api/auth/signup`
2. Login via `/api/auth/login` to receive a JWT token

## Database Migrations

### Create a new migration:
```bash
alembic revision --autogenerate -m "description"
```

### Apply migrations:
```bash
alembic upgrade head
```

### Rollback migration:
```bash
alembic downgrade -1
```

### View migration history:
```bash
alembic history
```

## Development

### Running Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests
pytest
```

### Code Formatting

```bash
# Install formatter
pip install black

# Format code
black app/
```

## Production Deployment

1. **Set strong SECRET_KEY** in `.env`
2. **Configure proper CORS origins** in `app/main.py`
3. **Use environment-specific database URLs**
4. **Set up proper logging**
5. **Use a production WSGI server** (e.g., Gunicorn with Uvicorn workers)

Example with Gunicorn:
```bash
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## API Documentation

Once the server is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Postman Collection

Import the `SmartRent_API.postman_collection.json` file into Postman to test all endpoints.

## Implementation Guide

For a detailed step-by-step explanation of how this backend was implemented, see [IMPLEMENTATION.md](./IMPLEMENTATION.md).

## License

MIT


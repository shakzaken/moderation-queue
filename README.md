# ModQueue - Content Moderation System

## Overview

ModQueue is a distributed content moderation system built with microservices architecture. The application allows users to create posts and comments, which are automatically queued for moderation. When a comment is created, it's published to a Kafka message queue with a `PENDING` status. A background worker service consumes these messages and processes them asynchronously, updating the comment status to `APPROVED` in MongoDB. The system features JWT-based authentication, RESTful API endpoints for managing posts and comments, and a scalable event-driven architecture for handling moderation workflows.

## Technologies Used

- **FastAPI** - Modern, high-performance async web framework for building the REST API
- **MongoDB** - NoSQL database for storing posts, comments, and user data
- **Motor** - Async MongoDB driver for Python, enabling non-blocking database operations
- **Apache Kafka** - Distributed event streaming platform for message queuing
- **aiokafka** - Async Kafka client for Python, used for producing and consuming messages
- **Pydantic** - Data validation and settings management using Python type annotations
- **JWT (python-jose)** - JSON Web Tokens for secure user authentication and authorization
- **Passlib + Bcrypt** - Password hashing library for secure credential storage
- **asyncio** - Python's built-in library for writing concurrent code using async/await syntax

## REST API Endpoints

### Authentication Endpoints (`/auth`)

| Method | Endpoint | Description | Authentication Required |
|--------|----------|-------------|------------------------|
| POST | `/auth/register` | Register a new user account | No |
| POST | `/auth/login` | Login and receive JWT access token | No |
| POST | `/auth/me` | Get current authenticated user details | Yes |

### Posts Endpoints (`/posts`)

| Method | Endpoint | Description | Authentication Required |
|--------|----------|-------------|------------------------|
| GET | `/posts/` | Get all posts | No |
| GET | `/posts/{post_id}` | Get a specific post by ID | No |
| POST | `/posts/` | Create a new post | Yes |
| PUT | `/posts/{post_id}` | Update an existing post | No |
| DELETE | `/posts/{post_id}` | Delete a post | No |

### Comments Endpoints

| Method | Endpoint | Description | Authentication Required |
|--------|----------|-------------|------------------------|
| POST | `/posts/{post_id}/comments` | Add a comment to a post | Yes |
| GET | `/posts/{post_id}/comments` | Get all comments for a post | No |
| GET | `/comments/{comment_id}` | Get a specific comment by ID | No |
| DELETE | `/comments/{comment_id}` | Delete a comment | Yes |

**Authentication**: Include JWT token in the `Authorization` header as `Bearer <token>` for protected endpoints.

## Worker Service

The worker service is a background process that handles asynchronous comment moderation:

- **Consumer**: Listens to the `comment.created` Kafka topic for new comment events
- **Concurrency Control**: Processes up to 100 messages concurrently using asyncio semaphores
- **Validation**: Validates incoming messages using Pydantic models with MongoDB ObjectId validation
- **Processing Logic**: 
  - Reads comments with `PENDING` status from Kafka
  - Automatically approves comments by updating their status to `APPROVED` in MongoDB
  - Logs all operations with full context (topic, partition, offset)
- **Error Handling**: 
  - Comprehensive exception handling with detailed logging
  - Graceful shutdown with pending task completion
  - Retries and error recovery for transient failures
- **MongoDB Integration**: Uses Motor async driver for non-blocking database updates

The worker runs independently of the API service, enabling horizontal scaling and fault isolation.

## How to Run

### Prerequisites

- Python 3.13+ (or 3.10+)
- MongoDB running on `localhost:27017`
- Apache Kafka running on `localhost:9092`

### Installation

1. **Clone the repository**
   ```bash
   cd /Users/yakir/projects/python/fastapi/ModQueue
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On macOS/Linux
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

### Running the Services

#### 1. Start the FastAPI Application

```bash
# From the project root directory
uvicorn posts_api.main:app --reload --app-dir src --port 8000
```

The API will be available at `http://localhost:8000`

**API Documentation**: Visit `http://localhost:8000/docs` for interactive Swagger UI documentation

#### 2. Start the Worker Service

In a separate terminal:

```bash
# From the project root directory
cd src
python -m posts_worker.worker
```

The worker will start consuming messages from Kafka and processing comment moderation.

### Running with PyCharm

**FastAPI Application:**
1. Create a new Python run configuration
2. Set script path to: `uvicorn`
3. Set parameters to: `posts_api.main:app --reload --app-dir src --port 8000`
4. Set working directory to project root
5. Select your virtual environment interpreter

**Worker Service:**
1. Create a new Python run configuration
2. Set script path to: `src/posts_worker/worker.py`
3. Set working directory to project root
4. Select your virtual environment interpreter

### Environment Configuration

The application uses the following default configurations (modify in source files as needed):

- **MongoDB**: `mongodb://localhost:27017` (database: `modqueue`)
- **Kafka**: `localhost:9092` (topic: `comment.created`)
- **JWT**: Secret key and algorithm configured in auth service

### Testing the Application

1. **Register a user**:
   ```bash
   curl -X POST http://localhost:8000/auth/register \
     -H "Content-Type: application/json" \
     -d '{"email": "user@example.com", "password": "password123", "name": "Test User"}'
   ```

2. **Login to get token**:
   ```bash
   curl -X POST http://localhost:8000/auth/login \
     -H "Content-Type: application/json" \
     -d '{"email": "user@example.com", "password": "password123"}'
   ```

3. **Create a post** (use token from login):
   ```bash
   curl -X POST http://localhost:8000/posts/ \
     -H "Authorization: Bearer <your-token>" \
     -H "Content-Type: application/json" \
     -d '{"title": "My Post", "content": "Post content"}'
   ```

4. **Add a comment** (triggers worker processing):
   ```bash
   curl -X POST http://localhost:8000/posts/{post_id}/comments \
     -H "Authorization: Bearer <your-token>" \
     -H "Content-Type: application/json" \
     -d '{"content": "Great post!", "status": "PENDING"}'
   ```

The worker will automatically process the comment and update its status to `APPROVED`.

## Project Structure

```
ModQueue/
├── src/
│   ├── posts_api/          # FastAPI application
│   │   ├── routers/        # API endpoints
│   │   ├── services/       # Business logic
│   │   ├── repositories/   # Database operations
│   │   ├── models/         # Pydantic models
│   │   ├── deps/           # Dependency injection
│   │   ├── db/             # Database configuration
│   │   └── main.py         # Application entry point
│   ├── posts_worker/       # Background worker service
│   │   ├── worker.py       # Worker entry point
│   │   ├── comments_consumer.py  # Kafka consumer
│   │   └── mongo_service.py      # MongoDB operations
│   └── common/             # Shared models and utilities
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## License

This project is for educational purposes.


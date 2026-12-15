# Social Media API

A RESTful backend for a social media application built with Django REST Framework. The project provides core social
media functionality, including user authentication, profiles, posts, comments, likes, and social connections.

It also includes asynchronous email processing, JWT authentication, automated tests, and support for S3-compatible
object storage.

## Features

### User Authentication

- Custom email-based user model.
- User registration and login.
- JWT authentication and token refresh.
- Email verification and resend verification.
- Password reset functionality.
- Current user profile management.

### User Profiles

- Create, retrieve, update, and list profiles.
- Avatar upload.
- Follow and unfollow users.
- List followers and following.
- Search and filtering support.

### Posts

- Create, retrieve, update, and delete posts.
- Upload post images.
- List posts with filtering and pagination.
- Retrieve personal posts.
- Retrieve liked posts.
- Like and unlike posts.
- Post tagging support.

### Comments

- Create, retrieve, update, and delete comments.
- List comments for posts.
- Filtering and cursor pagination.

### API Documentation

- OpenAPI schema generation.
- Swagger UI.
- ReDoc.

## Tech Stack

| Technology              | Purpose                           |
|-------------------------|-----------------------------------|
| Python 3.14             | Programming language              |
| Django 6                | Backend framework                 |
| Django REST Framework   | REST API development              |
| Simple JWT              | JWT authentication                |
| PostgreSQL              | Relational database               |
| Redis                   | Message broker and result backend |
| Celery                  | Asynchronous background tasks     |
| django-filter           | API filtering                     |
| drf-spectacular         | OpenAPI documentation             |
| django-storages         | S3-compatible media storage       |
| Docker / Docker Compose | Containerization                  |

## Technical Highlights

- Custom user model with email-based authentication.
- JWT authentication with custom token validation.
- Email verification and password recovery workflows.
- Asynchronous email delivery using Celery and Redis.
- Transaction-aware background task execution.
- Object-level permissions for user-owned resources.
- PostgreSQL database with Django ORM.
- S3-compatible storage for uploaded media.
- Search, filtering, and pagination for API endpoints.
- Automated tests covering application functionality.
- OpenAPI documentation using drf-spectacular.

## Database Schema

The following diagram illustrates the database structure, including the main application tables and their relationships.

![Database Schema](docs/schema-diagram.png)

## Project Structure

```text
.
├── config/          # Django project configuration
├── user/            # Authentication and user account management
├── user_profile/    # User profiles and follow functionality
├── post/            # Posts, tags, images, and likes
├── comment/         # Comment functionality
├── like/            # Like models and serializers
├── shared/          # Shared permissions, pagination, and utilities
├── manage.py
├── Dockerfile
├── docker-compose.yml
├── Pipfile
├── Pipfile.lock
└── .env.sample
```

## Getting Started

### Prerequisites

Make sure you have installed:

- Docker
- Docker Compose

### 1. Clone the repository

```bash
git clone https://github.com/Kuper18/social-media-api.git
cd social-media-api
```

### 2. Configure environment variables

Create your environment file from the provided example:

```bash
cp .env.sample .env
```

Update the variables in `.env` according to your environment.

### 3. Build and start the application

```bash
docker compose up -d
```

The API container automatically applies database migrations before starting the Django development server.

### 4. Create a superuser

```bash
docker compose exec api python manage.py createsuperuser
```

## Development Tools

The project includes additional tools to simplify local development and debugging.

| Tool         | URL                                    | Description                   |
|--------------|----------------------------------------|-------------------------------|
| Django API   | http://localhost:8000/                 | Backend API                   |
| Django Admin | http://localhost:8000/admin/           | Django administration         |
| Adminer      | http://localhost:8080/                 | Database management interface |
| Mailpit      | http://localhost:8025/                 | Email testing interface       |
| Swagger UI   | http://localhost:8000/api/doc/swagger/ | Interactive API documentation |
| ReDoc        | http://localhost:8000/api/doc/redoc/   | API documentation             |

### Adminer

Adminer provides a lightweight web interface for managing the PostgreSQL database.

To connect to the database, use the following configuration:

| Field    | Value                           |
|----------|---------------------------------|
| System   | PostgreSQL                      |
| Server   | `db`                            |
| Username | `POSTGRES_USER` from `.env`     |
| Password | `POSTGRES_PASSWORD` from `.env` |
| Database | `POSTGRES_DB` from `.env`       |

Open [http://localhost:8080/](http://localhost:8080/) to access Adminer.

### Mailpit

Mailpit is used to capture outgoing emails during development instead of delivering them to real email addresses.

- Web UI: [http://localhost:8025/](http://localhost:8025/)
- SMTP host (Docker network): `mailpit`
- SMTP port (Docker network): `1025`

## Environment Variables

The application uses environment variables for configuration.

Copy `.env.sample` to `.env` and configure the required values.

Main environment variable groups:

| Group          | Variables                                                                                      |
|----------------|------------------------------------------------------------------------------------------------|
| Database       | `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_PORT`          |
| Redis / Celery | `REDIS_HOST`, `REDIS_PORT`, `REDIS_PASSWORD`                                                   |
| Application    | `APP_ENV`, `SECRET_KEY`, `FRONTEND_URL`                                                        |
| JWT            | `JWT_ACCESS_TOKEN_LIFETIME`, `JWT_REFRESH_TOKEN_LIFETIME`                                      |
| Email          | `DEFAULT_FROM_EMAIL`, `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_USE_TLS`, `EMAIL_USE_SSL`             |
| Object Storage | `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_STORAGE_BUCKET_NAME`, `AWS_S3_ENDPOINT_URL` |

See `.env.sample` for the complete list of configuration variables.

## API Overview

Base API endpoints:

| Method      | Endpoint                                      | Description                     |
|-------------|-----------------------------------------------|---------------------------------|
| POST        | `/api/users/register/`                        | Register a new user             |
| POST        | `/api/users/login/`                           | Obtain JWT tokens               |
| POST        | `/api/users/token-refresh/`                   | Refresh access token            |
| GET / PATCH | `/api/users/me/`                              | Retrieve or update current user |
| POST        | `/api/users/resend-verification/`             | Resend verification email       |
| POST        | `/api/users/forgot-password/`                 | Request password reset          |
| POST        | `/api/users/reset-password/<uidb64>/<token>/` | Reset password                  |
| POST        | `/api/users/verify/<uuid>/`                   | Verify email address            |

Additional API resources:

- `/api/profiles/` - User profiles and social connections.
- `/api/posts/` - Posts and related functionality.
- `/api/comments/` - Post comments.
- `/api/tags/` - Post tags.
- `/admin/` - Django administration.

Exact request and response formats are available in the interactive API documentation.

## API Documentation

API documentation is available in development mode:

- OpenAPI Schema: `/api/doc/`
- Swagger UI: `/api/doc/swagger/`
- ReDoc: `/api/doc/redoc/`

## Running Tests

The project includes automated tests covering the main application functionality:

- User authentication and registration.
- User profiles and avatar uploads.
- Posts and post images.
- Likes and comments.
- Followers and following functionality.

Run the test suite using:

```bash
docker compose exec api python manage.py test
```
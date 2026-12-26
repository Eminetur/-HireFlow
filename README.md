
# HireFlow

### Smart Recruitment & Applicant Tracking System

HireFlow is a recruitment and applicant tracking platform designed to streamline hiring operations. It provides a centralized workspace for managing job openings, candidates, applications, interviews, evaluations, and recruitment analytics.

The project is developed as a full-stack software engineering portfolio project, with a modern Vue.js frontend and a Python-based REST API.

## Features

### Recruitment Management
- Recruitment dashboard and analytics
- Job posting and department management
- Candidate profiles and CV management
- Application tracking and status history
- Interview scheduling and management
- Candidate evaluations and scoring

### Team & Administration
- Team member management
- Role-based access control
- Company-scoped data access
- Notifications and unread notification tracking
- Audit logs for important operations

### Reporting
- Recruitment statistics
- Application and hiring reports
- CSV report export

## Technology Stack

### Frontend
- Vue 3
- TypeScript
- Vite
- Vuestic UI
- Pinia
- Vue Router
- Tailwind CSS

### Backend
- Python 3.12
- FastAPI
- SQLAlchemy
- PostgreSQL
- Alembic
- Redis
- Celery
- JWT authentication
- Argon2 password hashing

### Testing & Infrastructure
- Pytest
- Playwright
- Docker
- Docker Compose

## Project Architecture

```text
HireFlow/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── tasks/
│   ├── alembic/
│   └── tests/
├── e2e/
│   └── tests/
├── src/
│   ├── components/
│   ├── pages/
│   ├── router/
│   └── stores/
└── docker-compose.yml
```

## Getting Started

### Requirements

- Node.js 20+
- Yarn 4
- Python 3.12+
- Docker Desktop
- Docker Compose

### 1. Clone the Repository

```bash
git clone https://github.com/Eminetur/-HireFlow.git
cd -HireFlow
```

### 2. Install Frontend Dependencies

```bash
corepack yarn install
```

### 3. Start the Backend Infrastructure

Create your local environment file:

```bash
cp backend/.env.example backend/.env
```

Start the backend services:

```bash
docker compose up -d --build
```

This starts the API, PostgreSQL, Redis, and Celery worker.

### 4. Start the Frontend

```bash
corepack yarn dev
```

### 5. API Documentation

Once the backend is running, interactive API documentation is available at:

- Swagger UI: http://localhost:8010/docs
- ReDoc: http://localhost:8010/redoc

## Running Backend Tests

```bash
cd backend
source .venv/bin/activate
pytest -q
```

The backend test suite currently contains **37 passing tests**.

## Development Highlights

- RESTful API architecture
- Database migrations with Alembic
- Role-based authorization
- Company-level data isolation
- Secure password hashing
- JWT-based authentication
- Application status history tracking
- Audit logging
- Background notification tasks with Celery
- Redis-backed task infrastructure
- Automated backend and frontend E2E testing

## Project Status

The frontend interface and backend API have been developed as part of this portfolio project.

The backend includes recruitment management endpoints, authentication, authorization, database models, notifications, audit logging, and automated tests.

The project is intended for demonstration and portfolio purposes, not production deployment.

## License

Personal software engineering portfolio project.
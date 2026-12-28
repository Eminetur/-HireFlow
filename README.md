# HireFlow

### Smart Recruitment & Applicant Tracking System

HireFlow is a full-stack recruitment management platform designed to streamline the hiring process. It provides a centralized workspace for managing job openings, candidates, applications, interviews, evaluations, teams, and recruitment analytics.

Built with **Vue 3, TypeScript, FastAPI, and PostgreSQL**, HireFlow demonstrates a modern full-stack architecture with role-based access control, company-scoped data management, automated testing, and background task processing.

## Screenshots

### Dashboard

![HireFlow Dashboard](docs/screenshots/dashboard.png)

### Recruitment Management

| Job Openings | Candidates |
|---|---|
| ![Job Openings](docs/screenshots/jobs.png) | ![Candidates](docs/screenshots/candidates.png) |

| Applications | Interviews |
|---|---|
| ![Applications](docs/screenshots/applications.png) | ![Interviews](docs/screenshots/interviews.png) |

| Evaluations | Departments |
|---|---|
| ![Evaluations](docs/screenshots/evaluations.png) | ![Departments](docs/screenshots/departments.png) |

### Team & Administration

| Team Management | Settings |
|---|---|
| ![Team Management](docs/screenshots/team.png) | ![Settings](docs/screenshots/settings.png) |

### Recruitment Analytics

![Recruitment Reports](docs/screenshots/reports.png)

## Features

### Recruitment Management

- Recruitment dashboard and analytics
- Job posting and department management
- Candidate profile management
- Application tracking and status history
- Interview scheduling and management
- Candidate evaluations and scoring

### Team & Administration

- Team member management
- Role-based access control
- Company-scoped data isolation
- Authentication and authorization
- Notifications and unread notification tracking
- Audit logging for important operations

### Reporting

- Recruitment statistics
- Application and hiring reports
- CSV report export

### Security & Infrastructure

- JWT-based authentication
- Argon2 password hashing
- Protected API endpoints
- Database migrations with Alembic
- Redis-backed background task infrastructure
- Celery worker integration

## Technology Stack

### Frontend

- Vue 3
- TypeScript
- Vite
- Vuestic UI
- Pinia
- Vue Router
- Tailwind CSS
- Vue I18n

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
│   ├── scripts/
│   └── tests/
├── docs/
│   └── screenshots/
├── e2e/
│   ├── tests/
│   └── fixtures.ts
├── src/
│   ├── components/
│   ├── pages/
│   ├── router/
│   ├── services/
│   └── stores/
└── docker-compose.yml
```

## Getting Started

### Prerequisites

- Node.js 20+
- Yarn 4
- Docker Desktop
- Docker Compose

### 1. Clone the repository

```bash
git clone https://github.com/Eminetur/-HireFlow.git
cd ./-HireFlow
```

### 2. Install frontend dependencies

```bash
corepack yarn install
```

### 3. Configure environment variables

```bash
cp backend/.env.example backend/.env
```

Review the environment variables in `backend/.env` and configure values required by your local setup.

### 4. Start backend services

```bash
docker compose up -d --build
```

This starts the API, PostgreSQL, Redis, and Celery worker.

### 5. Start the frontend

Run this command from the project root in a separate terminal:

```bash
corepack yarn dev
```

Frontend: http://localhost:5173

### 6. API Documentation

- Swagger UI: http://localhost:8010/docs
- ReDoc: http://localhost:8010/redoc
- Health Check: http://localhost:8010/api/v1/health

## Testing

### Backend Tests

Run the backend test suite inside the API container:

```bash
docker compose exec api pytest -q
```

**Latest verified result: 37 passed.**

### End-to-End Tests

HireFlow uses Playwright for browser-based testing across multiple browsers and viewport sizes.

Configure your test account credentials:

```bash
export E2E_EMAIL="your-test-account@example.com"
export E2E_PASSWORD="your-test-password"
```

Run the tests from the project root:

```bash
cd e2e
npx playwright test --workers=1 --reporter=list
```

**Latest verified result: 245 passed.**

Coverage includes recruitment workflows, CRUD operations, team administration, reports and CSV exports, navigation, and responsive layouts.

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

HireFlow is a full-stack software engineering portfolio project. Its frontend interface, backend API, database infrastructure, and automated test suites have been implemented.

The project is intended for demonstration and portfolio purposes, not production deployment.

## License

Personal software engineering portfolio project.
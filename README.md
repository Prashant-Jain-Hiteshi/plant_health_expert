# Plant Health Management System - Backend

FastAPI backend for Plant Health Management System with multi-tenant SaaS architecture.

## Features
- Multi-tenant architecture with tenant isolation
- Super Admin and Admin role-based access
- JWT authentication
- PostgreSQL database with SQLAlchemy ORM
- Repository pattern
- Swagger/OpenAPI documentation

## Setup

1. Create virtual environment:
```bash
python -m venv venv
venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment:
```bash
copy .env.example .env
```
Edit `.env` with your PostgreSQL credentials and server settings (HOST, PORT).

4. Run migrations:
```bash
alembic upgrade head
```

5. Start server:
```bash
python run.py
```

The server will run on the HOST and PORT specified in your `.env` file.

API Documentation: http://localhost:8000/docs (or your configured port)

## Tech Stack
- FastAPI
- PostgreSQL
- SQLAlchemy
- Pydantic
- JWT Authentication
- Alembic (Migrations)

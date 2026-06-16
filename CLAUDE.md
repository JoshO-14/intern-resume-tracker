# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Purpose

The Internship Tracker & Resume Bullet Generator is a FullStack app that helps students document internships and technical projects over time. Users create organized folders for each experience, add daily or weekly progress entries, and store their work history in a database. The application uses AI to generate follow-up questions, analyze and summarize collected information, and produce professional resume bullet points for resumes, college applications, interviews, and portfolio discussions.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React + TypeScript |
| Backend | FastAPI (Python) |
| Database | PostgreSQL |
| AI | Claude API (question generation, summarization, resume bullets) |

This stack supports CRUD operations, authentication, database management, and AI integration while remaining learnable. Code should be written in a way that is both educational and production-quality.

## Conventions to Follow
- Use TypeScript on the frontend and Python type hints on the backend.
- Prefer small, focused functions with clear responsibilities.
- Keep frontend and backend concerns separated.
- Follow REST API conventions for backend endpoints.
- Use reusable React components whenever possible.
- Store configuration values and API keys in environment variables.
- Use descriptive variable and function names.
- Write code that is readable and beginner-friendly.
- Implement proper error handling and user feedback messages.
- Keep the project structure organized and scalable.

## Conventions NOT to Follow
- Do not add new dependencies without explaining why they are needed.
- Do not hardcode API keys, passwords, or sensitive information.
- Do not remove existing functionality without approval.
- Do not create overly complex architectures or patterns for simple features.
- Do not modify database schemas without explaining the changes.
- Do not generate placeholder functionality and present it as complete.
- Do not ignore TypeScript or Python type errors.
- Do not make breaking changes to existing APIs without updating all affected code.
- Do not skip verification or testing steps when implementing features.

## Commands

**Frontend (React + TypeScript)**
```bash
cd frontend
npm install          # install dependencies
npm run dev          # start dev server (http://localhost:5173)
npm run build        # production build (type-checks first)
npm run lint         # lint
```

**Backend (FastAPI)**
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS/Linux
pip install -r requirements.txt
uvicorn main:app --reload       # start dev server (http://localhost:8000)
# API docs at http://localhost:8000/docs
pytest                          # run all tests
pytest tests/test_foo.py        # run a single test file
```

Both servers must be running for the frontend to connect to the backend.

## Architecture

Three main layers:

- **Frontend (React/TS)** - Folder-based UI for organizing experiences. Each experience folder holds progress entries. Surfaces AI-generated follow-up questions and displays generated resume bullets.
- **Backend (FastAPI/Python)** - REST API for CRUD on experiences and entries. Calls the Claude API to generate questions, summaries, and resume bullets. Manages auth and talks to PostgreSQL via an ORM (e.g., SQLAlchemy or Tortoise).
- **Database (PostgreSQL)** - Stores users, experience folders, progress entries, and generated outputs.

**AI flow:** progress entries -> Claude API prompt -> follow-up questions / summary / resume bullets stored back in the DB and returned to the frontend.
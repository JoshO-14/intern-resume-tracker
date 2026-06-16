## Task 1 — Local Project Setup

- Brief: Scaffold React + TypeScript frontend (Vite) and FastAPI backend, connect with a health-check endpoint, verify both run locally.

- What Claude proposed: Scaffold frontend via `npm create vite@latest` with react-ts template; add Vite /api proxy to backend. Create backend manually with `main.py` (FastAPI + CORS), `app/routers/health.py` (GET /api/health), and `requirements.txt` (fastapi, uvicorn, python-dotenv). App.tsx fetches /api/health and displays the status.
- What I changed before approving: I told Claude to add what it proposed to this log, and refactor the brief
- Verification: Activated the venv, and ran the terminal commands to see the application run.
- One thing I learned: Planning the scaffold of your code is essential so that you are aware of what you are building.

## Task 2 — User Authentication
- Brief: Register, login, logout, session management. All user data scoped to authenticated user.

- What Claude proposed: JWT in httpOnly cookie (XSS-safe). SQLAlchemy + SQLite for local dev (swappable to PostgreSQL via DATABASE_URL). Alembic for migrations. Backend: User model, bcrypt password hashing, python-jose JWT, four auth endpoints. Frontend: AuthContext (React Context), ProtectedRoute, LoginPage, RegisterPage, react-router-dom routing.
- What I changed before approving: Making sure password creation does not produce errors in terms of character length
- Verification: Setting up an account and logging in after signing out is ensured
- One thing I learned: JWT is an access pass for going through a the website, and it ensures your access is real. Alembic is a version history and database change applicator.

## Task 3 — Database Integration

- Brief: Create and connect a PostgreSQL database to store users, folders, and entries. Keep the schema simple and normalized. Associate all records with authenticated users. Data must persist after application restarts.

- What Claude proposed: Two new SQLAlchemy models — `Folder` (the primary organizational unit for an experience) and `Entry` (a progress log within a folder). Both linked to the authenticated user via `user_id`. Full CRUD endpoints for each: `POST/GET/PATCH/DELETE /api/folders` and `POST/GET/PATCH/DELETE /api/folders/{folder_id}/entries`. Added `psycopg2-binary` as the PostgreSQL driver. Fixed the empty Alembic migration for `users`, then auto-generated a second migration for `folders` and `entries`. Updated `.env.example` to use PostgreSQL as the primary database URL.
- What I changed before approving: Clarified that Folder is the sole organizational unit (not a separate "projects" layer), and corrected the plan's phrasing to describe the task as completing the integration rather than switching databases.
- Verification: Ran the backend for API calls and ensured that creating an entry and folder is saved after application is closed
- One thing I learned: API calling

## Task 4 — Project Folder Organization

- Brief: Allow users to create folders for internships, projects, and extracurricular activities. Folders must belong to a specific user. Folder names should be editable. Keep the interface simple.

- What Claude proposed: Since the backend (Folder model + CRUD API) was already built in Task 3, this task was entirely frontend. Created `src/types/folder.ts` (TypeScript interface mirroring the backend schema), `src/pages/HomePage.tsx` (folder dashboard with create form, inline rename, and delete), and updated `App.tsx` to import `HomePage` from its own file instead of defining it inline. No new dependencies added.
- What I changed before approving: Since most of the functionality was created, I asked documentation.
- Verification: Create a test folder and deleted it to make sure the changes are reflected when restarting the application.
- One thing I learned: ...

## Task 5 — Activity Entry System

- Brief: Allow users to create daily or weekly entries within a selected folder. Entries must belong to a folder. Support text-based entry creation. Keep entry creation straightforward.

- What Claude proposed: Since the backend (Entry model + CRUD API) was already built in Task 3, this task was entirely frontend. Created `src/types/entry.ts` (TypeScript interface), `src/pages/FolderPage.tsx` (detail page with textarea entry form and reverse-chronological entry list), added a `/folders/:folderId` protected route to `App.tsx`, and made folder titles in `HomePage` clickable links that navigate to the folder page.
- What I changed before approving: [1-2 lines]
- Verification: Created a test entry, ensuring the entry included time posted and a delete feature.
- One thing I learned: ...

## Task 6 — User CRUD Operations

- Brief: Allow users to create, read, update, and delete entries. Users can only modify their own data. Changes should immediately update the UI.

- What Claude proposed: Added inline entry editing to `FolderPage.tsx` (Edit/Save/Cancel with a textarea pre-filled with existing content). Added an optional `date` field to entries (both backend model + schema + migration, and a date picker in the create and edit forms) so users can log delayed entries for a past date. Added `window.confirm()` dialogs before deleting entries and folders.
- What I changed before approving: Requested the date field for delayed entries and confirmation dialogs before deletions.
- Verification: Made sure editing date is reflected on the UI, making edits to task description works, and also key functionality works.
- One thing I learned: ...
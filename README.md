## Task Manager (FastAPI + React)

FastAPI backend with JWT auth, role-based access (user/admin), versioned APIs (`/api/v1`), and a React UI for login/register and task CRUD.

### Features
- User registration/login with hashed passwords (bcrypt).
- JWT auth; token returned on login/register.
- Role-based access: first registered user becomes `admin`; others default to `user`. Admin-only endpoint to view all tasks.
- CRUD for tasks (scoped to owner for non-admins).
- API docs via Swagger UI at `/docs` and ReDoc at `/redoc`.
- Postman collection included: `backend/postman_collection.json`.
- CORS enabled (default frontend origin `http://localhost:3000`).
- DB via SQLAlchemy; defaults to SQLite, configurable via `DATABASE_URL` (Postgres/MySQL/etc.).

### Backend setup
```bash
cd backend
python -m venv .venv
. .venv/Scripts/activate  # on Windows
pip install -r requirements.txt
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

Env vars:
- `DATABASE_URL` (optional, default `sqlite:///./data.db`)
- `SECRET_KEY` (set in production)
- `ACCESS_TOKEN_EXPIRE_MINUTES` (default 1440)
- `FRONTEND_ORIGIN` (default `http://localhost:3000`)

### Frontend setup
```bash
cd frontend
npm install
npm start
```
Optional: set `REACT_APP_API_URL` (default `http://localhost:8000/api/v1`).

### API quickstart
1) Register (first user becomes admin): `POST /api/v1/auth/register` with `{ "username": "alice", "password": "secret123" }`
2) Login: `POST /api/v1/auth/login` → get `access_token`.
3) Use `Authorization: Bearer <token>` for:
   - `GET /api/v1/tasks` (own tasks)
   - `POST /api/v1/tasks` with `{ "title": "task" }`
   - `PUT /api/v1/tasks/{id}` toggle title/completed
   - `DELETE /api/v1/tasks/{id}`
4) Admin only: `GET /api/v1/admin/tasks` lists all tasks.

### Scalability notes
- Stateless JWT auth; horizontal scaling by running multiple app instances behind a load balancer.
- Replace SQLite with a managed Postgres/MySQL via `DATABASE_URL`.
- Add caching (Redis) for heavy read endpoints; add rate limiting (e.g., slowapi/Redis).
- Containerize with Docker; deploy via Kubernetes/Helm or ECS. Use migrations (Alembic) for DB schema changes in production.

### Testing / linting
- FastAPI provides interactive validation at `/docs`.
- Example requests in `backend/postman_collection.json`.


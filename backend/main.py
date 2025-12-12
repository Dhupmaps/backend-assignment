import os
from typing import List

from fastapi import APIRouter, Depends, FastAPI, HTTPException, Response, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from . import auth, models, schemas
from .database import Base, engine, get_db

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Task Manager API", version="1.0.0")

frontend_origin = os.environ.get("FRONTEND_ORIGIN", "http://localhost:3000")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[frontend_origin, "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

api = APIRouter(prefix="/api/v1")


@app.get("/health", tags=["health"])
def health():
    return {"status": "ok"}


def _assign_role_on_register(db: Session, requested_role: str | None) -> str:
    user_count = db.query(models.User).count()
    if user_count == 0:
        return "admin"
    if requested_role == "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only an admin can create another admin")
    return "user"


@api.post("/auth/register", response_model=schemas.Token, tags=["auth"])
def register(user_in: schemas.UserCreate, db: Session = Depends(get_db)):
    existing = db.query(models.User).filter(models.User.username == user_in.username).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already taken")

    role = _assign_role_on_register(db, user_in.role)
    hashed_password = auth.get_password_hash(user_in.password)
    user = models.User(username=user_in.username, password_hash=hashed_password, role=role)
    db.add(user)
    db.commit()
    db.refresh(user)

    token = auth.create_access_token({"sub": user.username})
    return schemas.Token(access_token=token, role=user.role)


@api.post("/auth/login", response_model=schemas.Token, tags=["auth"])
def login(user_in: schemas.UserLogin, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.username == user_in.username).first()
    if not user or not auth.verify_password(user_in.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")

    token = auth.create_access_token({"sub": user.username})
    return schemas.Token(access_token=token, role=user.role)


@api.get("/tasks", response_model=List[schemas.Task], tags=["tasks"])
def list_tasks(current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    return db.query(models.Task).filter(models.Task.owner_id == current_user.id).order_by(models.Task.id.desc()).all()


@api.get("/admin/tasks", response_model=List[schemas.Task], tags=["admin"])
def list_all_tasks(admin: models.User = Depends(auth.require_admin), db: Session = Depends(get_db)):
    return db.query(models.Task).order_by(models.Task.id.desc()).all()


@api.post("/tasks", response_model=schemas.Task, status_code=status.HTTP_201_CREATED, tags=["tasks"])
def create_task(
    task_in: schemas.TaskCreate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db),
):
    task = models.Task(title=task_in.title, completed=task_in.completed, owner_id=current_user.id)
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@api.put("/tasks/{task_id}", response_model=schemas.Task, tags=["tasks"])
def update_task(
    task_id: int,
    task_in: schemas.TaskUpdate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db),
):
    task = db.query(models.Task).filter(models.Task.id == task_id, models.Task.owner_id == current_user.id).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    if task_in.title is not None:
        task.title = task_in.title
    if task_in.completed is not None:
        task.completed = task_in.completed

    db.commit()
    db.refresh(task)
    return task


@api.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["tasks"])
def delete_task(
    task_id: int,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db),
):
    task = db.query(models.Task).filter(models.Task.id == task_id, models.Task.owner_id == current_user.id).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    db.delete(task)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


app.include_router(api)


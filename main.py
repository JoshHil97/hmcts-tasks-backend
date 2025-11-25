from datetime import datetime
from enum import Enum

from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, field_validator
from sqlmodel import SQLModel, Field, Session, create_engine


# ---------- ENUM FOR STATUS ----------

class TaskStatus(str, Enum):
    todo = "todo"
    in_progress = "in_progress"
    done = "done"


# ---------- DATABASE MODEL (TABLE) ----------

class Task(SQLModel, table=True):
    """
    This represents the 'tasks' table in the database.
    """
    id: int | None = Field(default=None, primary_key=True)
    title: str = Field(index=True)
    description: str | None = None
    status: TaskStatus
    due_datetime: datetime
    created_at: datetime = Field(default_factory=datetime.utcnow)


# ---------- REQUEST / RESPONSE SCHEMAS ----------

class TaskCreate(BaseModel):
    """
    What the client sends us when creating a task.
    """
    title: str
    description: str | None = None
    status: TaskStatus
    due_datetime: datetime

    @field_validator("title")
    @classmethod
    def title_not_empty(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Title must not be empty")
        return value


class TaskRead(BaseModel):
    """
    What we send back to the client after creating a task.
    """
    id: int
    title: str
    description: str | None
    status: TaskStatus
    due_datetime: datetime
    created_at: datetime

    class Config:
        # allows us to pass a Task (database object) directly and have it converted
        from_attributes = True


# ---------- DATABASE SETUP ----------

DATABASE_URL = "sqlite:///./tasks.db"

# echo=True will log SQL queries in the console (can set to False if noisy)
engine = create_engine(DATABASE_URL, echo=True)


def create_db_and_tables() -> None:
    """
    Create database tables if they don't exist yet.
    """
    SQLModel.metadata.create_all(engine)


def get_session():
    """
    Dependency that provides a database session to our path operations.
    """
    with Session(engine) as session:
        yield session


# ---------- FASTAPI APP ----------

app = FastAPI(
    title="HMCTS Task API",
    description="Simple API for creating caseworker tasks.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    """
    This runs when the server starts.
    We create the database tables here.
    """
    create_db_and_tables()


# ---------- ROUTES ----------

@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/tasks", response_model=TaskRead, status_code=201)
def create_task(
    task: TaskCreate,
    session: Session = Depends(get_session),
):
    """
    Create a new task and save it to the database.
    """
    # Create a Task (DB model) from the incoming data
    db_task = Task(
        title=task.title,
        description=task.description,
        status=task.status,
        due_datetime=task.due_datetime,
    )

    # Add to the database
    session.add(db_task)
    session.commit()
    session.refresh(db_task)  # reload from DB so we get the generated id, created_at

    # FastAPI uses TaskRead to shape the response
    return db_task

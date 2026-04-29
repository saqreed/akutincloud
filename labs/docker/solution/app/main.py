import os
from contextlib import contextmanager
from typing import Iterator

import psycopg
from fastapi import FastAPI, HTTPException, Response, status
from pydantic import BaseModel, Field


DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://todo_user:todo_password@localhost:5432/todo_db",
)

app = FastAPI(title="Docker Lab Todo API")


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    description: str = Field(default="", max_length=500)
    priority: int = Field(default=1, ge=1, le=5)


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=500)
    priority: int | None = Field(default=None, ge=1, le=5)
    completed: bool | None = None


class Task(TaskCreate):
    id: int
    completed: bool


@contextmanager
def get_connection() -> Iterator[psycopg.Connection]:
    with psycopg.connect(DATABASE_URL) as connection:
        yield connection


def row_to_task(row: tuple) -> Task:
    return Task(
        id=row[0],
        title=row[1],
        description=row[2],
        priority=row[3],
        completed=row[4],
    )


@app.on_event("startup")
def ensure_schema() -> None:
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id SERIAL PRIMARY KEY,
                title VARCHAR(120) NOT NULL,
                description VARCHAR(500) NOT NULL DEFAULT '',
                priority INTEGER NOT NULL DEFAULT 1 CHECK (priority BETWEEN 1 AND 5),
                completed BOOLEAN NOT NULL DEFAULT FALSE,
                created_at TIMESTAMP NOT NULL DEFAULT NOW()
            )
            """
        )


@app.get("/health")
def health() -> dict[str, str]:
    with get_connection() as connection:
        connection.execute("SELECT 1")
    return {"status": "ok"}


@app.get("/tasks", response_model=list[Task])
def list_tasks() -> list[Task]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, title, description, priority, completed
            FROM tasks
            ORDER BY id
            """
        ).fetchall()
    return [row_to_task(row) for row in rows]


@app.post("/tasks", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate) -> Task:
    with get_connection() as connection:
        row = connection.execute(
            """
            INSERT INTO tasks (title, description, priority)
            VALUES (%s, %s, %s)
            RETURNING id, title, description, priority, completed
            """,
            (payload.title, payload.description, payload.priority),
        ).fetchone()
    return row_to_task(row)


@app.patch("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, payload: TaskUpdate) -> Task:
    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        raise HTTPException(status_code=400, detail="No fields to update")

    assignments = []
    values = []
    for column, value in updates.items():
        assignments.append(f"{column} = %s")
        values.append(value)
    values.append(task_id)

    with get_connection() as connection:
        row = connection.execute(
            f"""
            UPDATE tasks
            SET {', '.join(assignments)}
            WHERE id = %s
            RETURNING id, title, description, priority, completed
            """,
            values,
        ).fetchone()

    if row is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return row_to_task(row)


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int) -> Response:
    with get_connection() as connection:
        result = connection.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Task not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)

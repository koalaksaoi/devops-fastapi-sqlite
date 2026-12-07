import sqlite3
from contextlib import closing
from pathlib import Path

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field, field_validator

app = FastAPI(title="Students SQLite API")
DATABASE_PATH = Path(__file__).with_name("students.db")


class StudentInput(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    age: int = Field(ge=1, le=120)
    group_name: str = Field(min_length=1, max_length=50)

    @field_validator("name", "group_name")
    @classmethod
    def strip_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Поле не может быть пустым")
        return value


class Student(StudentInput):
    id: int


def create_table():
    with closing(sqlite3.connect(DATABASE_PATH)) as connection:
        with connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS students (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    age INTEGER,
                    group_name TEXT NOT NULL
                )
                """
            )


def get_student(student_id: int):
    with closing(sqlite3.connect(DATABASE_PATH)) as connection:
        connection.row_factory = sqlite3.Row
        row = connection.execute(
            "SELECT id, name, age, group_name FROM students WHERE id = ?",
            (student_id,),
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Студент не найден")
    return dict(row)


create_table()


@app.get("/students", response_model=list[Student])
def list_students():
    with closing(sqlite3.connect(DATABASE_PATH)) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            "SELECT id, name, age, group_name FROM students ORDER BY id"
        ).fetchall()
    return [dict(row) for row in rows]


@app.get("/students/{student_id}", response_model=Student)
def read_student(student_id: int):
    return get_student(student_id)


@app.post("/students", response_model=Student, status_code=status.HTTP_201_CREATED)
def add_student(student: StudentInput):
    with closing(sqlite3.connect(DATABASE_PATH)) as connection:
        with connection:
            cursor = connection.execute(
                "INSERT INTO students (name, age, group_name) VALUES (?, ?, ?)",
                (student.name, student.age, student.group_name),
            )
            student_id = cursor.lastrowid
    return get_student(student_id)


@app.put("/students/{student_id}", response_model=Student)
def update_student(student_id: int, student: StudentInput):
    with closing(sqlite3.connect(DATABASE_PATH)) as connection:
        with connection:
            cursor = connection.execute(
                """
                UPDATE students
                SET name = ?, age = ?, group_name = ?
                WHERE id = ?
                """,
                (student.name, student.age, student.group_name, student_id),
            )
            if cursor.rowcount == 0:
                raise HTTPException(status_code=404, detail="Студент не найден")
    return get_student(student_id)


@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    with closing(sqlite3.connect(DATABASE_PATH)) as connection:
        with connection:
            cursor = connection.execute(
                "DELETE FROM students WHERE id = ?",
                (student_id,),
            )
            if cursor.rowcount == 0:
                raise HTTPException(status_code=404, detail="Студент не найден")
    return {"message": "Студент удалён"}

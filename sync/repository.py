"""sync/repository.py"""

from __future__ import annotations
from pathlib import Path

import sqlite3

from model.task import Task


class TaskRepository:
    def __init__(self, database: str):

        self.connection = sqlite3.connect(database)

        self.connection.row_factory = sqlite3.Row

        self.create_schema()

    def create_schema(self):

        self.connection.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (

                id TEXT PRIMARY KEY,

                title TEXT,

                keyword TEXT,

                priority TEXT,

                body TEXT,

                parent_id TEXT,

                path TEXT,

                line_begin INTEGER,

                line_end INTEGER
            )
            """
        )

        self.connection.commit()

    def save(self, task: Task):

        self.connection.execute(
            """
            INSERT OR REPLACE INTO tasks
            (
                id,
                title,
                keyword,
                priority,
                body,
                parent_id,
                path,
                line_begin,
                line_end
            )
            VALUES
            (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                task.id,
                task.title,
                task.keyword,
                task.priority,
                task.body,
                task.parent_id,
                str(task.path),
                task.line_begin,
                task.line_end,
            ),
        )

        self.connection.commit()

    def all(self):

        cursor = self.connection.execute(
            "SELECT * FROM tasks"
        )

        return cursor.fetchall()

    def find(self, task_id: str):

        cursor = self.connection.execute(
            """
            SELECT *
            FROM tasks
            WHERE id = ?
            """,
            (task_id,),
        )

        return cursor.fetchone()

    def delete(self, task_id: str):

        self.connection.execute(
            """
            DELETE FROM tasks
            WHERE id = ?
            """,
            (task_id,),
        )

        self.connection.commit()

    def close(self):

        self.connection.close()
        
    def load_all(self) -> list[Task]:
        cursor = self.connection.execute(
            """
            SELECT
                id,
                title,
                keyword,
                priority,
                body,
                parent_id,
                path,
                line_begin,
                line_end
            FROM tasks
            """
        )

        tasks = []

        for row in cursor:

            tasks.append(
                Task(
                    id=row["id"],
                    path=Path(row["path"]),
                    title=row["title"],
                    keyword=row["keyword"],
                    priority=row["priority"],
                    body=row["body"],
                    parent_id=row["parent_id"],
                    line_begin=row["line_begin"],
                    line_end=row["line_end"],
                )
            )

        return tasks
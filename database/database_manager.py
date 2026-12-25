import os
import sqlite3
from datetime import datetime
from models.user import User
from models.project import Project
from models.task import Task


class DatabaseManager:
    def __init__(self, db_path = None):
        # self.db_path = db_path
        if db_path is None:
            db_path = os.path.join(os.path.dirname(__file__), "task.db")
        
        self.db_path = db_path
        self.connection = sqlite3.connect(self.db_path)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("PRAGMA foreign_keys = ON")

        self.create_tables()

    def create_tables(self):
        """Создать все таблицы."""
        self.create_user_table()
        self.create_project_table()
        self.create_task_table()


    def _row_to_user(self, row):
        """Преобразует строку БД в объект User."""
        user = User(
            username=row["username"],
            email=row["email"],
            role=row["role"],
        )
        user.id = row["id"]
        user.registration_date = row["registration_date"]
        return user

    def _row_to_project(self, row):
        """Преобразует строку БД в объект Project."""
        project = Project(
            name=row["name"],
            description=row["description"],
            start_date=row["start_date"],
            end_date=row["end_date"],
        )
        project.id = row["id"]
        project.update_status(row["status"])
        return project

    def _row_to_task(self, row):
        """Преобразует строку БД в объект Task."""
        task = Task(
            title=row["title"],
            description=row["description"],
            priority=row["priority"],
            due_date=row["due_date"],
            project_id=row["project_id"],
            assignee_id=row["assignee_id"],
        )
        task.id = row["id"]
        task.status = row["status"]
        return task

    # ---- USER -----

    def create_user_table(self):
        """Создать таблицу пользователей."""
        sql = """CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE,
                    role TEXT NOT NULL,
                    registration_date TEXT NOT NULL)"""

        with self.connection as connection:
            cursor = connection.cursor()
            cursor.execute(sql)
            connection.commit()

    def add_user(self, user):
        """Добавить пользователя."""
        sql = """INSERT INTO users (username, email, role, registration_date)
                VALUES (?, ?, ?, ?)"""
        with self.connection as connection:
            cursor = connection.execute(
                sql, 
                (user.username, user.email, user.role, user.registration_date,)
            )
            user.id = cursor.lastrowid
            return cursor.lastrowid
            
            

    def get_user_by_id(self, user_id):
        """Получить пользователя по ID."""
        sql = "SELECT * FROM users WHERE id = ?"
        with self.connection as connection:
            cursor = connection.cursor()
            cursor.execute(sql, (user_id,))
            row = cursor.fetchone()
            if row:
                return self._row_to_user(row)
            return None

    def get_user_by_email(self, email):
        """Получить user по email"""
        sql = "SELECT * FROM users WHERE email = ?"
        with self.connection as connection:
            row = connection.execute(sql, (email,)).fetchone()
            return self._row_to_user(row) if row else None

    def get_all_users(self):
        """Получить всех пользователей."""
        sql = "SELECT * FROM users"
        with self.connection as connection:
            cursor = connection.cursor()
            cursor.execute(sql)
            rows = cursor.fetchall()
            return [self._row_to_user(row) for row in rows]

    def update_user(self, user_id, **kwargs):
        """Обновить пользователя"""
        allowed_columns = {"username", "email", "role"}
        valid_updates = {k: v for k, v in kwargs.items() if k in allowed_columns}
        if not valid_updates:
            return

        set_clause = ", ".join(f"{k} = ?" for k in valid_updates)
        values = list(valid_updates.values()) + [user_id]
        
        sql = f"UPDATE users SET {set_clause} WHERE id = ?"
        with self.connection as connection:
            cursor = connection.cursor()
            cursor.execute(sql, values)
            connection.commit()

    def delete_user(self, user_id):
        """Удалить пользователя."""
        sql = "DELETE FROM users WHERE id = ?"
        with self.connection as connection:
            cursor = connection.cursor()
            cursor.execute(sql, (user_id,))
            connection.commit()

    
    # ---- PROJECT -----

    def create_project_table(self):
        """Создать таблицу таблицу проектов."""
        sql = """CREATE TABLE IF NOT EXISTS projects (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    description TEXT,
                    start_date TEXT NOT NULL,
                    end_date TEXT NOT NULL,
                    status TEXT NOT NULL)"""
        with self.connection as connection:
            cursor = connection.cursor()
            cursor.execute(sql)
            connection.commit()

    def add_project(self, project):
        """Добавить проект."""
        sql = """INSERT INTO projects (name, description, start_date, end_date, status)
                VALUES (?, ?, ?, ?, ?)"""
        with self.connection as connection:
            cursor = connection.execute(
                sql, 
                (project.name, project.description, project.start_date, project.end_date, project.status,))
            
            project.id = cursor.lastrowid
            return cursor.lastrowid

    def get_project_by_id(self, project_id):
        """Получить проект по ID."""
        sql = "SELECT * FROM projects WHERE id = ?"
        with self.connection as connection:
            cursor = connection.cursor()
            cursor.execute(sql, (project_id,))
            row = cursor.fetchone()
            if row is None:
                return None
            return self._row_to_project(row)

    def get_all_projects(self):
        """Получить все проекты."""
        sql = "SELECT * FROM projects"
        with self.connection as connection:
            cursor = connection.cursor()
            cursor.execute(sql)
            rows = cursor.fetchall()
            return [self._row_to_project(row) for row in rows]

    def update_project(self, project_id, **kwargs):
        """Обновить проект."""
        allowed_columns = {"name", "description", "start_date", "end_date", "status",}
        valid_updates = {k: v for k, v in kwargs.items() if k in allowed_columns}
        if not valid_updates:
            return

        set_clause = ", ".join(f"{k} = ?" for k in valid_updates)
        values = list(valid_updates.values()) + [project_id]

        sql = f"UPDATE projects SET {set_clause} WHERE id = ?"
        with self.connection as connection:
            cursor = connection.cursor()
            cursor.execute(sql, values)
            connection.commit()

    def delete_project(self, project_id):
        """Удалить проект."""
        sql = "DELETE FROM projects WHERE id = ?"
        with self.connection as connection:
            cursor = connection.cursor()
            cursor.execute(sql, (project_id,))
            connection.commit()


    # ---- TASK -----

    def create_task_table(self):
        """Создать таблицу задач."""
        sql = """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                priority INTEGER NOT NULL,
                status TEXT NOT NULL,
                due_date TEXT NOT NULL,
                project_id INTEGER NOT NULL,
                assignee_id INTEGER NOT NULL,
                FOREIGN KEY (project_id) REFERENCES projects (id) ON DELETE CASCADE,
                FOREIGN KEY (assignee_id) REFERENCES users (id) ON DELETE CASCADE
            )"""
        with self.connection as connection:
            cursor = connection.cursor()
            cursor.execute(sql)
            connection.commit()

    def add_task(self, task):
        """Добавить задачу."""
        sql = """INSERT INTO tasks (title, description, priority, status, due_date, project_id, assignee_id)
                VALUES (?, ?, ?, ?, ?, ?, ?)"""

        with self.connection as connection:
            cursor = connection.execute(
                sql, 
                (task.title, task.description, task.priority, task.status, task.due_date, task.project_id, task.assignee_id,))
            task.id = cursor.lastrowid
            return cursor.lastrowid

    def get_task_by_id(self, task_id):
        """Получить задачу по ID."""
        sql = "SELECT * FROM tasks WHERE id = ?"
        with self.connection as connection:
            cursor = connection.cursor()
            cursor.execute(sql, (task_id,))
            row = cursor.fetchone()
            if row is None:
                return None
            return self._row_to_task(row)

    def get_all_tasks(self):
        """Получить все задачи."""
        sql = "SELECT * FROM tasks"
        with self.connection as connection:
            cursor = connection.cursor()
            cursor.execute(sql)
            rows = cursor.fetchall()
            return [self._row_to_task(row) for row in rows]

    def update_task(self, task_id, **kwargs):
        """Обновить данные задачи."""
        allowed_columns = {"title", "description", "priority", "status", "due_date", "project_id", "assignee_id",}
        valid_updates = {k: v for k, v in kwargs.items() if k in allowed_columns}
        if not valid_updates:
            return

        set_clause = ", ".join(f"{k} = ?" for k in valid_updates)
        values = list(valid_updates.values()) + [task_id]

        sql = f"UPDATE tasks SET {set_clause} WHERE id = ?"
        with self.connection as connection:
            cursor = connection.cursor()
            cursor.execute(sql, values)
            self.connection.commit()

    def delete_task(self, task_id):
        """Удалить задачу."""
        sql = "DELETE FROM tasks WHERE id = ?"
        with self.connection as connection:
            cursor = connection.cursor()
            cursor.execute(sql, (task_id,))
            self.connection.commit()

    def search_tasks(self, query):
        """Поиск задач по названию или описанию."""
        sql = """SELECT * FROM tasks
                WHERE title LIKE ? OR description LIKE ?"""
        with self.connection as connection:
            cursor = connection.cursor()
            cursor.execute(sql, (f"%{query}%", f"%{query}%"))
            rows = cursor.fetchall()
            return [self._row_to_task(row) for row in rows]

    def get_tasks_by_project(self, project_id):
        """Получить задачи проекта."""
        sql = "SELECT * FROM tasks WHERE project_id = ?"
        with self.connection as connection:
            cursor = connection.cursor()
            cursor.execute(sql, (project_id,))
            rows = cursor.fetchall()
            return [self._row_to_task(row) for row in rows]

    def get_tasks_by_user(self, user_id):
        """Получить задачи пользователя."""
        sql = "SELECT * FROM tasks WHERE assignee_id = ?"
        with self.connection as connection:
            cursor = connection.cursor()
            cursor.execute(sql, (user_id,))
            rows = cursor.fetchall()
            return [self._row_to_task(row) for row in rows]

    def close(self):
        self.connection.close()

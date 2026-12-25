import os
import sqlite3
import tempfile
import pytest
from database.database_manager import DatabaseManager
from models.user import User
from models.project import Project
from models.task import Task


class TestDatabase:
    def setup_method(self):
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
        self.temp_db.close()
        self.db = DatabaseManager(self.temp_db.name)

    def teardown_method(self):
        self.db.close()
        os.unlink(self.temp_db.name)

    def _seed(self):
        uid = self.db.add_user(User("bob", "bob@mail.com", "admin"))
        pid = self.db.add_project(Project("P", "d", "2025-01-01", "2025-12-31"))
        return uid, pid

    def test_tables_created(self):
        names = {r[0] for r in self.db.connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table'")}
        assert {"users", "projects", "tasks"} <= names

    def test_user_crud(self):
        uid, _ = self._seed()
        assert self.db.get_user_by_id(uid).username == "bob"
        self.db.update_user(uid, username="alice")
        assert self.db.get_user_by_id(uid).username == "alice"
        self.db.delete_user(uid)
        assert self.db.get_user_by_id(uid) is None

    def test_unique_email(self):
        self._seed()
        with pytest.raises(sqlite3.IntegrityError):
            self.db.add_user(User("x", "bob@mail.com", "admin"))

    def test_project_crud(self):
        _, pid = self._seed()
        self.db.update_project(pid, status="completed")
        assert self.db.get_project_by_id(pid).status == "completed"
        self.db.delete_project(pid)
        assert self.db.get_all_projects() == []

    def test_task_crud_and_queries(self):
        uid, pid = self._seed()
        tid = self.db.add_task(Task("Buy milk", "shop", 1, "2025-05-05", pid, uid))
        assert self.db.get_task_by_id(tid).title == "Buy milk"
        assert len(self.db.search_tasks("milk")) == 1
        assert len(self.db.get_tasks_by_project(pid)) == 1
        assert len(self.db.get_tasks_by_user(uid)) == 1
        self.db.update_task(tid, status="completed")
        assert self.db.get_task_by_id(tid).status == "completed"
        self.db.delete_task(tid)
        assert self.db.get_all_tasks() == []

    def test_foreign_key_enforced(self):
        with pytest.raises(sqlite3.IntegrityError):
            self.db.add_task(Task("T", "d", 1, "2025-05-05", 999, 999))

    def test_cascade_delete(self):
        uid, pid = self._seed()
        self.db.add_task(Task("T", "d", 1, "2025-05-05", pid, uid))
        self.db.delete_project(pid)
        assert self.db.get_all_tasks() == []
import os
import tempfile
import pytest
from database.database_manager import DatabaseManager
from controllers.task_controller import TaskController
from controllers.project_controller import ProjectController
from controllers.user_controller import UserController


class Base:
    def setup_method(self):
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
        self.temp_db.close()
        self.db = DatabaseManager(self.temp_db.name)
        self.users = UserController(self.db)
        self.projects = ProjectController(self.db)
        self.tasks = TaskController(self.db)

    def teardown_method(self):
        self.db.close()
        os.unlink(self.temp_db.name)

    def seed(self):
        self.users.add_user("bob", "bob@mail.com", "admin")
        self.projects.add_project("P", "d", "2025-01-01", "2025-12-31")
        return self.users.get_all_users()[0].id, self.projects.get_all_projects()[0].id


class TestUserController(Base):
    def test_add_and_duplicate(self):
        self.users.add_user("bob", "bob@mail.com", "admin")
        with pytest.raises(ValueError):
            self.users.add_user("bob2", "bob@mail.com", "admin")

    def test_update_validates(self):
        uid, _ = self.seed()
        self.users.update_user(uid, username="alice")
        assert self.users.get_user(uid).username == "alice"
        with pytest.raises(ValueError):
            self.users.update_user(uid, role="boss")

    def test_update_duplicate_email(self):
        uid, _ = self.seed()
        self.users.add_user("c", "c@mail.com", "manager")
        with pytest.raises(ValueError):
            self.users.update_user(uid, email="c@mail.com")

    def test_delete_missing(self):
        with pytest.raises(ValueError):
            self.users.delete_user(999)


class TestProjectController(Base):
    def test_duplicate_name(self):
        self.seed()
        with pytest.raises(ValueError):
            self.projects.add_project("P", "x", "2025-01-01", "2025-02-01")

    def test_status_and_progress(self):
        uid, pid = self.seed()
        assert self.projects.get_project_progress(pid) == 0.0
        self.tasks.add_task("A", "d", 1, "2099-01-01", pid, uid)
        tid = self.tasks.get_all_tasks()[0].id
        self.tasks.update_task_status(tid, "completed")
        assert self.projects.get_project_progress(pid) == 100.0
        self.projects.update_project_status(pid, "on_hold")
        assert self.projects.get_project(pid).status == "on_hold"

    def test_update_invalid(self):
        _, pid = self.seed()
        with pytest.raises(ValueError):
            self.projects.update_project(pid, status="bad")
        with pytest.raises(ValueError):
            self.projects.update_project(999, name="x")


class TestTaskController(Base):
    def test_add_get_delete(self):
        uid, pid = self.seed()
        self.tasks.add_task("A", "d", 1, "2099-01-01", pid, uid)
        t = self.tasks.get_all_tasks()[0]
        assert self.tasks.get_task(t.id).title == "A"
        self.tasks.delete_task(t.id)
        assert self.tasks.get_all_tasks() == []

    def test_add_unknown_project_or_user(self):
        uid, pid = self.seed()
        with pytest.raises(ValueError):
            self.tasks.add_task("A", "d", 1, "2099-01-01", 999, uid)
        with pytest.raises(ValueError):
            self.tasks.add_task("A", "d", 1, "2099-01-01", pid, 999)

    def test_validation_on_update(self):
        uid, pid = self.seed()
        self.tasks.add_task("A", "d", 1, "2099-01-01", pid, uid)
        tid = self.tasks.get_all_tasks()[0].id
        with pytest.raises(ValueError):
            self.tasks.update_task(tid, priority=9)
        with pytest.raises(ValueError):
            self.tasks.update_task(999, title="x")

    def test_overdue_and_search(self):
        uid, pid = self.seed()
        self.tasks.add_task("Old", "report", 1, "2000-01-01", pid, uid)
        self.tasks.add_task("New", "other", 2, "2099-01-01", pid, uid)
        assert [t.title for t in self.tasks.get_overdue_tasks()] == ["Old"]
        assert len(self.tasks.search_tasks("report")) == 1
        assert self.tasks.search_tasks(None) == []
        assert len(self.tasks.get_tasks_by_project(pid)) == 2
        assert len(self.tasks.get_tasks_by_user(uid)) == 2

    def test_status_invalid(self):
        uid, pid = self.seed()
        self.tasks.add_task("A", "d", 1, "2099-01-01", pid, uid)
        tid = self.tasks.get_all_tasks()[0].id
        with pytest.raises(ValueError):
            self.tasks.update_task_status(tid, "bad")
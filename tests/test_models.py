import pytest
from datetime import datetime, timedelta
from models.task import Task
from models.project import Project
from models.user import User


def make_task(**kw):
    data = dict(title="T", description="d", priority=2,
                due_date="2099-01-01", project_id=1, assignee_id=1)
    data.update(kw)
    return Task(**data)


class TestTask:
    def test_create(self):
        t = make_task()
        assert t.status == "pending" and t.id is None

    @pytest.mark.parametrize("field,value", [
        ("title", ""), ("priority", 5), ("due_date", "не дата"),
    ])
    def test_invalid(self, field, value):
        with pytest.raises(ValueError):
            make_task(**{field: value})

    def test_update_status(self):
        t = make_task()
        t.update_status("completed")
        assert t.status == "completed"
        with pytest.raises(ValueError):
            t.update_status("bad")

    def test_overdue(self):
        past = (datetime.now() - timedelta(days=3)).strftime("%Y-%m-%d")
        t = make_task(due_date=past)
        assert t.is_overdue()
        t.update_status("completed")
        assert not t.is_overdue()

    def test_to_dict(self):
        assert make_task().to_dict()["title"] == "T"


class TestProject:
    def test_create_and_status(self):
        p = Project("P", "d", "2025-01-01", "2025-02-01")
        assert p.status == "active"
        p.update_status("on_hold")
        assert p.status == "on_hold"
        with pytest.raises(ValueError):
            p.update_status("bad")

    def test_end_before_start(self):
        with pytest.raises(ValueError):
            Project("P", "d", "2025-02-01", "2025-01-01")

    def test_progress(self):
        p = Project("P", "d", "2025-01-01", "2025-02-01")
        assert p.get_progress([]) == 0.0
        assert p.get_progress(None) == 0.0
        a, b = make_task(), make_task()
        a.update_status("completed")
        assert p.get_progress([a, b]) == 50.0


class TestUser:
    def test_create(self):
        u = User("bob", "bob@mail.com", "admin")
        assert u.to_dict()["username"] == "bob"

    @pytest.mark.parametrize("args", [
        ("", "a@b.com", "admin"), ("bob", "bad-email", "admin"), ("bob", "a@b.com", "boss"),
    ])
    def test_invalid(self, args):
        with pytest.raises(ValueError):
            User(*args)

    def test_update_info(self):
        u = User("bob", "bob@mail.com", "admin")
        u.update_info(username="alice", role="developer")
        assert (u.username, u.role) == ("alice", "developer")
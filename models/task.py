from datetime import datetime, date

def _to_iso(value):
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d")
    if isinstance(value, date):
        return value.isoformat()
    return value

class Task:
    VALID_PRIORITIES = (1, 2, 3)
    VALID_STATUSES = ("pending", "in_progress", "completed")

    def __init__(self, title, description, priority, due_date, project_id, assignee_id):
        self.id = None
        self.title = title
        self.description = description
        self.priority = priority
        self.status = "pending"
        self.due_date = due_date
        self.project_id = project_id
        self.assignee_id = assignee_id
    @property
    def title(self):
        return self._title

    @title.setter
    def title(self, title):
        if not title or not title.strip():
            raise ValueError("Название задачи не может быть пустым.")
        
        self._title = title.strip()

    @property
    def description(self):
        return self._description

    @description.setter
    def description(self, description):
        self._description = (description or "").strip()

    @property
    def priority(self):
        return self._priority

    @priority.setter
    def priority(self, priority):
        if priority not in Task.VALID_PRIORITIES:
            raise ValueError("Неверный приоритет")

        self._priority = priority

    @property
    def status(self):
        return self._status

    @status.setter
    def status(self, status):
        if status not in Task.VALID_STATUSES:
            raise ValueError("Неверный статус")

        self._status = status

    @property
    def due_date(self):
        return self._due_date
    
    @due_date.setter
    def due_date(self, due_date):
        due_date = _to_iso(due_date)
        try:
            datetime.fromisoformat(due_date)
        except (ValueError, TypeError):
            raise ValueError("Неверный формат даты")
        self._due_date = due_date

    def update_status(self, new_status):
        self.status = new_status

    def is_overdue(self):
        """Проверить просрочку."""
        if self.status == "completed":
            return False

        return date.today() > datetime.fromisoformat(self.due_date).date()

    def to_dict(self):
        """Вернуть словарь с данными задачи."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "priority": self.priority,
            "status": self.status,
            "due_date": self.due_date,
            "project_id": self.project_id,
            "assignee_id": self.assignee_id,
        }
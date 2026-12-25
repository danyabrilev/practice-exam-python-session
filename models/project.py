from datetime import datetime, date

def _to_iso(value):
        if isinstance(value, datetime):
            return value.strftime("%Y-%m-%d")
        if isinstance(value, date):
            return value.isoformat()
        return value

class Project:
    VALID_STATUSES = ("active", "completed", "on_hold")

    def __init__(self, name, description, start_date, end_date):
        self.id = None
        self.name = name
        self.description = description
        self.start_date = start_date
        self.end_date = end_date
        self.status = "active"

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, name):
        if not name or not name.strip():
            raise ValueError("Имя проекта не может быть пустым.")
        self._name = name.strip()

    @property
    def description(self):
        return self._description

    @description.setter
    def description(self, description):
        self._description = (description or "").strip()

    @property
    def start_date(self):
        return self._start_date
    
    @start_date.setter
    def start_date(self, start_date):
        start_date = _to_iso(start_date)
        try:
            datetime.fromisoformat(start_date)
        except (ValueError, TypeError):
            raise ValueError("Неверный формат даты")
        self._start_date = start_date

    @property
    def end_date(self):
        return self._end_date
    
    @end_date.setter
    def end_date(self, end_date):
        end_date = _to_iso(end_date)
        try:
            end = datetime.fromisoformat(end_date)
        except (ValueError, TypeError):
            raise ValueError("Неверный формат даты")
        if end < datetime.fromisoformat(self.start_date):
            raise ValueError("Дата окончания не может быть раньше даты начала.")
        self._end_date = end_date

    def update_status(self, new_status):
        """Обновить статус проекта."""
        if new_status not in Project.VALID_STATUSES:
            raise ValueError("Неверный статус")
        self.status = new_status

    def get_progress(self, tasks=None):
        """Рассчитать прогресс выполнения проекта."""
        if self.status == "completed":
            return 100.0

        tasks = tasks or []
        if not tasks:
            return 0.0

        completed = sum(1 for t in tasks if t.status == "completed")
        return round(completed / len(tasks) * 100, 2)

    def to_dict(self):
        """Вернуть словарь с данными проекта."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "start_date": self.start_date,
            "end_date": self.end_date,
            "status": self.status,
        }


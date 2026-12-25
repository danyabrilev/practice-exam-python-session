from models.task import Task



class TaskController:
    TASK_FIELDS = (
        "title", "description", "priority", "status", "due_date", "project_id", "assignee_id"
    )

    def __init__(self, database_manager):
        self.database_manager = database_manager

    def add_task(self, title, description, priority, due_date, project_id, assignee_id):
        """Добавить задачу."""
        if self.database_manager.get_project_by_id(project_id) is None:
            raise ValueError("Проект не найден")
        if self.database_manager.get_user_by_id(assignee_id) is None:
            raise ValueError("Пользователь не найден")

        task = Task(title=title, description=description, priority=priority, due_date=due_date, project_id=project_id, assignee_id=assignee_id)
        return self.database_manager.add_task(task)

    def get_task(self, task_id):
        """Получить задачу."""
        return self.database_manager.get_task_by_id(task_id)

    def get_all_tasks(self):
        """Получить все задачи."""
        return self.database_manager.get_all_tasks()

    def update_task(self, task_id, **kwargs):
        """Обновить задачу."""
        if not kwargs:
            return

        task = self.get_task(task_id)
        if task is None:
            raise ValueError("Задача не найдена.")
        if "project_id" in kwargs and self.database_manager.get_project_by_id(kwargs["project_id"]) is None:
            raise ValueError("Проект не найден.")
        if "assignee_id" in kwargs and self.database_manager.get_user_by_id(kwargs["assignee_id"]) is None:
            raise ValueError("Пользователь не найден.")

        fields = [f for f in self.TASK_FIELDS if f in kwargs]

        for f in fields:
            setattr(task, f, kwargs[f])

        self.database_manager.update_task(task_id, **{f: getattr(task, f) for f in fields})

    def delete_task(self, task_id):
        """Удалить задачу."""
        task = self.database_manager.get_task_by_id(task_id)
        if task is None:
            raise ValueError("Задача не найдена.")

        return self.database_manager.delete_task(task_id)

    def search_tasks(self, query):
        """Поиск задач."""
        if not query:
            return []

        return self.database_manager.search_tasks(query)

    def update_task_status(self, task_id, new_status):
        """Обновить статус задачи."""
        task = self.database_manager.get_task_by_id(task_id)
        if task is None:
            raise ValueError("Задача не найдена.")
        
        task.update_status(new_status)
        self.database_manager.update_task(task_id, status=task.status)

    def get_overdue_tasks(self):
        """Получить просроченные задачи."""
        tasks = self.database_manager.get_all_tasks()
        return [t for t in tasks if t.is_overdue()]

    def get_tasks_by_project(self, project_id):
        """Получить задачи проекта."""
        return self.database_manager.get_tasks_by_project(project_id)

    def get_tasks_by_user(self, user_id):
        """Получить задачи пользователя."""
        return self.database_manager.get_tasks_by_user(user_id)
from models.project import Project


class ProjectController:
    def __init__(self, database_manager):
        self.database_manager = database_manager

    PROJECT_FIELDS = ("name", "description", "start_date", "end_date", "status")

    def add_project(self, name, description, start_date, end_date):
        """Добавить проект."""
        for project in self.database_manager.get_all_projects():
            if project.name == name:
                raise ValueError("Проект с таким именем уже существует.")

        project = Project(name=name, description=description, start_date=start_date, end_date=end_date,)
        return self.database_manager.add_project(project)

    def get_project(self, project_id):
        """Получить проект."""
        return self.database_manager.get_project_by_id(project_id)

    def get_all_projects(self):
        """Получить все проекты."""
        return self.database_manager.get_all_projects()

    def update_project(self, project_id, **kwargs):
        """Обновить проект."""
        if not kwargs:
            return

        project = self.get_project(project_id)
        if project is None:
            raise ValueError("Проект не найден.")

        if "start_date" in kwargs or "end_date" in kwargs:
            Project(project.name, "", kwargs.get("start_date", project.start_date),
                    kwargs.get("end_date", project.end_date))

        if "name" in kwargs:
            for p in self.database_manager.get_all_projects():
                if p.id != project_id and p.name == kwargs["name"].strip():
                    raise ValueError("Проект с таким именем уже существует.")

        fields = [f for f in self.PROJECT_FIELDS if f in kwargs]
        for f in fields:
            if f == "status":
                project.update_status(kwargs[f])
            else:
                setattr(project, f, kwargs[f])


        self.database_manager.update_project(project_id, **{f: getattr(project, f) for f in fields})

    def get_project_tasks(self, project_id):
        return self.database_manager.get_tasks_by_project(project_id)

    def delete_project(self, project_id):
        """Удалить проект."""
        project = self.database_manager.get_project_by_id(project_id)
        if project is None:
            raise ValueError("Проект не найден.")

        self.database_manager.delete_project(project_id)

    def update_project_status(self, project_id, new_status):
        """Обновить статус проекта."""
        project = self.database_manager.get_project_by_id(project_id)
        if project is None:
            raise ValueError("Проект не найден.")

        project.update_status(new_status)
        self.database_manager.update_project(project_id, status=project.status)

    def get_project_progress(self, project_id):
        """Получить прогресс проекта."""
        project = self.database_manager.get_project_by_id(project_id)
        if project is None:
            raise ValueError("Проект не найден.")

        tasks = self.database_manager.get_tasks_by_project(project_id)
        return project.get_progress(tasks)

import tkinter as tk
from tkinter import ttk

from views.user_view import UserView
from views.task_view import TaskView
from views.project_view import ProjectView


class MainWindow:
    def __init__(self, user_controller, project_controller, task_controller) -> None:
        self.user_controller = user_controller
        self.project_controller = project_controller
        self.task_controller = task_controller
        self.root = tk.Tk()
        self.root.title("Management App")
        self.root.geometry("1200x900")

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        self.users_tab = UserView(self.notebook, self.user_controller)
        self.projects_tab = ProjectView(self.notebook, self.project_controller)
        self.tasks_tab = TaskView(self.notebook, self.task_controller, self.project_controller, self.user_controller)

        self.views = {"Projects": self.projects_tab, "Tasks": self.tasks_tab, "Users": self.users_tab}

        for view, tab in self.views.items():
            self.notebook.add(tab, text=view)

        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)

    def _on_tab_changed(self, event):
        """Автоматически обновляем таблицу после смены вкладки."""
        tab_name = self.notebook.tab(self.notebook.select(), "text")
        view = self.views.get(tab_name)
        if view:
            view.refresh_table()

    def run(self) -> None:
        self.root.mainloop()
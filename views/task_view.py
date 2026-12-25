import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry

from datetime import date

class TaskView(ttk.Frame):
    PRIORITY_NAMES = {1: "высокий", 2: "средний", 3: "низкий"}
    PRIORITY_VALUES = {"высокий": 1, "средний": 2, "низкий": 3}

    def __init__(self, parent, task_controller, project_controller, user_controller) -> None:
        super().__init__(parent)
        self.controller = task_controller
        self.project_controller = project_controller
        self.user_controller = user_controller

        self._build_form()
        self._build_form_buttons()
        self._build_table()
        self._build_search()
        self._build_search_buttons()
        self.refresh_table()

    def _build_form(self):
        """Создаёт форму ввода данных."""
        frame = ttk.LabelFrame(self, text="Форма ввода", padding=10)
        frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(frame, text="Название:").grid(row=0, column=0, sticky="w")
        self.title_entry = ttk.Entry(frame, width=25)
        self.title_entry.grid(row=0, column=1, padx=10, pady=2)

        ttk.Label(frame, text="Описание:").grid(row=0, column=2, sticky="w")
        self.description_entry = ttk.Entry(frame, width=30)
        self.description_entry.grid(row=0, column=3, padx=10, pady=2)

        ttk.Label(frame, text="Приоритет:").grid(row=1, column=0, sticky="w")
        self.priority_combobox = ttk.Combobox(frame, values=["высокий", "средний", "низкий"], width=10, state="readonly")
        self.priority_combobox.set("средний")
        self.priority_combobox.grid(row=1, column=1, padx=10, pady=2, sticky="w")

        ttk.Label(frame, text="Статус:").grid(row=1, column=2, sticky="w")
        self.status_combobox = ttk.Combobox(frame, values=["pending", "in_progress", "completed"], width=12, state="readonly",)
        self.status_combobox.set("pending")
        self.status_combobox.grid(row=1, column=3, padx=10, pady=2, sticky="w")

        ttk.Label(frame, text="Срок выполнения:").grid(row=1, column=4, sticky="w")
        self.due_date_entry = DateEntry(frame, width=15, date_pattern="yyyy-mm-dd")
        self.due_date_entry.grid(row=1, column=5, padx=10, pady=2, sticky="w")

        ttk.Label(frame, text="ID проекта:").grid(row=2, column=0, sticky="w")
        self.project_id_entry = ttk.Entry(frame, width=10)
        self.project_id_entry.grid(row=2, column=1, padx=10, pady=2, sticky="w")

        ttk.Label(frame, text="ID исполнителя:").grid(row=2, column=2, sticky="w")
        self.assignee_id_entry = ttk.Entry(frame, width=10)
        self.assignee_id_entry.grid(row=2, column=3, padx=10, pady=2, sticky="w")

    def _build_table(self):
        """Создаёт таблицу задач."""
        frame = ttk.Frame(self, padding=10)
        frame.pack(fill="both", expand=True)

        columns = ("id", "title", "description", "priority", "status", "due_date", "project_id", "assignee_id", "overdue")
        self.tree = ttk.Treeview(frame, columns=columns, show="headings")

        headings = {
            "id": "ID",
            "title": "название",
            "description": "описание",
            "priority": "приоритет",
            "status": "статус",
            "due_date": "срок выполнения",
            "project_id": "проект",
            "assignee_id": "исполнитель",
            "overdue": "просрочено",
        }
        widths = {
            "id": 20,
            "title": 150,
            "description": 200,
            "priority": 70,
            "status": 60,
            "due_date": 100,
            "project_id": 60,
            "assignee_id": 60,
            "overdue": 60,
        }

        for col in columns:
            self.tree.heading(col, text=headings[col])
            self.tree.column(col, width=widths[col])

        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<<TreeviewSelect>>", self._on_select)

    def _build_form_buttons(self):
        """Создаёт кнопки управления."""
        frame = ttk.Frame(self, padding=10)
        frame.pack(fill="x")

        buttons = [
            ("Добавить", self.add_task),
            ("Изменить", self.update_task),
            ("Удалить", self.delete_task),
            ("Очистить", self.clear_form),
        ]

        for text, command in buttons:
            ttk.Button(frame, text=text, command=command).pack(side="left", padx=3)

    def _build_search_buttons(self):
        """Создаёт кнопки управления."""
        frame = ttk.Frame(self, padding=10)
        frame.pack(fill="x")

        buttons = [
            ("Показать все", self.refresh_table),
            ("Просроченные", self.show_overdue),
            ("По ID проекта", self.filter_by_project),
            ("По ID пользователя", self.filter_by_user),
            ("По ключевым словам", self.filter_by_keyword),
            ("По статусу/приоритету", self.filter_by_status_priority),
        ]

        for text, command in buttons:
            ttk.Button(frame, text=text, command=command).pack(side="left", padx=3)

    def _build_search(self):
        """Создаёт панель поиска."""
        frame = ttk.LabelFrame(self, text="Поиск", padding=5)
        frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(frame, text="Запрос:").pack(side="left", padx=5)
        self.search_entry = ttk.Entry(frame, width=30)
        self.search_entry.pack(side="left", padx=5)

        ttk.Label(frame, text="Статус:").pack(side="left", padx=5)
        self.filter_status = ttk.Combobox(frame, values=["", "pending", "in_progress", "completed"], width=12, state="readonly")
        self.filter_status.pack(side="left", padx=5)

        ttk.Label(frame, text="Приоритет:").pack(side="left", padx=5)
        self.filter_priority = ttk.Combobox(frame, values=["", "высокий", "средний", "низкий"], width=10, state="readonly")
        self.filter_priority.pack(side="left", padx=5)

    def filter_by_status_priority(self):
        try:
            tasks = self.controller.get_all_tasks()
            status = self.filter_status.get()
            priority = self.filter_priority.get()

            if status:
                tasks = [t for t in tasks if t.status == status]
            if priority:
                tasks = [t for t in tasks if t.priority == self.PRIORITY_VALUES[priority]]
            
            self._populate_table(tasks)

        except Exception as e:
            messagebox.showerror("Error", f"Ошибка фильтрации: {e}")

    def _on_select(self, event):
        """Заполняет форму при выборе строки в таблице."""
        selection = self.tree.selection()
        if not selection:
            return
        values = self.tree.item(selection[0])["values"]
        self.clear_form()
        self.title_entry.insert(0, values[1])
        self.description_entry.insert(0, values[2])
        self.priority_combobox.set(values[3])
        self.status_combobox.set(values[4])
        self.due_date_entry.set_date(values[5])
        self.project_id_entry.insert(0, values[6])
        self.assignee_id_entry.insert(0, values[7])

    def add_task(self):
        """Добавляет новую задачу."""
        try:

            title = self.title_entry.get().strip()
            description = self.description_entry.get().strip()
            priority = self.PRIORITY_VALUES[self.priority_combobox.get()]
            due_date = self.due_date_entry.get().strip()
            project_id = int(self.project_id_entry.get().strip())
            assignee_id = int(self.assignee_id_entry.get().strip())
            
            self.controller.add_task(title, description, priority, due_date, project_id, assignee_id)
            self.refresh_table()
            self.clear_form()
        except ValueError as e:
            messagebox.showwarning("Warning", f"Проверьте данные: {e}")
        except Exception as e:
            messagebox.showerror("Error", f"Не удалось добавить задачу: {e}")

    def update_task(self):
        """Обновляет выбранную задачу."""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Выберите задачу")
            return

        

        try:
            task_id = self.tree.item(selection[0])["values"][0]
            title = self.title_entry.get().strip()
            description = self.description_entry.get().strip()
            priority = self.PRIORITY_VALUES[self.priority_combobox.get()]
            due_date = self.due_date_entry.get().strip()
            status = self.status_combobox.get().strip()
            project_id = int(self.project_id_entry.get().strip())
            assignee_id = int(self.assignee_id_entry.get().strip())
            
            self.controller.update_task(
                task_id,
                title=title,
                description=description,
                priority=priority,
                due_date=due_date,
                status=status,
                project_id=project_id,
                assignee_id=assignee_id,
            )
            self.refresh_table()
            self.clear_form()
        except ValueError as e:
            messagebox.showwarning("Warning", f"Проверьте данные: {e}")
        except Exception as e:
            messagebox.showerror("Error", f"Не удалось изменить задачу: {e}")

    def delete_task(self):
        """Удаляет выбранную задачу."""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Выберите задачу")
            return

        task_id = self.tree.item(selection[0])["values"][0]
        title = self.tree.item(selection[0])["values"][1]

        if messagebox.askyesno("Confirm", f"Удалить задачу '{title}'?"):
            try:
                self.controller.delete_task(task_id)
                self.refresh_table()
                self.clear_form()
            except Exception as e:
                messagebox.showerror("Error", f"Не удалось удалить задачу: {e}")

    def filter_by_keyword(self):
        """Ищет задачи по названию или описанию."""
        query = self.search_entry.get().strip()
        if not query:
            messagebox.showwarning("Warning", "Введите поисковой запрос")
            return

        try:
            tasks = self.controller.search_tasks(query)
            self._populate_table(tasks)
        except Exception as e:
            messagebox.showerror("Error", f"Ошибка поиска: {e}")

    def show_overdue(self):
        """Показывает просроченные задачи."""
        try:
            tasks = self.controller.get_overdue_tasks()
            if not tasks:
                messagebox.showinfo("Просроченные задачи", "Нет просроченных задач.")
            else:
                self._populate_table(tasks)
        except Exception as e:
            messagebox.showerror("Error", f"Не удалось получить просроченные задачи: {e}")

    def filter_by_project(self):
        """Фильтрует задачи по проекту."""
        project_id = self.search_entry.get().strip()
        if not project_id:
            messagebox.showwarning("Warning", "Укажите ID проекта")
            return

        try:
            pid = int(project_id)
            tasks = self.controller.get_tasks_by_project(pid)
            self._populate_table(tasks)
        except ValueError:
            messagebox.showwarning("Warning", "ID проекта должен быть числом")
        except Exception as e:
            messagebox.showerror("Error", f"Не удалось получить список задач: {e}")

    def filter_by_user(self):
        """Фильтрует задачи по пользователю."""
        assignee_id = self.search_entry.get().strip()
        if not assignee_id:
            messagebox.showwarning("Warning", "Укажите ID исполнителя")
            return

        try:
            uid = int(assignee_id)
            tasks = self.controller.get_tasks_by_user(uid)
            self._populate_table(tasks)
        except ValueError:
            messagebox.showwarning("Warning", "ID исполнителя должен быть числом")
        except Exception as e:
            messagebox.showerror("Error", f"Не удалось получить список задач: {e}")

    def _populate_table(self, tasks):
        """Заполняет таблицу списком задач."""
        for item in self.tree.get_children():
            self.tree.delete(item)

        for task in tasks:
            data = task.to_dict()
            priority_name = self.PRIORITY_NAMES.get(data["priority"], "Unknown")
            overdue = "Да" if task.is_overdue() else "Нет"
            self.tree.insert("", "end", values=(
                data["id"],
                data["title"],
                data["description"],
                priority_name,
                data["status"],
                data["due_date"],
                data["project_id"],
                data["assignee_id"],
                overdue,
            ))

    def refresh_table(self):
        """Обновляет данные в таблице."""
        try:
            tasks = self.controller.get_all_tasks()
            self._populate_table(tasks)
        except Exception as e:
            messagebox.showerror("Error", f"Не удалось получить список задач: {e}")

    def clear_form(self):
        """Очищает форму ввода."""
        self.title_entry.delete(0, tk.END)
        self.description_entry.delete(0, tk.END)
        self.priority_combobox.set("средний")
        self.status_combobox.set("pending")
        self.due_date_entry.set_date(date.today())
        self.project_id_entry.delete(0, tk.END)
        self.assignee_id_entry.delete(0, tk.END)

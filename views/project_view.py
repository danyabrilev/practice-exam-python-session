import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry

from datetime import date

class ProjectView(ttk.Frame):
    def __init__(self, parent, project_controller) -> None:
        super().__init__(parent)
        self.controller = project_controller
        self._build_form()
        self._build_buttons()
        self._build_table()
        self.refresh_table()

    def _build_form(self):
        """Создаёт форму ввода данных."""
        frame = ttk.LabelFrame(self, text="Форма ввода", padding=10)
        frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(frame, text="Название:").grid(row=0, column=0, sticky="w")
        self.name_entry = ttk.Entry(frame, width=25)
        self.name_entry.grid(row=0, column=1, padx=10, pady=2)

        ttk.Label(frame, text="Описание:").grid(row=0, column=2, sticky="w")
        self.description_entry = ttk.Entry(frame, width=35)
        self.description_entry.grid(row=0, column=3, padx=10, pady=2)

        ttk.Label(frame, text="Дата начала:").grid(row=1, column=0, sticky="w")
        self.start_date_entry = DateEntry(frame, width=15, date_pattern="yyyy-mm-dd")
        self.start_date_entry.grid(row=1, column=1, padx=10, pady=2, sticky="w")

        ttk.Label(frame, text="Дата окончания:").grid(row=1, column=2, sticky="w")
        self.end_date_entry = DateEntry(frame, width=15, date_pattern="yyyy-mm-dd")
        self.end_date_entry.grid(row=1, column=3, padx=10, pady=2, sticky="w")

        ttk.Label(frame, text="Статус:").grid(row=2, column=0, sticky="w")
        self.status_combobox = ttk.Combobox(frame, values=["active", "completed", "on_hold"], width=15, state="readonly",)
        self.status_combobox.set("active")
        self.status_combobox.grid(row=2, column=1, padx=10, pady=2, sticky="w")

    def _build_table(self):
        """Создаёт таблицу проектов."""
        frame = ttk.Frame(self, padding=10)
        frame.pack(fill="both", expand=True)

        columns = ("id", "имя", "описание", "дата начала", "дата окончания", "статус", "прогресс")
        self.tree = ttk.Treeview(frame, columns=columns, show="headings")

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=140)

        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<<TreeviewSelect>>", self._on_select)

    def _build_buttons(self):
        """Создаёт кнопки управления."""
        frame = ttk.Frame(self, padding=10)
        frame.pack(fill="x")

        buttons = [
            ("Задачи проекта", self.show_tasks),
            ("Добавить", self.add_project),
            ("Изменить", self.update_project),
            ("Удалить", self.delete_project),
            ("Очистить", self.clear_form),
        ]

        for text, command in buttons:
            ttk.Button(frame, text=text, command=command).pack(side="left", padx=5)

    def _on_select(self, event):
        """Заполняет форму при выборе строки в таблице."""
        selection = self.tree.selection()
        if not selection:
            return
        values = self.tree.item(selection[0])["values"]
        self.clear_form()
        self.name_entry.insert(0, values[1])
        self.description_entry.insert(0, values[2])
        self.start_date_entry.set_date(values[3])
        self.end_date_entry.set_date(values[4])
        self.status_combobox.set(values[5])

    def show_tasks(self):
        selection  = self.tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Выберите проект")
            return
        project_id, name = self.tree.item(selection[0])["values"][:2]
        try:
            tasks = self.controller.get_project_tasks(project_id)
        except Exception as e:
            messagebox.showerror("Error", f"Не удалось загрузить задачи: {e}")
            return
        
        win = tk.Toplevel(self)
        win.title(f"Задачи проекта: {name}")
        lb = tk.Listbox(win, width=90, height=15)
        lb.pack(fill="both", expand=True, padx=10, pady=10)

        if not tasks:
            lb.insert(tk.END, "Задач нет")
        for t in tasks:
            lb.insert(tk.END, f"#{t.id} {t.title} [{t.status} - {t.due_date}]")


    def add_project(self):
        """Добавляет новый проект."""
        name = self.name_entry.get().strip()
        description = self.description_entry.get().strip()
        start_date = self.start_date_entry.get().strip()
        end_date = self.end_date_entry.get().strip()

        try:
            self.controller.add_project(name, description, start_date, end_date)
            self.refresh_table()
            self.clear_form()
        except Exception as e:
            messagebox.showerror("Error", f"Не удалось добавить проект: {e}")

    def update_project(self):
        """Обновляет выбранный проект."""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Выберите проект")
            return

        project_id = self.tree.item(selection[0])["values"][0]
        name = self.name_entry.get().strip()
        description = self.description_entry.get().strip()
        start_date = self.start_date_entry.get().strip()
        end_date = self.end_date_entry.get().strip()
        status = self.status_combobox.get().strip()

        try:
            self.controller.update_project(
                project_id,
                name=name,
                description=description,
                start_date=start_date,
                end_date=end_date,
                status=status,
            )
            self.refresh_table()
            self.clear_form()
        except Exception as e:
            messagebox.showerror("Error", f"Не удалось изменить проект: {e}")

    def delete_project(self):
        """Удаляет выбранный проект."""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Выберите проект")
            return

        project_id = self.tree.item(selection[0])["values"][0]
        name = self.tree.item(selection[0])["values"][1]

        if messagebox.askyesno("Confirm", f"Удалить проект '{name}'?"):
            try:
                self.controller.delete_project(project_id)
                self.refresh_table()
                self.clear_form()
            except Exception as e:
                messagebox.showerror("Error", f"Не удалось удалить проект: {e}")

    def refresh_table(self):
        """Обновляет данные в таблице."""
        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            projects = self.controller.get_all_projects()
            for project in projects:
                data = project.to_dict()
                progress = self.controller.get_project_progress(project.id)
                self.tree.insert("", "end", values=(
                    data["id"],
                    data["name"],
                    data["description"],
                    data["start_date"],
                    data["end_date"],
                    data["status"],
                    f"{progress}%",
                ))
        except Exception as e:
            messagebox.showerror("Error", f"Не удалось загрузить проекты: {e}")

    def clear_form(self):
        """Очищает форму ввода."""
        self.name_entry.delete(0, tk.END)
        self.description_entry.delete(0, tk.END)
        self.start_date_entry.set_date(date.today())
        self.end_date_entry.set_date(date.today())
        self.status_combobox.set("active")

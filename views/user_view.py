import tkinter as tk
from tkinter import ttk, messagebox


class UserView(ttk.Frame):
    def __init__(self, parent, user_controller) -> None:
        super().__init__(parent)
        self.controller = user_controller
        self._build_form()
        self._build_buttons()
        self._build_table()
        self.refresh_table()

    def _build_form(self):
        """Создаёт форму ввода данных."""
        frame = ttk.LabelFrame(self, text="Форма ввода", padding=10)
        frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(frame, text="Имя:").grid(row=0, column=0, sticky="w")
        self.username_entry = ttk.Entry(frame, width=20)
        self.username_entry.grid(row=0, column=1, padx=10, pady=2)

        ttk.Label(frame, text="Email:").grid(row=0, column=2, sticky="w")
        self.email_entry = ttk.Entry(frame, width=25)
        self.email_entry.grid(row=0, column=3, padx=10, pady=2)

        ttk.Label(frame, text="Роль:").grid(row=0, column=4, sticky="w")
        self.role_combobox = ttk.Combobox(frame, values=["admin", "manager", "developer"], width=15, state="readonly",)
        self.role_combobox.set("admin")
        self.role_combobox.grid(row=0, column=5, padx=10, pady=2)

    def _build_table(self):
        """Создаёт таблицу пользователей."""
        frame = ttk.Frame(self, padding=10)
        frame.pack(fill="both", expand=True)

        columns = ("id", "имя", "почта", "роль", "дата регистрации")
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
            ("Добавить", self.add_user),
            ("Изменить", self.update_user),
            ("Удалить", self.delete_user),
            ("Задачи пользователя", self.show_tasks),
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
        self.username_entry.insert(0, values[1])
        self.email_entry.insert(0, values[2])
        self.role_combobox.set(values[3])

    def show_tasks(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Выберите пользователя")
            return

        user_id, username = self.tree.item(selection[0])["values"][:2]

        try:
            tasks = self.controller.get_user_tasks(user_id)
        except Exception as e:
            messagebox.showerror("Error", f"Не удалось загрузить задачи: {e}")
            return

        win = tk.Toplevel(self)
        win.title(f"Задачи пользователя: {username}")
        lb = tk.Listbox(win, width=80, height=15)
        lb.pack(fill="both", expand=True, padx=10, pady=10)

        if not tasks:
            lb.insert(tk.END, "Задач нет")
        for t in tasks:
            lb.insert(tk.END, f"#{t.id} {t.title} [{t.status}] - {t.due_date}")


    def add_user(self):
        """Добавляет нового пользователя."""
        username = self.username_entry.get().strip()
        email = self.email_entry.get().strip()
        role = self.role_combobox.get().strip()

        try:
            self.controller.add_user(username, email, role)
            self.refresh_table()
            self.clear_form()
        except Exception as e:
            messagebox.showerror("Error", f"Не удалось добавить пользователя: {e}")

    def update_user(self):
        """Обновляет выбранного пользователя."""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Выберите пользователя")
            return

        user_id = self.tree.item(selection[0])["values"][0]
        username = self.username_entry.get().strip()
        email = self.email_entry.get().strip()
        role = self.role_combobox.get().strip()

        try:
            self.controller.update_user(
                user_id, username=username, email=email, role=role
            )
            self.refresh_table()
            self.clear_form()
        except Exception as e:
            messagebox.showerror("Error", f"Не удалось обновить пользователя: {e}")

    def delete_user(self):
        """Удаляет выбранного пользователя."""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Выберите пользователя")
            return

        user_id = self.tree.item(selection[0])["values"][0]
        username = self.tree.item(selection[0])["values"][1]

        if messagebox.askyesno("Confirm", f"Удалить пользователя '{username}'?"):
            try:
                self.controller.delete_user(user_id)
                self.refresh_table()
                self.clear_form()
            except Exception as e:
                messagebox.showerror("Error", f"Не удалось удалить пользователя: {e}")

    def refresh_table(self):
        """Обновляет данные в таблице."""
        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            users = self.controller.get_all_users()
            for user in users:
                data = user.to_dict()
                self.tree.insert("", "end", values=(
                    data["id"],
                    data["username"],
                    data["email"],
                    data["role"],
                    data["registration_date"],
                ))
        except Exception as e:
            messagebox.showerror("Error", f"Не удалось загрузить пользователей: {e}")

    def clear_form(self):
        """Очищает форму ввода."""
        self.username_entry.delete(0, tk.END)
        self.email_entry.delete(0, tk.END)
        self.role_combobox.set("admin")

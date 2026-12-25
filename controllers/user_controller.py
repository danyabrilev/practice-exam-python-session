from models.user import User


class UserController:
    def __init__(self, database_manager):
        self.database_manager = database_manager

    def add_user(self, username, email, role):
        """Добавить пользователя."""
        if self.database_manager.get_user_by_email(email.strip()) is not None:
            raise ValueError("Пользователь с таким адресом почты уже существует.")

        user = User(username=username, email=email, role=role,)

        return self.database_manager.add_user(user)

    def get_user(self, user_id):
        """Получить пользователя."""
        return self.database_manager.get_user_by_id(user_id)

    def get_all_users(self):
        """Получить всех пользователей."""
        return self.database_manager.get_all_users()

    def update_user(self, user_id, **kwargs):
        """Обновить пользователя."""
        if not kwargs:
            return

        user = self.get_user(user_id)
        if user is None:
            raise ValueError("Пользователь не найден.")

        email = kwargs.get("email")
        if email is not None:
            existing = self.database_manager.get_user_by_email(email.strip())
            if existing is not None and existing.id != user_id:
                raise ValueError("Пользователь с таким адресом почты уже существует")
    
        user.update_info(**kwargs)
        self.database_manager.update_user(user_id, **{k: getattr(user, k) for k in kwargs})

    def delete_user(self, user_id):
        """Удалить пользователя."""
        user = self.get_user(user_id)
        if user is None:
            raise ValueError("Пользователь не найден.")
        
        self.database_manager.delete_user(user_id)    

    def get_user_tasks(self, user_id):
        """Получить задачи пользователя."""
        return self.database_manager.get_tasks_by_user(user_id)
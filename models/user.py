import re
from datetime import datetime, date


def _to_iso(value):
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d")
    if isinstance(value, date):
        return value.isoformat()
    return value

class User:
    VALID_ROLES = ("admin", "manager", "developer")
    EMAIL_REGEX = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"

    def __init__(self, username, email, role):
        self.id = None
        self.username = username
        self.email = email
        self.role = role
        self.registration_date = datetime.now().strftime("%Y-%m-%d")

    @property
    def username(self):
        return self._username

    @username.setter
    def username(self, username):
        if not username or not username.strip():
            raise ValueError("Имя пользователя не может быть пустым.")
        
        self._username = username.strip()

    @property
    def email(self):
        return self._email

    @email.setter
    def email(self, email):
        if not email or not email.strip():
            raise ValueError("Почта не может быть пустой.")
        
        if re.fullmatch(self.EMAIL_REGEX, email) is None:
            raise ValueError("Неверный формат почты.")
        
        self._email = email.strip()

    @property
    def role(self):
        return self._role

    @role.setter
    def role(self, role):
        if role not in User.VALID_ROLES:
            raise ValueError("Неверная роль.")
        
        self._role = role

    def update_info(self, username=None, email=None, role=None):
        """Обновить данные пользователя"""
        if username is not None:
            self.username = username
        if email is not None:
            self.email = email
        if role is not None:
            self.role = role

    def to_dict(self):
        """Вернуть словарь с данными пользователя."""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role,
            'registration_date': self.registration_date
        }
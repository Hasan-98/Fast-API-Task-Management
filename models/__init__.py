# models/__init__.py
from .users_model import User, UserRole
from .tasks_model import Task

# This ensures all models are imported and available
__all__ = ["User", "UserRole", "Task"]
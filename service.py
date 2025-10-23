from sqlalchemy.orm import Session
from respository import UserRepository, TaskRepository, TaskStatus
from models import User, Task
from typing import Optional
from datetime import datetime


class UserService:
    def __init__(self, db_session: Session):
        self.user_repo = UserRepository(db_session)
        self.db_session = db_session

    def create_user(
        self, name: str, email: str, phone_number: Optional[str] = None
    ) -> User:
        # todo - validate email format, phone format
        existing_user = self.user_repo.get_by_email(email)
        if existing_user:
            raise ValueError(f"User with email {email} already exists")
        if phone_number:
            existing_phone = self.user_repo.get_by_phone(phone_number)
            if existing_phone:
                raise ValueError(
                    f"User with phone number {phone_number} already exists"
                )

        user = User(name=name, email=email, phone_number=phone_number)
        created_user = self.user_repo.create(user)
        self.db_session.commit()

        return created_user

    def get_user_by_id(self, user_id: str) -> User:
        user = self.user_repo.get_by_id(user_id)
        if not user:
            raise ValueError(f"User with id {user_id} not found")
        return user

    def get_all_users(self, offset: int = 0, limit: int = 10) -> list[User]:
        return self.user_repo.get_all(offset=offset, limit=limit)

    def update_user(
        self,
        user_id: str,
        name: Optional[str] = None,
        email: Optional[str] = None,
        phone_number: Optional[str] = None,
    ) -> User:
        user = self.get_user_by_id(user_id)

        # Check if new email conflicts with existing user
        if email and email != user.email:
            existing_user = self.user_repo.get_by_email(email)
            if existing_user:
                raise ValueError(f"Email {email} is already in use")
            user.email = email

        # Check if new phone conflicts with existing user
        if phone_number and phone_number != user.phone_number:
            existing_phone = self.user_repo.get_by_phone(phone_number)
            if existing_phone:
                raise ValueError(f"Phone number {phone_number} is already in use")
            user.phone_number = phone_number

        # Update name if provided
        if name:
            user.name = name

        updated_user = self.user_repo.update(user)
        self.db_session.commit()

        return updated_user

    def delete_user(self, user_id: str) -> None:
        user = self.get_user_by_id(user_id)

        self.user_repo.delete(user)
        self.db_session.commit()


class TaskService:
    def __init__(self, db_session: Session):
        self.task_repo = TaskRepository(db_session)
        self.user_repo = UserRepository(db_session)
        self.db_session = db_session

    def create_task(
        self,
        title: str,
        user_id: str,
        due_date: datetime,
        status: TaskStatus = TaskStatus.PENDING,
        idempotency_key: str | None = None,
    ) -> Task:
        if idempotency_key:
            existing_task = self.task_repo.get_by_idempotency_key(idempotency_key)
            if existing_task:
                return existing_task

        user = self.user_repo.get_by_id(user_id)
        if not user:
            raise ValueError(f"User with id {user_id} not found")

        task = Task(
            title=title,
            user_id=user_id,
            due_date=due_date,
            status=status,
            idempotency_key=idempotency_key,
        )
        created_task = self.task_repo.create(task)
        self.db_session.commit()

        return created_task

    def get_task_by_id(self, task_id: str) -> Task:
        task = self.task_repo.get_by_id(task_id)
        if not task:
            raise ValueError(f"Task with id {task_id} not found")
        return task

    def get_tasks(
        self,
        user_id: str | None = None,
        status: TaskStatus | None = None,
        offset: int = 0,
        limit: int = 10,
        order_by_due_date: str = "asc",
    ) -> list[Task]:
        # Validate user exists if user_id provided
        if user_id:
            user = self.user_repo.get_by_id(user_id)
            if not user:
                raise ValueError(f"User with id {user_id} not found")

        return self.task_repo.get_tasks_filtered(
            user_id=user_id,
            status=status,
            offset=offset,
            limit=limit,
            order_by_due_date=order_by_due_date,
        )

    def update_task(
        self,
        task_id: str,
        title: str | None = None,
        status: TaskStatus | None = None,
        due_date: datetime | None = None,
    ) -> Task:
        task = self.get_task_by_id(task_id)

        if title:
            task.title = title
        if status:
            task.status = status
        if due_date:
            task.due_date = due_date

        updated_task = self.task_repo.update(task)
        self.db_session.commit()

        return updated_task

    def delete_task(self, task_id: str) -> None:
        task = self.get_task_by_id(task_id)

        self.task_repo.delete(task)
        self.db_session.commit()

    def get_task_counts_by_status(self, user_id: str | None = None) -> dict[str, int]:
        if user_id:
            user = self.user_repo.get_by_id(user_id)
            if not user:
                raise ValueError(f"User with id {user_id} not found")

        counts = {}
        for status in TaskStatus:
            count = self.task_repo.get_count_by_status(status, user_id=user_id)
            counts[status.value] = count

        return counts

from models import User, Task, TaskStatus
from sqlalchemy import select, asc, desc, func


class UserRepository:
    def __init__(self, db_session):
        self.db_session = db_session

    def get_by_id(self, user_id: str) -> User | None:
        stmt = select(User).where(User.id == user_id)
        return self.db_session.execute(stmt).scalar_one_or_none()

    def get_by_email(self, email: str) -> User | None:
        stmt = select(User).where(User.email == email)
        return self.db_session.execute(stmt).scalar_one_or_none()

    def get_by_phone(self, phone_number: str) -> User | None:
        stmt = select(User).where(User.phone_number == phone_number)
        return self.db_session.execute(stmt).scalar_one_or_none()

    def get_all(self, offset: int = 0, limit: int = 10) -> list[User]:
        stmt = select(User).offset(offset).limit(limit)
        return list(self.db_session.execute(stmt).scalars().all())

    def create(self, user: User) -> User:
        self.db_session.add(user)
        self.db_session.flush()
        return user

    def update(self, user: User) -> User:
        self.db_session.flush()
        return user

    def delete(self, user: User) -> None:
        self.db_session.delete(user)
        self.db_session.flush()


class TaskRepository:
    def __init__(self, db_session):
        self.db_session = db_session

    def get_by_id(self, task_id: str) -> Task | None:
        stmt = select(Task).where(Task.id == task_id)
        return self.db_session.execute(stmt).scalar_one_or_none()

    def get_by_idempotency_key(self, idempotency_key: str) -> Task | None:
        stmt = select(Task).where(Task.idempotency_key == idempotency_key)
        return self.db_session.execute(stmt).scalar_one_or_none()

    def get_all(self, offset: int = 0, limit: int = 10) -> list[Task]:
        stmt = select(Task).offset(offset).limit(limit)
        return list(self.db_session.execute(stmt).scalars().all())

    def get_tasks_filtered(
        self,
        user_id: str | None = None,
        status: TaskStatus | None = None,
        offset: int = 0,
        limit: int = 10,
        order_by_due_date: str = "asc",
    ) -> list[Task]:
        stmt = select(Task)

        if user_id:
            stmt = stmt.where(Task.user_id == user_id)
        if status:
            stmt = stmt.where(Task.status == status)
        if order_by_due_date == "desc":
            stmt = stmt.order_by(desc(Task.due_date))
        else:
            stmt = stmt.order_by(asc(Task.due_date))
        stmt = stmt.offset(offset).limit(limit)

        return list(self.db_session.execute(stmt).scalars().all())

    def create(self, task: Task) -> Task:
        self.db_session.add(task)
        self.db_session.flush()
        return task

    def update(self, task: Task) -> Task:
        self.db_session.flush()
        return task

    def delete(self, task: Task) -> None:
        self.db_session.delete(task)
        self.db_session.flush()

    def get_count_by_status(
        self, status: TaskStatus, user_id: str | None = None
    ) -> int:
        stmt = select(func.count()).select_from(Task).where(Task.status == status)

        if user_id:
            stmt = stmt.where(Task.user_id == user_id)
        return self.db_session.execute(stmt).scalar()

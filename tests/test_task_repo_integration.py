import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import User, Task, TaskStatus
from respository import UserRepository, TaskRepository
from datetime import datetime, timedelta
import uuid


class TestTaskRepository:
    @pytest.fixture(autouse=True)
    def setup(self):
        engine = create_engine("sqlite:///./eventual.db")
        SessionLocal = sessionmaker(bind=engine)
        self.session = SessionLocal()

        # Create a test user with unique phone number
        user_repo = UserRepository(self.session)
        unique_phone = f"555-{uuid.uuid4().hex[:8]}"  # Generate unique phone
        self.test_user = User(
            name="Test User",
            email=f"testuser-{uuid.uuid4().hex[:8]}@example.com",  # Unique email too
            phone_number=unique_phone,
        )
        user_repo.create(self.test_user)
        self.session.flush()  # Use flush instead of commit

        yield

        self.session.rollback()
        self.session.close()

    def test_task_crud_cycle(self):
        repo = TaskRepository(self.session)

        # CREATE - Create a new task
        new_task = Task(
            title="Test Task",
            status=TaskStatus.PENDING,
            due_date=datetime.now() + timedelta(days=7),
            user_id=self.test_user.id,
            idempotency_key="test-key-123",
        )
        created_task = repo.create(new_task)
        self.session.commit()

        assert created_task.id is not None
        assert created_task.title == "Test Task"
        assert created_task.status == TaskStatus.PENDING
        assert created_task.user_id == self.test_user.id
        assert created_task.idempotency_key == "test-key-123"

        # READ - Get task by ID
        task_id = created_task.id
        found_task = repo.get_by_id(task_id)

        assert found_task is not None
        assert found_task.id == task_id
        assert found_task.title == "Test Task"

        # READ - Get task by idempotency key
        found_by_key = repo.get_by_idempotency_key("test-key-123")
        assert found_by_key is not None
        assert found_by_key.id == task_id

        # UPDATE - Update task status
        found_task.status = TaskStatus.IN_PROGRESS
        found_task.title = "Updated Test Task"
        updated_task = repo.update(found_task)
        self.session.commit()

        assert updated_task.status == TaskStatus.IN_PROGRESS
        assert updated_task.title == "Updated Test Task"

        # Verify update persisted
        refetched_task = repo.get_by_id(task_id)
        assert refetched_task.status == TaskStatus.IN_PROGRESS
        assert refetched_task.title == "Updated Test Task"

        # DELETE - Delete the task
        repo.delete(refetched_task)
        self.session.commit()

        # Verify deletion
        deleted_task = repo.get_by_id(task_id)
        assert deleted_task is None

    def test_multiple_tasks_and_filtering(self):
        repo = TaskRepository(self.session)

        # Create another user for testing user-specific filtering
        user_repo = UserRepository(self.session)
        other_user = User(
            name="Other User", email="otheruser@example.com", phone_number="555-1111"
        )
        user_repo.create(other_user)
        self.session.flush()  # Use flush instead of commit

        # CREATE - Create multiple tasks with different statuses and dates
        tasks_data = [
            {
                "title": "Task 1 - Pending",
                "status": TaskStatus.PENDING,
                "due_date": datetime.now() + timedelta(days=1),
                "user_id": self.test_user.id,
            },
            {
                "title": "Task 2 - In Progress",
                "status": TaskStatus.IN_PROGRESS,
                "due_date": datetime.now() + timedelta(days=3),
                "user_id": self.test_user.id,
            },
            {
                "title": "Task 3 - Done",
                "status": TaskStatus.DONE,
                "due_date": datetime.now() + timedelta(days=5),
                "user_id": self.test_user.id,
            },
            {
                "title": "Task 4 - Pending",
                "status": TaskStatus.PENDING,
                "due_date": datetime.now() + timedelta(days=2),
                "user_id": self.test_user.id,
            },
            {
                "title": "Task 5 - Other User",
                "status": TaskStatus.PENDING,
                "due_date": datetime.now() + timedelta(days=4),
                "user_id": other_user.id,
            },
        ]

        created_tasks = []
        for task_data in tasks_data:
            task = Task(**task_data)
            created_tasks.append(repo.create(task))
        self.session.flush()  # Use flush instead of commit - makes objects queryable

        # TEST get_all - Get all tasks with pagination
        all_tasks = repo.get_all(offset=0, limit=10)
        assert len(all_tasks) >= 5

        # TEST get_all with pagination
        first_page = repo.get_all(offset=0, limit=2)
        assert len(first_page) == 2

        second_page = repo.get_all(offset=2, limit=2)
        assert len(second_page) == 2

        # TEST get_tasks_filtered - Filter by user_id
        test_user_tasks = repo.get_tasks_filtered(user_id=self.test_user.id)
        assert len(test_user_tasks) == 4
        for task in test_user_tasks:
            assert task.user_id == self.test_user.id

        other_user_tasks = repo.get_tasks_filtered(user_id=other_user.id)
        assert len(other_user_tasks) == 1
        assert other_user_tasks[0].user_id == other_user.id

        # TEST get_tasks_filtered - Filter by status
        pending_tasks = repo.get_tasks_filtered(
            user_id=self.test_user.id, status=TaskStatus.PENDING
        )
        assert len(pending_tasks) == 2

        in_progress_tasks = repo.get_tasks_filtered(
            user_id=self.test_user.id, status=TaskStatus.IN_PROGRESS
        )
        assert len(in_progress_tasks) == 1

        done_tasks = repo.get_tasks_filtered(
            user_id=self.test_user.id, status=TaskStatus.DONE
        )
        assert len(done_tasks) == 1

        # TEST get_tasks_filtered - Filter by user_id AND status
        test_user_pending = repo.get_tasks_filtered(
            user_id=self.test_user.id, status=TaskStatus.PENDING
        )
        assert len(test_user_pending) == 2
        for task in test_user_pending:
            assert task.user_id == self.test_user.id
            assert task.status == TaskStatus.PENDING

        # TEST get_tasks_filtered - Order by due_date ascending
        tasks_asc = repo.get_tasks_filtered(
            user_id=self.test_user.id, order_by_due_date="asc"
        )
        assert len(tasks_asc) == 4
        for i in range(len(tasks_asc) - 1):
            assert tasks_asc[i].due_date <= tasks_asc[i + 1].due_date

        # TEST get_tasks_filtered - Order by due_date descending
        tasks_desc = repo.get_tasks_filtered(
            user_id=self.test_user.id, order_by_due_date="desc"
        )
        assert len(tasks_desc) == 4
        for i in range(len(tasks_desc) - 1):
            assert tasks_desc[i].due_date >= tasks_desc[i + 1].due_date

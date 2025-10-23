import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import User
from respository import UserRepository


class TestUserRepository:
    @pytest.fixture(autouse=True)
    def setup(self):
        engine = create_engine("sqlite:///./eventual.db")
        SessionLocal = sessionmaker(bind=engine)
        self.session = SessionLocal()

        yield

        self.session.rollback()
        self.session.close()

    def test_user_crud_cycle(self):
        repo = UserRepository(self.session)

        # CREATE - Create a new user
        new_user = User(
            name="John Doe", email="john@example.com", phone_number="646-781-9648"
        )
        created_user = repo.create(new_user)
        self.session.commit()

        assert created_user.id is not None
        assert created_user.name == "John Doe"
        assert created_user.email == "john@example.com"
        assert created_user.phone_number == "646-781-9648"

        # READ - Get user by ID
        user_id = created_user.id
        found_user = repo.get_by_id(user_id)

        assert found_user is not None
        assert found_user.id == user_id
        assert found_user.name == "John Doe"

        # UPDATE - Update user name
        found_user.name = "Jane Doe"
        updated_user = repo.update(found_user)
        self.session.commit()

        assert updated_user.name == "Jane Doe"

        # Verify update persisted
        refetched_user = repo.get_by_id(user_id)
        assert refetched_user.name == "Jane Doe"

        # DELETE - Delete the user
        repo.delete(refetched_user)
        self.session.commit()

        # Verify deletion
        deleted_user = repo.get_by_id(user_id)
        assert deleted_user is None

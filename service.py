from sqlalchemy.orm import Session
from respository import UserRepository
from models import User
from typing import Optional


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

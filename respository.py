from models import User


class UserRepository:
    def __init__(self, db_session):
        self.db_session = db_session

    def get_by_id(self, user_id: str) -> User | None:
        return self.db_session.query(User).filter(User.id == user_id).first()

    def get_all(self, offset: int = 0, limit: int = 10) -> list[User]:
        return self.db_session.query(User).offset(offset).limit(limit).all()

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

from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from db_manager import engine
from models import Base
from service import UserService
from db_manager import get_db

Base.metadata.create_all(bind=engine)
app = FastAPI()


## User DTOs
class UserCreate(BaseModel):
    name: str
    email: str
    phone_number: str | None = None


class UserUpdate(BaseModel):
    name: str | None = None
    email: str | None = None
    phone_number: str | None = None


@app.post("/users")
def create_user(user_data: UserCreate, db: Session = Depends(get_db)):
    try:
        service = UserService(db)
        user = service.create_user(**user_data.model_dump())
        return user
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/users/{user_id}")
def get_user(user_id: str, db: Session = Depends(get_db)):
    try:
        service = UserService(db)
        return service.get_user_by_id(user_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.get("/users")
def get_users(offset: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    service = UserService(db)
    return service.get_all_users(offset=offset, limit=limit)


@app.put("/users/{user_id}")
def update_user(user_id: str, user_data: UserUpdate, db: Session = Depends(get_db)):
    try:
        service = UserService(db)
        return service.update_user(user_id, **user_data.model_dump(exclude_unset=True))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.delete("/users/{user_id}")
def delete_user(user_id: str, db: Session = Depends(get_db)):
    try:
        service = UserService(db)
        service.delete_user(user_id)
        return {"message": "User deleted successfully"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.get("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)

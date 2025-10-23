from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from db_manager import engine
from respository import TaskStatus
from service import UserService, TaskService
from db_manager import get_db, Base
from datetime import datetime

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


## User Endpoints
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


## Task DTOs
class TaskCreate(BaseModel):
    title: str
    user_id: str
    due_date: datetime
    status: TaskStatus = TaskStatus.PENDING
    idempotency_key: str | None = None


class TaskUpdate(BaseModel):
    title: str | None = None
    status: TaskStatus | None = None
    due_date: datetime | None = None


## Task Endpoints
@app.post("/tasks")
def create_task(task_data: TaskCreate, db: Session = Depends(get_db)):
    try:
        service = TaskService(db)
        task = service.create_task(**task_data.model_dump())
        return task
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/tasks/{task_id}")
def get_task(task_id: str, db: Session = Depends(get_db)):
    try:
        service = TaskService(db)
        return service.get_task_by_id(task_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.get("/tasks")
def list_tasks(
    user_id: str | None = Query(None, description="Filter by user ID"),
    status: TaskStatus | None = Query(None, description="Filter by status"),
    offset: int = Query(0, ge=0, description="Pagination offset"),
    limit: int = Query(10, ge=1, le=100, description="Pagination limit"),
    order_by_due_date: str = Query(
        "asc", pattern="^(asc|desc)$", description="Order by due date"
    ),
    db: Session = Depends(get_db),
):
    try:
        service = TaskService(db)
        tasks = service.list_tasks(
            user_id=user_id,
            status=status,
            offset=offset,
            limit=limit,
            order_by_due_date=order_by_due_date,
        )
        return tasks
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.put("/tasks/{task_id}")
def update_task(task_id: str, task_data: TaskUpdate, db: Session = Depends(get_db)):
    try:
        service = TaskService(db)
        return service.update_task(task_id, **task_data.model_dump(exclude_unset=True))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.delete("/tasks/{task_id}")
def delete_task(task_id: str, db: Session = Depends(get_db)):
    try:
        service = TaskService(db)
        service.delete_task(task_id)
        return {"message": "Task deleted successfully"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.get("/tasks/stats/counts")
def get_task_counts(
    user_id: str | None = Query(None, description="Get counts for specific user"),
    db: Session = Depends(get_db),
):
    try:
        service = TaskService(db)
        return service.get_task_counts_by_status(user_id=user_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.get("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)

from fastapi import FastAPI
from db_manager import engine
from models import Base

Base.metadata.create_all(bind=engine)
app = FastAPI()


@app.get("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)

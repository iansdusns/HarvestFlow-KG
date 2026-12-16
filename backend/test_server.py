
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def home():
    return {"message": "TEST OK"}

@app.get("/api/health")
def health():
    return {"status": "ok"}

from fastapi import FastAPI
app = FastAPI()
@app.get("/")
def root():
    return {"status": "ok", "message": "Docker FastAPI lab"}
@app.get("/health")
def health():
    return {"healthy": True}
import os
@app.get("/env")
def env():
    return {"env": os.getenv("APP_ENV", "dev")}
import logging
logging.basicConfig(level=logging.INFO)
@app.get("/log")
def log():
    logging.info("log endpoint called")
    return {"logged": True}
@app.get("/agent")
def agent(task: str = "hello"):
    return {"task": task, "result": f"Agent received: {task}"}

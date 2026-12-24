from fastapi import FastAPI
import os
import logging
from datetime import datetime, timezone

app = FastAPI()
logging.basicConfig(level=logging.INFO)
tasks = []

@app.get("/")
def root():
    return {"status": "ok", "message": "Docker FastAPI lab"}

@app.get("/health")
def health():
    return {"healthy": True}

@app.get("/env")
def env():
    return {"env": os.getenv("APP_ENV", "dev")}

@app.get("/log")
def log():
    logging.info("log endpoint called")
    return {"logged": True}

@app.get("/agent")
def agent(task: str = "hello"):
    now = datetime.now(timezone.utc).isoformat()
    item = {"task": task, "status": "received", "time": now}
    tasks.append(item)
    logging.info("agent task received: %s at %s", task, now)
    return {**item, "result": f"Agent received: {task}"}

@app.get("/tasks")
def list_tasks():
    return {"count": len(tasks), "tasks": tasks}
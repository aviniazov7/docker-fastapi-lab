import json
import os
import logging
from datetime import datetime, timezone
from pathlib import Path

import httpx
from fastapi import FastAPI

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("agent")

app = FastAPI(title="docker-fastapi-lab")

TASKS_FILE = Path(os.getenv("TASKS_FILE", "data/tasks.json"))

BLOCKED_WORDS = ["delete", "remove", "password", "secret", "token"]


def load_tasks() -> list:
    if TASKS_FILE.exists():
        try:
            return json.loads(TASKS_FILE.read_text())
        except json.JSONDecodeError:
            logger.warning("tasks file is broken, starting empty")
    return []


def save_tasks(tasks: list) -> None:
    TASKS_FILE.parent.mkdir(parents=True, exist_ok=True)
    TASKS_FILE.write_text(json.dumps(tasks, ensure_ascii=False, indent=2))


tasks = load_tasks()


@app.get("/")
def root():
    return {"message": "docker-fastapi-lab is running"}


@app.get("/health")
def health():
    return {"healthy": True}


@app.get("/env")
def env():
    return {"APP_ENV": os.getenv("APP_ENV", "dev")}


@app.get("/log")
def log():
    logger.info("log endpoint called")
    return {"logged": True}


async def ask_gemini(task: str) -> str:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return "No GEMINI_API_KEY set"

    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-lite-latest:generateContent"
    payload = {"contents": [{"parts": [{"text": task}]}]}

    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(url, json=payload, headers={"x-goog-api-key": api_key})
        response.raise_for_status()
        data = response.json()

    try:
        return data["candidates"][0]["content"]["parts"][0]["text"]
    except (KeyError, IndexError, TypeError):
        return f"Unexpected response: {str(data)[:500]}"


@app.get("/agent")
async def agent(task: str):
    entry = {
        "task": task,
        "time": datetime.now(timezone.utc).isoformat(),
        "status": "received",
    }
    blocked = [word for word in BLOCKED_WORDS if word in task.lower()]
    if blocked:
        entry["answer"] = f"Blocked by permissions: {', '.join(blocked)}"
        entry["status"] = "blocked"
    else:
        try:
            entry["answer"] = await ask_gemini(task)
            entry["status"] = "done"
        except Exception as error:
            entry["answer"] = f"Error: {type(error).__name__}: {error}"
            entry["status"] = "error"

    tasks.append(entry)
    save_tasks(tasks)
    logger.info("agent task %s: %s", entry["status"], task)
    return entry


@app.get("/tasks")
def list_tasks():
    return {"count": len(tasks), "tasks": tasks}
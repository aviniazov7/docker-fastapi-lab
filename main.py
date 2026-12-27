import os
import logging
from datetime import datetime, timezone

import httpx
from fastapi import FastAPI

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("agent")

app = FastAPI(title="docker-fastapi-lab")

tasks = []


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
    headers = {"x-goog-api-key": api_key}

    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(url, json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()

    return data["candidates"][0]["content"]["parts"][0]["text"]


@app.get("/agent")
async def agent(task: str = "hello"):
    now = datetime.now(timezone.utc).isoformat()
    logger.info("agent task received: %s at %s", task, now)

    try:
        answer = await ask_gemini(task)
        status = "done"
    except Exception as error:
        answer = f"Error: {error}"
        status = "error"

    record = {"task": task, "answer": answer, "time": now, "status": status}
    tasks.append(record)
    return record


@app.get("/tasks")
def list_tasks():
    return {"count": len(tasks), "tasks": tasks}
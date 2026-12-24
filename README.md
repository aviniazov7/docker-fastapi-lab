# Docker FastAPI Lab

A small FastAPI server running in Docker. This is a learning lab that will grow gradually toward isolated AI agents with minimal permissions, logs, and auditability.

## What it includes

- FastAPI REST API
- Health check endpoint: `/health`
- Environment endpoint: `/env`
- Logging endpoint: `/log`
- Agent skeleton endpoint: `/agent?task=hello`
- Non-root user inside the container
- Docker Compose setup
- Pytest health test
- GitHub Actions CI: tests and Docker build on every push

## Run with Docker

```bash
docker build -t docker-fastapi-lab .
docker run --rm -p 8000:8000 docker-fastapi-lab
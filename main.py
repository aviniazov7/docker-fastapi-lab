from fastapi import FastAPI
app = FastAPI()
@app.get("/")
def root():
    return {"status": "ok", "message": "Docker FastAPI lab"}
@app.get("/health")
def health():
    return {"healthy": True}

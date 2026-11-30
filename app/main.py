
from fastapi import FastAPI
from datetime import datetime, timezone

app = FastAPI(
    title="EPAY - Yemen Environmental Intelligence Platform",
    description=(
        "Environmental, water, agriculture "
        "and climate risk intelligence for Yemen."
    ),
    version="0.1.0",
)


@app.get("/")
def home():
    return {
        "platform": "EPAY",
        "name": "Yemen Environmental Intelligence Platform",
        "version": "0.1.0",
        "status": "initializing",
        "message": "EPAY API is running."
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "service": "EPAY API"
    }

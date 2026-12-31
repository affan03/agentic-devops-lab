from fastapi import FastAPI

from app.routes import tasks

app = FastAPI(title="Agentic DevOps Lab")
app.include_router(tasks.router)


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok"}

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.routes import tasks

app = FastAPI(title="Agentic DevOps Lab")
app.include_router(tasks.router)


@app.exception_handler(RequestValidationError)
def validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Return 422 without the original input, which may not be valid JSON output."""
    errors = [
        {key: value for key, value in error.items() if key != "input"}
        for error in exc.errors()
    ]
    return JSONResponse({"detail": jsonable_encoder(errors)}, status_code=422)


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok"}

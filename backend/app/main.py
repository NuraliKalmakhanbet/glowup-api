from fastapi import FastAPI

from . import models  # noqa: F401  (import so the models register with Base)
from .database import Base, engine
from .routers import auth, scans

# Create all tables that don't exist yet
Base.metadata.create_all(bind=engine)

app = FastAPI(title="GlowUp API")
app.include_router(auth.router)
app.include_router(scans.router)


@app.get("/health")
def health():
    # Simple check that the server is running
    return {"status": "ok"}
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.routers import admin, auth, charity, messages, professionals, screening, sessions, sponsors

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Anonymous Mental Health Platform API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

for module in [auth, screening, professionals, sessions, messages, sponsors, admin, charity]:
    app.include_router(module.router)


@app.get("/health")
def health():
    return {"status": "ok"}

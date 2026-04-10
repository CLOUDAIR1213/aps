import contextlib

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import machines, orders, processes, scheduling
from app.database import close_db, init_db


@contextlib.asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield
    await close_db()


app = FastAPI(
    title="APS Scheduling System",
    description="Lightweight Advanced Planning & Scheduling for machining enterprises",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(orders.router)
app.include_router(machines.router)
app.include_router(processes.router)
app.include_router(scheduling.router)


@app.get("/api/health")
async def health():
    return {"status": "ok"}

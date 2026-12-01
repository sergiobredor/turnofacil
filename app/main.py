from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.db import iniciar
from app.routes import horarios, reservas, servicios
from app.seed import sembrar


@asynccontextmanager
async def ciclo_de_vida(app: FastAPI):
    iniciar()
    sembrar()
    yield


app = FastAPI(title="TurnoFácil", lifespan=ciclo_de_vida)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(servicios.router)
app.include_router(reservas.router)
app.include_router(horarios.router)
app.mount("/", StaticFiles(directory="static", html=True), name="static")

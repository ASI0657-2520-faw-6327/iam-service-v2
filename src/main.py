from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from infrastructure.database.session import init_db
from interface.api.api import router as api_router
import os

app = FastAPI(title="IAM Service")

origins = ["*"]  # Para desarrollo — permite todo

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],  # GET, POST, PUT, DELETE, OPTIONS...
    allow_headers=["*"],  # Authorization, Content-Type, etc.
)


@app.on_event("startup")
def on_startup() -> None:
    """
    Se ejecuta al arrancar la app.
    Aquí inicializamos la base de datos (crear tablas en dev, etc.).
    """
    init_db()


@app.get("/whoami")
def whoami():
    return {"instance": os.getenv("HOSTNAME", "unknown")}


# Montamos las rutas de la capa interface
app.include_router(api_router)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", reload=True, host="0.0.0.0")

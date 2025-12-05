from fastapi import FastAPI

from infrastructure.database.session import init_db
from interface.api.api import router as api_router

app = FastAPI(title="IAM Service")


@app.on_event("startup")
def on_startup() -> None:
    """
    Se ejecuta al arrancar la app.
    Aquí inicializamos la base de datos (crear tablas en dev, etc.).
    """
    init_db()


# Montamos las rutas de la capa interface
app.include_router(api_router)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", reload=True, host="0.0.0.0")

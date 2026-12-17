from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from database import crear_tablas
from routers import favoritos, pokemon, usuarios

app = FastAPI(title="PokeApp", description="Login + PokéAPI con FastAPI", version="1.0.0")

crear_tablas()

app.include_router(usuarios.router)
app.include_router(pokemon.router)
app.include_router(favoritos.router)


# La dirección principal lleva directo al login
@app.get("/", include_in_schema=False)
def inicio():
    return RedirectResponse("/index.html")


# El frontend se sirve desde la misma app (va al final para no tapar las rutas /api)
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")

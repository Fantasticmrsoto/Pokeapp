import time

import httpx
from fastapi import APIRouter, Depends, HTTPException, Query

from seguridad import usuario_actual

router = APIRouter(prefix="/api/pokemon", tags=["Pokémon"], dependencies=[Depends(usuario_actual)])

POKEAPI = "https://pokeapi.co/api/v2"
SPRITE = "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/{}.png"
DURACION_CACHE = 60 * 60  # 1 hora

_nombres = []  # lista de todos los Pokémon, se llena la primera vez que alguien busca
_cache = {}  # nombre -> (momento en que se guardó, datos del Pokémon)


def consultar(url):
    try:
        return httpx.get(url, timeout=15)
    except httpx.HTTPError:
        raise HTTPException(status_code=502, detail="No se pudo conectar con PokéAPI")


def obtener_nombres():
    if not _nombres:
        r = consultar(f"{POKEAPI}/pokemon?limit=2000")
        for p in r.json()["results"]:
            id_ = int(p["url"].rstrip("/").split("/")[-1])
            _nombres.append({"id": id_, "nombre": p["name"], "imagen": SPRITE.format(id_)})
    return _nombres


def obtener_pokemon(nombre: str) -> dict:
    """Trae un Pokémon de PokéAPI, o de la caché si se consultó hace menos de 1 hora."""
    nombre = nombre.lower().strip()
    guardado = _cache.get(nombre)
    if guardado and time.time() - guardado[0] < DURACION_CACHE:
        return guardado[1]

    r = consultar(f"{POKEAPI}/pokemon/{nombre}")
    if r.status_code == 404:
        raise HTTPException(status_code=404, detail="Pokémon no encontrado")
    p = r.json()
    datos = {
        "id": p["id"],
        "nombre": p["name"],
        "imagen": p["sprites"]["other"]["official-artwork"]["front_default"] or p["sprites"]["front_default"],
        "tipos": [t["type"]["name"] for t in p["types"]],
        "altura": p["height"] / 10,
        "peso": p["weight"] / 10,
        "estadisticas": {s["stat"]["name"]: s["base_stat"] for s in p["stats"]},
    }
    _cache[nombre] = (time.time(), datos)
    return datos


@router.get("/buscar")
def buscar(q: str = Query(min_length=1, max_length=30)):
    q = q.lower().strip()
    resultados = [p for p in obtener_nombres() if q in p["nombre"]]
    return resultados[:20]


@router.get("/{nombre}")
def detalle(nombre: str):
    return obtener_pokemon(nombre)

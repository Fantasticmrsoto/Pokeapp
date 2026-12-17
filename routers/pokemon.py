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
_cache_tipos = {}  # tipo -> lista de Pokémon de ese tipo

TIPOS = [
    "normal", "fire", "water", "grass", "electric", "ice", "fighting", "poison", "ground",
    "flying", "psychic", "bug", "rock", "ghost", "dragon", "dark", "steel", "fairy",
]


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


@router.get("/tipo/{tipo}")
def por_tipo(tipo: str):
    tipo = tipo.lower().strip()
    if tipo not in TIPOS:
        raise HTTPException(status_code=404, detail="Ese tipo no existe")
    if tipo not in _cache_tipos:
        r = consultar(f"{POKEAPI}/type/{tipo}")
        lista = []
        for item in r.json()["pokemon"]:
            p = item["pokemon"]
            id_ = int(p["url"].rstrip("/").split("/")[-1])
            if id_ < 10000:  # se omiten las formas especiales (mega, regionales, etc.)
                lista.append({"id": id_, "nombre": p["name"], "imagen": SPRITE.format(id_)})
        _cache_tipos[tipo] = sorted(lista, key=lambda p: p["id"])
    return _cache_tipos[tipo]


@router.get("/{nombre}")
def detalle(nombre: str):
    return obtener_pokemon(nombre)

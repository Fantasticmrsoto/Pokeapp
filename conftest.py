# Configuración compartida de las pruebas (pytest la carga automáticamente)
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

import config
from database import crear_tablas
from main import app
from routers import pokemon

# Respuestas falsas de PokéAPI, para que las pruebas no dependan de internet
LISTA = {"results": [
    {"name": "pikachu", "url": "https://pokeapi.co/api/v2/pokemon/25/"},
    {"name": "charizard", "url": "https://pokeapi.co/api/v2/pokemon/6/"},
    {"name": "charmander", "url": "https://pokeapi.co/api/v2/pokemon/4/"},
]}
PIKACHU = {
    "id": 25, "name": "pikachu", "height": 4, "weight": 60,
    "types": [{"type": {"name": "electric"}}],
    "stats": [{"stat": {"name": "hp"}, "base_stat": 35}],
    "sprites": {"front_default": "sprite.png", "other": {"official-artwork": {"front_default": "art.png"}}},
}


FUEGO = {"pokemon": [
    {"pokemon": {"name": "charizard", "url": "https://pokeapi.co/api/v2/pokemon/6/"}},
    {"pokemon": {"name": "charmander", "url": "https://pokeapi.co/api/v2/pokemon/4/"}},
    {"pokemon": {"name": "charizard-mega-x", "url": "https://pokeapi.co/api/v2/pokemon/10034/"}},
]}


def pokeapi_falsa(url, timeout=15):
    r = MagicMock()
    if "limit=" in url:
        r.status_code, r.json.return_value = 200, LISTA
    elif url.endswith("/type/fire"):
        r.status_code, r.json.return_value = 200, FUEGO
    elif url.endswith("/pikachu"):
        r.status_code, r.json.return_value = 200, PIKACHU
    else:
        r.status_code = 404
    return r


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Cada prueba usa una base de datos nueva y vacía
    monkeypatch.setattr(config, "DB_PATH", str(tmp_path / "test.db"))
    crear_tablas()
    llamadas = MagicMock(side_effect=pokeapi_falsa)
    monkeypatch.setattr(pokemon.httpx, "get", llamadas)
    pokemon._nombres.clear()
    pokemon._cache.clear()
    pokemon._cache_tipos.clear()
    c = TestClient(app)
    c.llamadas_pokeapi = llamadas
    return c


USUARIO = {
    "nombre": "Leonel", "apellido": "Soto", "correo": "leonel@ujap.edu.ve",
    "password": "Clave123", "confirmar_password": "Clave123",
}


@pytest.fixture
def auth(client):
    """Registra un usuario, inicia sesión y devuelve el header con el token."""
    client.post("/api/registro", json=USUARIO)
    r = client.post("/api/login", json={"correo": USUARIO["correo"], "password": USUARIO["password"]})
    return {"Authorization": "Bearer " + r.json()["access_token"]}

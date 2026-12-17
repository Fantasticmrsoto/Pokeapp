def test_buscar_requiere_token(client):
    assert client.get("/api/pokemon/buscar?q=pika").status_code == 401


def test_buscar(client, auth):
    r = client.get("/api/pokemon/buscar?q=char", headers=auth)
    assert r.status_code == 200
    assert [p["nombre"] for p in r.json()] == ["charizard", "charmander"]


def test_detalle(client, auth):
    r = client.get("/api/pokemon/pikachu", headers=auth)
    assert r.status_code == 200
    assert r.json()["tipos"] == ["electric"]


def test_detalle_no_existe(client, auth):
    assert client.get("/api/pokemon/noexiste", headers=auth).status_code == 404


def test_cache(client, auth):
    client.get("/api/pokemon/pikachu", headers=auth)
    client.get("/api/pokemon/pikachu", headers=auth)
    # La segunda vez sale de la caché: PokéAPI se consultó una sola vez
    assert client.llamadas_pokeapi.call_count == 1


def test_por_tipo(client, auth):
    r = client.get("/api/pokemon/tipo/fire", headers=auth)
    assert r.status_code == 200
    # Ordenados por número y sin las formas especiales (id >= 10000)
    assert [p["nombre"] for p in r.json()] == ["charmander", "charizard"]


def test_tipo_inexistente(client, auth):
    assert client.get("/api/pokemon/tipo/pizza", headers=auth).status_code == 404


def test_por_tipo_requiere_token(client):
    assert client.get("/api/pokemon/tipo/fire").status_code == 401

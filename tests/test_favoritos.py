def test_favoritos_requiere_token(client):
    assert client.get("/api/favoritos").status_code == 401


def test_agregar_y_listar(client, auth):
    r = client.post("/api/favoritos", json={"nombre": "Pikachu"}, headers=auth)
    assert r.status_code == 201
    lista = client.get("/api/favoritos", headers=auth).json()
    assert [f["nombre"] for f in lista] == ["pikachu"]


def test_favorito_duplicado(client, auth):
    client.post("/api/favoritos", json={"nombre": "pikachu"}, headers=auth)
    r = client.post("/api/favoritos", json={"nombre": "pikachu"}, headers=auth)
    assert r.status_code == 409


def test_favorito_inexistente_en_pokeapi(client, auth):
    r = client.post("/api/favoritos", json={"nombre": "noexiste"}, headers=auth)
    assert r.status_code == 404


def test_quitar_favorito(client, auth):
    client.post("/api/favoritos", json={"nombre": "pikachu"}, headers=auth)
    assert client.delete("/api/favoritos/pikachu", headers=auth).status_code == 200
    assert client.get("/api/favoritos", headers=auth).json() == []
    assert client.delete("/api/favoritos/pikachu", headers=auth).status_code == 404


def test_favoritos_son_de_cada_usuario(client, auth):
    client.post("/api/favoritos", json={"nombre": "pikachu"}, headers=auth)
    otro = {"nombre": "Ana", "apellido": "Pérez", "correo": "ana@ujap.edu.ve",
            "password": "Clave123", "confirmar_password": "Clave123"}
    client.post("/api/registro", json=otro)
    token = client.post("/api/login", json={"correo": otro["correo"], "password": "Clave123"}).json()["access_token"]
    r = client.get("/api/favoritos", headers={"Authorization": "Bearer " + token})
    assert r.json() == []

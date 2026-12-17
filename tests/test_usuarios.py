from conftest import USUARIO


def test_registro_exitoso(client):
    r = client.post("/api/registro", json=USUARIO)
    assert r.status_code == 201


def test_correo_duplicado(client):
    client.post("/api/registro", json=USUARIO)
    r = client.post("/api/registro", json=USUARIO)
    assert r.status_code == 409


def test_correo_duplicado_con_mayusculas(client):
    client.post("/api/registro", json=USUARIO)
    r = client.post("/api/registro", json={**USUARIO, "correo": "LEONEL@ujap.edu.ve"})
    assert r.status_code == 409


def test_passwords_no_coinciden(client):
    r = client.post("/api/registro", json={**USUARIO, "confirmar_password": "Otra1234"})
    assert r.status_code == 422
    assert "no coinciden" in r.text


def test_correo_invalido(client):
    r = client.post("/api/registro", json={**USUARIO, "correo": "no-es-un-correo"})
    assert r.status_code == 422


def test_password_debil(client):
    for debil in ["corta1A", "sinmayuscula1", "SINMINUSCULA1", "SinNumeros"]:
        r = client.post("/api/registro", json={**USUARIO, "password": debil, "confirmar_password": debil})
        assert r.status_code == 422, debil


def test_login_correcto(client):
    client.post("/api/registro", json=USUARIO)
    r = client.post("/api/login", json={"correo": USUARIO["correo"], "password": USUARIO["password"]})
    assert r.status_code == 200
    assert "access_token" in r.json()


def test_login_password_incorrecta(client):
    client.post("/api/registro", json=USUARIO)
    r = client.post("/api/login", json={"correo": USUARIO["correo"], "password": "Incorrecta1"})
    assert r.status_code == 401


def test_login_usuario_inexistente(client):
    r = client.post("/api/login", json={"correo": "nadie@ujap.edu.ve", "password": "Clave123"})
    assert r.status_code == 401


def test_perfil_requiere_token(client):
    assert client.get("/api/perfil").status_code == 401
    assert client.get("/api/perfil", headers={"Authorization": "Bearer token-falso"}).status_code == 401


def test_perfil_con_token(client, auth):
    r = client.get("/api/perfil", headers=auth)
    assert r.status_code == 200
    assert r.json()["correo"] == USUARIO["correo"]
    assert "password_hash" not in r.json()


def test_editar_perfil(client, auth):
    r = client.put("/api/perfil", json={"nombre": "Leo", "apellido": "Soto Pérez"}, headers=auth)
    assert r.status_code == 200
    assert r.json()["nombre"] == "Leo"


def test_cambiar_password(client, auth):
    datos = {"password_actual": "Clave123", "password_nueva": "Nueva456", "confirmar_password": "Nueva456"}
    assert client.put("/api/perfil/password", json=datos, headers=auth).status_code == 200
    # La vieja ya no sirve y la nueva sí
    login = lambda pw: client.post("/api/login", json={"correo": USUARIO["correo"], "password": pw})
    assert login("Clave123").status_code == 401
    assert login("Nueva456").status_code == 200


def test_cambiar_password_actual_incorrecta(client, auth):
    datos = {"password_actual": "Mala1234", "password_nueva": "Nueva456", "confirmar_password": "Nueva456"}
    assert client.put("/api/perfil/password", json=datos, headers=auth).status_code == 400

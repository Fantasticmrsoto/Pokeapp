from fastapi import APIRouter, Depends, HTTPException

from database import conectar
from schemas import CambioPassword, LoginIn, PerfilUpdate, RegistroIn, UsuarioOut
from seguridad import crear_token, hashear_password, usuario_actual, verificar_password

router = APIRouter(prefix="/api", tags=["Usuarios"])


@router.post("/registro", status_code=201)
def registro(datos: RegistroIn):
    con = conectar()
    existe = con.execute("SELECT id FROM usuarios WHERE correo = ?", (datos.correo.lower(),)).fetchone()
    if existe:
        con.close()
        raise HTTPException(status_code=409, detail="Ese correo ya está registrado")
    con.execute(
        "INSERT INTO usuarios (nombre, apellido, correo, password_hash) VALUES (?, ?, ?, ?)",
        (datos.nombre, datos.apellido, datos.correo.lower(), hashear_password(datos.password)),
    )
    con.commit()
    con.close()
    return {"mensaje": "Usuario registrado correctamente"}


@router.post("/login")
def login(datos: LoginIn):
    con = conectar()
    user = con.execute("SELECT * FROM usuarios WHERE correo = ?", (datos.correo.lower(),)).fetchone()
    con.close()
    if not user or not verificar_password(datos.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Correo o contraseña incorrectos")
    return {"access_token": crear_token(user["id"]), "token_type": "bearer"}


@router.get("/perfil", response_model=UsuarioOut)
def perfil(usuario_id: int = Depends(usuario_actual)):
    con = conectar()
    user = con.execute("SELECT id, nombre, apellido, correo FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
    con.close()
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return dict(user)


@router.put("/perfil", response_model=UsuarioOut)
def actualizar_perfil(datos: PerfilUpdate, usuario_id: int = Depends(usuario_actual)):
    con = conectar()
    con.execute(
        "UPDATE usuarios SET nombre = ?, apellido = ? WHERE id = ?",
        (datos.nombre, datos.apellido, usuario_id),
    )
    con.commit()
    user = con.execute("SELECT id, nombre, apellido, correo FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
    con.close()
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return dict(user)


@router.put("/perfil/password")
def cambiar_password(datos: CambioPassword, usuario_id: int = Depends(usuario_actual)):
    con = conectar()
    user = con.execute("SELECT password_hash FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
    if not user:
        con.close()
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    if not verificar_password(datos.password_actual, user["password_hash"]):
        con.close()
        raise HTTPException(status_code=400, detail="La contraseña actual es incorrecta")
    con.execute(
        "UPDATE usuarios SET password_hash = ? WHERE id = ?",
        (hashear_password(datos.password_nueva), usuario_id),
    )
    con.commit()
    con.close()
    return {"mensaje": "Contraseña actualizada correctamente"}

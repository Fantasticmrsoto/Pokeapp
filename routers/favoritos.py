from typing import List

from fastapi import APIRouter, Depends, HTTPException

from database import conectar
from routers.pokemon import obtener_pokemon
from schemas import FavoritoIn, FavoritoOut
from seguridad import usuario_actual

router = APIRouter(prefix="/api/favoritos", tags=["Favoritos"])


@router.get("", response_model=List[FavoritoOut])
def listar_favoritos(usuario_id: int = Depends(usuario_actual)):
    con = conectar()
    filas = con.execute(
        "SELECT pokemon_id, nombre, imagen FROM favoritos WHERE usuario_id = ? ORDER BY pokemon_id",
        (usuario_id,),
    ).fetchall()
    con.close()
    return [dict(f) for f in filas]


@router.post("", response_model=FavoritoOut, status_code=201)
def agregar_favorito(datos: FavoritoIn, usuario_id: int = Depends(usuario_actual)):
    # Se valida contra PokéAPI que el Pokémon exista (responde 404 si no)
    pokemon = obtener_pokemon(datos.nombre)
    con = conectar()
    existe = con.execute(
        "SELECT id FROM favoritos WHERE usuario_id = ? AND nombre = ?",
        (usuario_id, pokemon["nombre"]),
    ).fetchone()
    if existe:
        con.close()
        raise HTTPException(status_code=409, detail="Ese Pokémon ya está en tus favoritos")
    con.execute(
        "INSERT INTO favoritos (usuario_id, pokemon_id, nombre, imagen) VALUES (?, ?, ?, ?)",
        (usuario_id, pokemon["id"], pokemon["nombre"], pokemon["imagen"]),
    )
    con.commit()
    con.close()
    return {"pokemon_id": pokemon["id"], "nombre": pokemon["nombre"], "imagen": pokemon["imagen"]}


@router.delete("/{nombre}")
def quitar_favorito(nombre: str, usuario_id: int = Depends(usuario_actual)):
    con = conectar()
    cursor = con.execute(
        "DELETE FROM favoritos WHERE usuario_id = ? AND nombre = ?",
        (usuario_id, nombre.lower().strip()),
    )
    con.commit()
    con.close()
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Ese Pokémon no está en tus favoritos")
    return {"mensaje": "Favorito eliminado"}

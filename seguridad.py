import hashlib
import hmac
import os
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

import config

ALGORITMO = "HS256"

bearer = HTTPBearer()


def hashear_password(password: str) -> str:
    sal = os.urandom(16)
    h = hashlib.pbkdf2_hmac("sha256", password.encode(), sal, 100_000)
    return sal.hex() + ":" + h.hex()


def verificar_password(password: str, guardado: str) -> bool:
    sal_hex, hash_hex = guardado.split(":")
    h = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(sal_hex), 100_000)
    return hmac.compare_digest(h.hex(), hash_hex)


def crear_token(usuario_id: int) -> str:
    expira = datetime.now(timezone.utc) + timedelta(minutes=config.MINUTOS_TOKEN)
    return jwt.encode({"sub": str(usuario_id), "exp": expira}, config.SECRET_KEY, algorithm=ALGORITMO)


def usuario_actual(cred: HTTPAuthorizationCredentials = Depends(bearer)) -> int:
    try:
        datos = jwt.decode(cred.credentials, config.SECRET_KEY, algorithms=[ALGORITMO])
        return int(datos["sub"])
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Token inválido o expirado")

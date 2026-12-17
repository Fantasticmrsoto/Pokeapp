import re

from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator


def validar_password_segura(password: str) -> str:
    if len(password) < 8:
        raise ValueError("La contraseña debe tener al menos 8 caracteres")
    if not re.search(r"[A-Z]", password):
        raise ValueError("La contraseña debe tener al menos una letra mayúscula")
    if not re.search(r"[a-z]", password):
        raise ValueError("La contraseña debe tener al menos una letra minúscula")
    if not re.search(r"\d", password):
        raise ValueError("La contraseña debe tener al menos un número")
    return password


class RegistroIn(BaseModel):
    nombre: str = Field(min_length=2, max_length=50)
    apellido: str = Field(min_length=2, max_length=50)
    correo: EmailStr
    password: str
    confirmar_password: str

    _password_segura = field_validator("password")(validar_password_segura)

    @model_validator(mode="after")
    def passwords_coinciden(self):
        if self.password != self.confirmar_password:
            raise ValueError("Las contraseñas no coinciden")
        return self


class LoginIn(BaseModel):
    correo: EmailStr
    password: str


class UsuarioOut(BaseModel):
    id: int
    nombre: str
    apellido: str
    correo: EmailStr


class PerfilUpdate(BaseModel):
    nombre: str = Field(min_length=2, max_length=50)
    apellido: str = Field(min_length=2, max_length=50)


class CambioPassword(BaseModel):
    password_actual: str
    password_nueva: str
    confirmar_password: str

    _password_segura = field_validator("password_nueva")(validar_password_segura)

    @model_validator(mode="after")
    def validar(self):
        if self.password_nueva != self.confirmar_password:
            raise ValueError("Las contraseñas nuevas no coinciden")
        if self.password_nueva == self.password_actual:
            raise ValueError("La contraseña nueva debe ser distinta a la actual")
        return self


class FavoritoIn(BaseModel):
    nombre: str = Field(min_length=1, max_length=50)


class FavoritoOut(BaseModel):
    pokemon_id: int
    nombre: str
    imagen: str | None

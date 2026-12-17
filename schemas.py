from pydantic import BaseModel, EmailStr, Field, model_validator


class RegistroIn(BaseModel):
    nombre: str = Field(min_length=2, max_length=50)
    apellido: str = Field(min_length=2, max_length=50)
    correo: EmailStr
    password: str = Field(min_length=6)
    confirmar_password: str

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

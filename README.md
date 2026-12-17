# PokeApp: Login + PokéAPI con FastAPI

Aplicación web con registro e inicio de sesión de usuarios (backend en FastAPI) que, después del login, permite buscar Pokémon en tiempo real usando la [PokéAPI](https://pokeapi.co/).

## Estructura

```
pokeapp/
├── main.py              # Crea la app, registra los routers y sirve el frontend
├── database.py          # Conexión a SQLite y creación de la tabla usuarios
├── schemas.py           # Validaciones con Pydantic (registro, login, respuesta)
├── seguridad.py         # Hash de contraseñas y tokens JWT
├── routers/
│   ├── usuarios.py      # /api/registro, /api/login, /api/perfil
│   └── pokemon.py       # /api/pokemon/buscar, /api/pokemon/{nombre}
├── frontend/            # index.html (login), registro.html, inicio.html, app.js
└── requirements.txt
```

## Cómo correrla

```bash
py -m pip install -r requirements.txt
py -m uvicorn main:app --reload
```

En Windows también puedes darle doble clic a `iniciar.bat`. Luego abre http://127.0.0.1:8000 (la documentación de la API está en http://127.0.0.1:8000/docs).

## Endpoints

| Método | Ruta | Protegida | Descripción |
|---|---|---|---|
| POST | `/api/registro` | No | Registra un usuario |
| POST | `/api/login` | No | Valida credenciales y devuelve un token JWT |
| GET | `/api/perfil` | Sí | Datos del usuario que inició sesión |
| GET | `/api/pokemon/buscar?q=` | Sí | Busca Pokémon cuyo nombre contenga el texto |
| GET | `/api/pokemon/{nombre}` | Sí | Detalle de un Pokémon (imagen, tipos, estadísticas) |

## Validaciones

- Nombre y apellido: obligatorios, de 2 a 50 caracteres.
- Correo con formato válido y no duplicado (responde 409 si ya existe).
- Contraseña de mínimo 6 caracteres y debe coincidir con la confirmación (422 si no).
- Las contraseñas se guardan cifradas (PBKDF2 con sal), nunca en texto plano.
- Login incorrecto responde 401; las rutas protegidas sin token o con token vencido también responden 401.
- Si PokéAPI no responde, el backend devuelve 502; si el Pokémon no existe, 404.
